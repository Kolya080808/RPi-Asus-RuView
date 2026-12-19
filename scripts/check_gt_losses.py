"""Offline single-frame deletion study for paired GT walks and controls.

Keep the original clock and calibration. Remove each frame once, in isolation.
Only its own window changes: the scorer never differences across boundaries.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import statistics

import analyze_gt_walks as aw

WIDTH = 3_000_000
EDGE = 360_000


def score(start, rows, tolerant):
    """Rows are (relative microseconds, stride-four profile) pairs."""
    if len(rows) < 2 or rows[0][0] > EDGE or WIDTH - rows[-1][0] > EDGE:
        return None
    steps, gaps = [], []
    for (t, a), (u, b) in zip(rows, rows[1:]):
        if u <= t:
            raise ValueError('Non-increasing link clock')
        if u - t > EDGE:
            gaps.append(u - t)
        else:
            steps.append(math.dist(a, b) / math.sqrt(len(a)))
    if gaps and (not tolerant or len(rows) < 14 or len(gaps) != 1
                 or gaps[0] > 450_000 or len(steps) < 12):
        return None
    profile = tuple(map(statistics.fmean, zip(*(p for _, p in rows))))
    return aw.gt.Window(start, profile, statistics.median(steps))


def grid(peers, offset, end):
    slots = {peer: {t: [] for t in range(0, end, 3)} for peer in peers}
    for peer, samples in peers.items():
        for sample in samples:
            tick = round((sample['seconds'] - offset) * 1e6)
            index, local = divmod(tick, WIDTH)
            if 0 <= index * 3 < end:
                slots[peer][index * 3].append((local, aw.normalized(sample['amplitude'], 4)))
    return slots


def classify(slots, cutoff, reference):
    both = sorted(set.intersection(*(set(ws) for ws in slots.values())))
    joint = [dict(start=t, score=statistics.fmean(ws[t].movement for ws in slots.values()))
             for t in both]
    runs = aw.detect(joint, cutoff)
    if len(runs) != 1:
        return runs, None
    a, b = runs[0]
    left = [t for t in both if a - 21 <= t < a - 6]
    right = [t for t in both if b + 6 <= t < b + 21]
    if min(len(left), len(right)) < 2:
        return runs, None
    # Only the sign of each dot product enters the consensus.
    votes = set()
    for peer, ws in slots.items():
        before = zip(*(ws[t].profile for t in left))
        after = zip(*(ws[t].profile for t in right))
        delta = [statistics.fmean(y) - statistics.fmean(x) for x, y in zip(before, after)]
        result = aw.direction(reference[peer], delta)
        votes.add(result['relative_order'])
    return runs, votes.pop() if len(votes) == 1 else None


def simulate(groups, tolerant, cutoff, reference, expected):
    slots = {peer: {t: w for t, rows in bins.items() if (w := score(t, rows, tolerant))}
             for peer, bins in groups.items()}
    initial = classify(slots, cutoff, reference)
    counts = {'all': Counter(), 'during_action': Counter()}
    for peer, bins in groups.items():
        for t, rows in bins.items():
            for i, (tick, _) in enumerate(rows):
                changed = slots[peer].copy()
                changed.pop(t, None)
                w = score(t, rows[:i] + rows[i+1:], tolerant)
                if w:
                    changed[t] = w
                events, vote = classify({**slots, peer: changed}, cutoff, reference)
                seconds = t + tick / 1e6
                # The arm trial's analysis minute starts seven seconds into the recording.
                action = (35 <= seconds < 45 if expected in ('same', 'reverse')
                          else 23 <= seconds < 33)
                keys = ['all']
                if action and expected != 'ordinary':
                    keys.append('during_action')
                for key in keys:
                    count = counts[key]
                    count['trials'] += 1
                    count['event'] += bool(events)
                    count['changed_intervals'] += events != initial[0]
                    if expected in ('same', 'reverse'):
                        hit = any(a < 45 and b > 35 for a, b in events)
                        count['crossing'] += hit
                        count['correct_direction'] += hit and vote == expected
                        count['wrong_direction'] += hit and vote is not None and vote != expected
                    else:
                        count['false_direction'] += vote is not None
    return dict(initial=initial, **counts)


def analyze(walks, arms, ordinary):
    if not walks:
        raise ValueError('A calibration walk is required')
    results = []
    ids, seen = set(), set()
    inputs = [(p, 'walk', 0) for p in walks] + [(p, 'arms', 7) for p in arms]
    if ordinary:
        inputs.append((ordinary, 'ordinary', 6.269469575))
    for index, (path, kind, offset) in enumerate(inputs):
        bg = kind != 'walk'
        sid, route, source, hashes, peers, _ = aw.load(path, bg)
        if sid in ids or seen.intersection(hashes):
            raise ValueError('Duplicated session or overlapping records')
        ids.add(sid)
        seen.update(hashes)
        joint, slots = aw.paired_windows(peers, 4, bg, offset)
        if not joint:
            raise ValueError(f'{sid}: no joint coverage')
        if index == 0:
            origin, points = source, route
            if any(sum(w['segment'] == label for w in joint) < 2
                   for label in ('first', 'crossing', 'second')):
                raise ValueError('Insufficient joint calibration coverage')
            cutoff = aw.threshold(joint)
            reference = aw.contrasts(joint, slots, aw.detect(joint, cutoff))
            if cutoff is None or any(v is None for v in reference.values()):
                raise ValueError('First walk needs a threshold and a unique reference event')
        if source != origin or (not bg and route not in (points, points[::-1])):
            raise ValueError('Incompatible source or route')
        expected = kind if bg else ('same' if points == route else 'reverse')
        groups = grid(peers, offset, 60 if bg else 72)
        strict = simulate(groups, False, cutoff, reference, expected)
        original = aw.event_report(joint, slots, cutoff, reference)
        if strict['initial'] != (original['events'], original['consensus']):
            raise ValueError(f'{sid}: strict replay mismatch')
        results.append(dict(session=sid, kind=expected, strict=strict,
                            intact=simulate(groups, True, cutoff, reference, expected)))
    return dict(cutoff=cutoff, sessions=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('walks', nargs='+', type=Path, help='Calibration first, then walks')
    parser.add_argument('--arms', action='append', type=Path, default=[], help='75 s arm control')
    parser.add_argument('--ordinary', type=Path, help='December 19 ordinary minute c07eb779')
    args = parser.parse_args()
    try:
        print(json.dumps(analyze(args.walks, args.arms, args.ordinary), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
