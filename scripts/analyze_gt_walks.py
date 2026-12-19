"""Offline, exploratory GT eth6 dual-link walk replay. No device access.

Compare global amplitude normalization with four interleaved groups.
A three-second score describes signal change, not a location or person.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics

import evaluate_gt_points as gt
from decoder import PROFILE
from web_panel import PEERS, link_measurements

INTERVAL = 200
STOPS = ((12, 33), (47, 68))
CROSSING = (35, 45)


def normalized(amplitudes, stride):
    """Unit RMS per index class, retaining the original coefficient order."""
    if len(amplitudes) != 56 or stride not in (1, 2, 4, 7):
        raise ValueError('Expected 56 amplitudes and stride 1, 2, 4 or 7')
    scales = [math.hypot(*amplitudes[j::stride]) / math.sqrt(56 // stride)
              for j in range(stride)]
    if any(not math.isfinite(v) or v <= 0 for v in scales):
        raise ValueError('Non-finite or zero-power amplitude group')
    return tuple(x / scales[i % stride] for i, x in enumerate(amplitudes))


def transform(samples, stride):
    """Recompute per-peer differences, never comparing across a capture gap."""
    out = []
    previous = None
    for s in samples:
        profile = normalized(s['amplitude'], stride)
        step = None
        if previous is not None and not s['gap']:
            step = math.dist(previous, profile) / math.sqrt(len(profile))
        out.append(dict(s, amplitude=profile, amplitude_rms=1.0, step=step))
        previous = profile
    return out


def load(path, background=False):
    header, rows, _ = gt.read_export_rows(path)
    meta = header.get('metadata')
    if (header.get('status') != 'captured' or not isinstance(meta, dict)
            or meta.get('decoder') != PROFILE or meta.get('interface') != 'eth6'
            or meta.get('interval_ms') != INTERVAL or meta.get('link') != 'both'):
        raise ValueError(f'{path.name}: need a completed dual GT eth6 200 ms export')
    walk = meta.get('walk')
    if background:
        if walk:
            raise ValueError('Cannot use a guided walk as background')
    elif (meta.get('seconds') != 75 or not isinstance(walk, list) or len(walk) != 2
          or not all(isinstance(p, dict) and isinstance(p.get('id'), str) and p['id'] for p in walk)
          or walk[0]['id'] == walk[1]['id']):
        raise ValueError('Expected a 75 s walk between two distinct points')
    if not rows:
        raise ValueError('Empty capture')
    frames = []
    fingerprints = set()
    for i, (seq, raw, _) in enumerate(rows):
        if (type(seq) is not int or seq != i or len(raw) not in (320, 2048)
                or raw[10:16] != rows[0][1][10:16]):
            raise ValueError(f'{path.name}: invalid index, length or GT identity at {i}')
        frames.append((i, raw))
        fingerprints.add(hashlib.sha256(raw[:320]).digest())
    replay = link_measurements(frames, meta)
    peers = {k: [s for s in replay['samples'] if s['link'] == k] for k in PEERS}
    if any(not group for group in peers.values()):
        raise ValueError('Both peers required')
    return header['id'], walk, rows[0][1][10:16], fingerprints, peers, frames


def segment(start, background):
    """Label only complete three-second windows within the chosen intervals."""
    if background:
        return 'background'
    for label, (lo, hi) in zip(('first', 'crossing', 'second'), (STOPS[0], CROSSING, STOPS[1])):
        if lo <= start and start + gt.WIDTH <= hi:
            return label
    return None


def paired_windows(peers, stride, background=False, offset=0, phase=0):
    """Use the same shared GT clock and gap policy as the point evaluator."""
    if phase not in (0, 1, 2):
        raise ValueError('Window phase must be 0, 1 or 2 seconds')
    end = 60 if background else 72
    usable = {}
    for name, samples in peers.items():
        shifted = [dict(s, seconds=s['seconds'] - offset) for s in samples]
        if shifted[0]['seconds'] > 0.36 or shifted[-1]['seconds'] < end:
            raise ValueError(f'{name}: requested replay interval is not covered')
        windows, _ = gt.windows(transform(shifted, stride), INTERVAL, start_s=phase, end_s=end)
        usable[name] = {w.start: w for w in windows}
    joint = []
    for start in range(phase, end, gt.WIDTH):
        label = segment(start, background)
        if all(start in ws for ws in usable.values()):
            scores = {k: ws[start].movement for k, ws in usable.items()}
            joint.append(dict(start=start, segment=label, score=statistics.mean(scores.values()), **scores))
    return joint, usable


def detect(joint, cutoff):
    """Return all runs of at least two adjacent high windows, ignoring labels."""
    if cutoff is None:
        return []
    runs = []
    for w in joint:
        start = w['start']
        if w['score'] <= cutoff:
            continue
        if runs and runs[-1][1] == start:
            runs[-1][1] += gt.WIDTH
        else:
            runs.append([start, start + gt.WIDTH])
    return [(a, b) for a, b in runs if b - a >= 2 * gt.WIDTH]


def contrast(joint, usable, runs):
    """Estimate one before/after displacement without route or cue information."""
    if len(runs) != 1:
        return None
    a, b = runs[0]
    starts = [w['start'] for w in joint]
    # Five three-second windows per side with two guard windows at each end.
    before = [t for t in starts if a - 21 <= t < a - 6]
    after = [t for t in starts if b + 6 <= t < b + 21]
    if min(len(before), len(after)) < 2:
        return None
    vector = []
    for slots in usable.values():
        left = zip(*(slots[t].profile for t in before))
        right = zip(*(slots[t].profile for t in after))
        vector.extend(statistics.mean(y) - statistics.mean(x) for x, y in zip(left, right))
    length = math.hypot(*vector)
    return [x / length for x in vector] if length else None


def direction(reference, change):
    if reference is None or change is None:
        return None
    cosine = math.fsum(x * y for x, y in zip(reference, change, strict=True))
    order = None
    if cosine != 0:
        order = 'same' if cosine > 0 else 'reverse'
    return dict(cosine=cosine, relative_order=order)


def contrasts(joint, usable, runs):
    result = {peer: contrast(joint, {peer: slots}, runs) for peer, slots in usable.items()}
    result['joint'] = contrast(joint, usable, runs)
    return result


def event_report(joint, usable, cutoff, baseline):
    """Compare against the original calibration even when shifting the grid."""
    if cutoff is None:
        return None
    runs = detect(joint, cutoff)
    changes = contrasts(joint, usable, runs)
    scores = {name: direction(baseline[name], change) for name, change in changes.items()}
    votes = {scores[p]['relative_order'] if scores[p] else None for p in PEERS}
    consensus = votes.pop() if len(votes) == 1 else None
    return dict(events=runs, directions=scores, consensus=consensus)


def threshold(joint):
    """Calibrate only from the first walk. Abstain if classes overlap."""
    stops = [w['score'] for w in joint if w['segment'] in ('first', 'second')]
    crossing = [w['score'] for w in joint if w['segment'] == 'crossing']
    if not stops or not crossing or max(stops) >= min(crossing):
        return None
    return (max(stops) + min(crossing)) / 2


def summarize(joint, cutoff, background):
    result = {}
    for label in (('background',) if background else ('first', 'crossing', 'second')):
        values = [w['score'] for w in joint if w['segment'] == label]
        result[label] = dict(count=len(values),
                             median=statistics.median(values) if values else None,
                             above=sum(v > cutoff for v in values) if cutoff is not None else None)
    return result


def prediction_error(a, b, groups):
    """Learn gains on indices 0..27. Predict 28..55 without refitting."""
    error = 0.0
    for indices in groups:
        denom = math.hypot(*(a[i] for i in indices))
        if not denom:
            raise ValueError('Zero-power training group')
        gain = math.hypot(*(b[i] for i in indices)) / denom
        error += sum((b[i + 28] - gain * a[i + 28]) ** 2 for i in indices)
    power = sum(x * x for x in b[28:])
    if not power:
        raise ValueError('Zero-power prediction target')
    return error / power


def diagnose(samples, frames, intervals):
    """Check scale transfer on disjoint coefficients and two header bytes."""
    layouts = {f'stride{k}': [range(j, 28, k) for j in range(k)] for k in (1, 2, 4, 7)}
    layouts['blocks4'] = [range(j, j + 7) for j in range(0, 28, 7)]
    errors = {key: [] for key in layouts}
    changes = {j: {'changed': [0, 0], 'same': [0, 0]} for j in (68, 69)}
    for a, b in zip(samples, samples[1:]):
        if b['gap'] or not any(lo <= a['seconds'] <= b['seconds'] < hi for lo, hi in intervals):
            continue
        for name, groups in layouts.items():
            errors[name].append(prediction_error(a['amplitude'], b['amplitude'], groups))
        for byte, counts in changes.items():
            changed = frames[a['seq']][1][byte] != frames[b['seq']][1][byte]
            pair = counts['changed' if changed else 'same']
            pair[0] += b['step'] > 0.12
            pair[1] += 1
    return dict(pairs=len(errors['stride1']), header_high_total=changes,
                prediction_rmse={k: math.sqrt(statistics.mean(v)) if v else None
                                 for k, v in errors.items()})


def stationary(usable, order):
    return {peer: {p: [w for start, w in slots.items() if segment(start, False) == label]
                   for p, label in zip(order, ('first', 'second'))}
            for peer, slots in usable.items()}


def locations(training, test):
    """Score point profiles separately from crossing detection."""
    results = {}
    for name, by_point in training.items():
        profiles, _, _, radii = gt.prototypes(by_point)
        total = correct = accepted = accepted_correct = 0
        for point, windows in test[name].items():
            for w in windows:
                distances = {p: math.dist(profile, w.profile) for p, profile in profiles.items()}
                nearest = gt.nearest(distances)
                total += 1
                correct += nearest == point
                if nearest is not None and distances[nearest] <= radii[nearest]:
                    accepted += 1
                    accepted_correct += nearest == point
        results[name] = dict(total=total, correct=correct, accepted=accepted,
                             accepted_correct=accepted_correct)
    return results


def analyze(paths, background=None, offset=0):
    if not paths or not math.isfinite(offset) or offset < 0 or (offset and not background):
        raise ValueError('Supply a walk and a valid background start')
    sessions = []
    seen, ids = set(), set()
    models = {}
    for index, path in enumerate([*paths, *([background] if background else [])]):
        bg = index == len(paths)
        sid, walk, source, fingerprints, peers, frames = load(path, bg)
        if sid in ids or seen.intersection(fingerprints):
            raise ValueError('Repeated session or overlapping raw prefixes')
        seen.update(fingerprints)
        ids.add(sid)
        if index == 0:
            first_source, reference = source, walk
        if source != first_source:
            raise ValueError('GT identity changed between exports')
        if not bg and walk != reference and walk != reference[::-1]:
            raise ValueError('Changed reference points')
        intervals = [(offset, offset + 60)] if bg else STOPS
        order = None if bg else ([0, 1] if walk == reference else [1, 0])
        result = dict(session=sid, point_order=order, methods={},
                      diagnostics={name: diagnose(group, frames, intervals)
                                   for name, group in peers.items()})
        for stride in (1, 2, 4, 7):
            joint, usable = paired_windows(peers, stride, bg, offset if bg else 0)
            if not joint:
                raise ValueError(f'{path.name}: no complete joint windows')
            if index == 0:
                if any(sum(w['segment'] == label for w in joint) < 2
                       for label in ('first', 'crossing', 'second')):
                    raise ValueError('Insufficient joint calibration coverage')
                cutoff = threshold(joint)
                baseline = contrasts(joint, usable, detect(joint, cutoff))
                models[stride] = cutoff, stationary(usable, order), baseline
            cutoff, training, baseline = models[stride]
            runs = detect(joint, cutoff)
            report = dict(cutoff=cutoff, summary=summarize(joint, cutoff, bg), windows=joint,
                          events=runs if cutoff is not None else None)
            if index:
                report['comparison'] = event_report(joint, usable, cutoff, baseline)
            if stride == 4:
                report['shifted'] = {}
                for phase in (1, 2):
                    shifted, slots = paired_windows(peers, stride, bg, offset if bg else 0, phase)
                    report['shifted'][phase] = event_report(shifted, slots, cutoff, baseline)
            if index and not bg:
                report['locations'] = locations(training, stationary(usable, order))
            result['methods'][stride] = report
        sessions.append(result)
    return dict(time_basis='provisional GT seconds, route schedule only',
                background_start=offset if background else None, sessions=sessions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('walks', type=Path, nargs='+', help='v2 exports, calibration first')
    parser.add_argument('--background', type=Path, help='dual export with an ordinary minute')
    parser.add_argument('--background-start', type=float, default=0, help='seconds from first record')
    args = parser.parse_args()
    try:
        report = analyze(args.walks, args.background, args.background_start)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
