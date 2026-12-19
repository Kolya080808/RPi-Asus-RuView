"""Bounded PC capture and offline replay of GT eth6 CSI from two repeaters."""
import argparse
from contextlib import closing
import datetime
import json
import logging
from pathlib import Path
import re
import shlex
import socket
import struct
import sys
import time
import uuid

import paramiko

import rollback
from deploy_panel import save_manifest
from live_motion import ROOT
from decoder import text_records
from panel_signal import measurements
from web_panel import CAPTURE_PEER, router_script

GT = '192.168.50.1'
PEERS = {'AX56': CAPTURE_PEER, 'AX58': rollback.PEER}
RADIO_5 = {'AX56': 'A0:36:BC:16:85:BC', 'AX58': 'A0:36:BC:9B:BF:8C'}


def connect(interface):
    auth = json.loads((ROOT / '.secrets/local-credentials.json').read_text())['asus_main']
    client = paramiko.SSHClient()
    client.load_host_keys(str(ROOT / 'router_known_hosts'))
    sock = socket.socket()
    try:
        sock.settimeout(6)
        if interface is not None:
            if sys.platform != 'win32' or interface <= 0:
                raise ValueError('Specify a positive Windows IPv4 interface index')
            sock.setsockopt(socket.IPPROTO_IP, 31, struct.pack('!I', interface))
        sock.connect((GT, 22))
        client.connect(GT, sock=sock, username=auth['username'], password=auth['password'],
                       look_for_keys=False, allow_agent=False, auth_timeout=6, banner_timeout=6)
        if rollback.run(client, 'nvram get productid').strip() != 'GT-AX11000':
            raise RuntimeError('Unexpected GT model')
        return client
    except BaseException:
        client.close()
        sock.close()
        raise


def transfers(state):
    match = re.search(r'transfer \(to DDR\) count:\s*(\d+)', state)
    if not match:
        raise ValueError('Missing GT transfer count')
    return int(match[1])


def record(client, folder, script, with_rssi, seconds):
    with client.get_transport().open_session(timeout=5) as channel, (
            folder / 'router-stream.txt').open('xb') as stream, (
            folder / 'rssi.jsonl').open('x') as levels, (
            folder / 'receipt.jsonl').open('x') as receipts:
        channel.settimeout(6)
        channel.get_pty(width=200, height=24)
        channel.exec_command('/bin/sh -c ' + shlex.quote(script))
        start = time.monotonic()
        print(json.dumps({'start_unix': time.time()}), file=receipts, flush=True)
        next_poll = start + 1.5
        while time.monotonic() - start < seconds + 20:
            if channel.recv_ready():
                chunk = channel.recv(65536)
                elapsed = time.monotonic() - start
                stream.write(chunk)
                stream.flush()
                print(json.dumps(dict(end_byte=stream.tell(), pc_elapsed_s=elapsed)),
                      file=receipts, flush=True)
            elif channel.exit_status_ready() and channel.eof_received:
                return channel.recv_exit_status()
            else:
                time.sleep(.01)
            if with_rssi and time.monotonic() >= next_poll:
                next_poll = time.monotonic() + 1
                row = {'pc_elapsed_s': time.monotonic() - start}
                for name, addr in RADIO_5.items():
                    value = int(rollback.run(client, 'wl -i eth8 rssi ' + addr))
                    if not -128 < value < 0:
                        raise ValueError('Invalid 5 GHz RSSI')
                    row[name] = value
                print(json.dumps(row), file=levels, flush=True)
        raise TimeoutError('GT stream exceeded capture time plus 20 seconds')


def capture(interface, with_rssi, seconds=20):
    if not 5 <= seconds <= 90:
        raise ValueError('Capture duration must be 5 to 90 seconds')
    script = router_script(seconds, 200, dual=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = ROOT / 'recordings' / f'gt-pair-{stamp}-{uuid.uuid4().hex[:8]}'
    with closing(connect(interface)) as client:
        initial = rollback.check_gt_pair_ready(client)
        transfers(initial)
        if with_rssi:
            stations = rollback.run(client, 'wl -i eth8 assoclist').upper().split()
            if not set(RADIO_5.values()).issubset(stations):
                raise RuntimeError('Both 5 GHz stations must be associated')
        folder.mkdir(parents=True)
        print(folder, flush=True)
        (folder / 'operation.sh').write_text(script)
        plan = rollback.manifest()
        entry = dict(folder=str(folder.relative_to(ROOT)), initial=initial, interface='eth6',
                     peers=list(PEERS.values()), seconds=seconds, interval_ms=200,
                     rssi_5ghz=with_rssi, remote_files=[], processes=['csimond 23 64', 'sleep'],
                     rollback='operation.sh EXIT and check_direct_gt_idle', status='prepared')
        plan.setdefault('direct_gt_pair', []).append(entry)
        save_manifest(plan)
        try:
            entry['exit'] = record(client, folder, script, with_rssi, seconds)
        finally:
            entry['status'] = 'verification_required'
            try:
                with closing(connect(interface)) as verifier:
                    entry['final'] = rollback.check_direct_gt_idle(verifier)
                    entry['status'] = 'restored'
                    rollback.check_gt_pair_ready(verifier)
            finally:
                (folder / 'capture.json').write_text(json.dumps(entry, indent=2))
                save_manifest(plan)
        if entry['exit']:
            raise RuntimeError('GT capture failed, inspect retained stream')
    return folder


def split(records):
    groups = {name: [] for name in PEERS}
    names = {bytes.fromhex(addr.replace(':', '')): name for name, addr in PEERS.items()}
    previous = ap = None
    elapsed = 0
    for index, raw in enumerate(records):
        if len(raw) != 2048 or raw[4:10] not in names:
            raise ValueError(f'Incomplete or unexpected GT record at {index}')
        timer = struct.unpack_from('<I', raw, 20)[0]
        if previous is None:
            ap = raw[10:16]
        else:
            delta = (timer - previous) % 2**32
            if delta > 10_000_000 or ap != raw[10:16]:
                raise ValueError(f'GT clock or AP changed at {index}')
            elapsed += delta
        previous = timer
        groups[names[raw[4:10]]].append((index, elapsed, raw))
    if any(len(group) < 2 for group in groups.values()):
        raise ValueError('Need at least two records per repeater')
    return groups


def replay(folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    meta = json.loads((folder / 'capture.json').read_text())
    if meta['interval_ms'] != 200 or set(meta['peers']) != set(PEERS.values()):
        raise ValueError('Expected GT pair at 200 ms')
    groups = split(text_records((folder / 'router-stream.txt').read_text()))
    count = sum(map(len, groups.values()))
    delta = transfers(meta['final']) - transfers(meta['initial'])
    report = dict(saved=count, transfers=delta, difference=delta-count)
    if delta != count:
        logging.warning('Transfer count %d differs from saved records %d', delta, count)
    figure, axes = plt.subplots(2, 1, sharex=True, sharey=True, figsize=(10, 5))
    for axis, (name, group) in zip(axes, groups.items()):
        data = measurements(((i, raw) for i, _, raw in group), 200)
        summary = data['summary']
        if summary['invalid_records'] or not summary['timeline_continuous']:
            raise ValueError(f'{name}: unusable GT profile or timeline')
        report[name] = summary
        axis.plot([t / 1e6 for _, t, _ in group], [s['step'] for s in data['samples']],
                  color='#006a75' if name == 'AX56' else '#a14e10')
        axis.set_ylabel(name + ' change')
    axes[-1].set_xlabel('Seconds from first GT record (provisional)')
    figure.tight_layout()
    output = folder / ('replay-' + uuid.uuid4().hex[:8])
    output.mkdir()
    figure.savefig(output / 'pair.png', dpi=140)
    plt.close(figure)
    for name, group in groups.items():
        with (output / (name + '.jsonl')).open('x') as stream:
            for index, ticks, raw in group:
                print(json.dumps(dict(stream_index=index, gt_ticks=ticks, raw_hex=raw.hex())), file=stream)
    (output / 'summary.json').write_text(json.dumps(report, indent=2))
    print(output, count, 'records, transfer difference', delta-count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--replay', type=Path)
    mode.add_argument('--capture', action='store_true', help='Run one bounded GT capture')
    parser.add_argument('--seconds', type=int, help='GT capture duration, 5 to 90 seconds (default 20)')
    parser.add_argument('--interface-index', type=int)
    parser.add_argument('--rssi', action='store_true', help='Also sample GT eth8 signal levels')
    args = parser.parse_args()
    if args.replay and (args.rssi or args.interface_index is not None or args.seconds is not None):
        parser.error('Network options require --capture')
    seconds = 20 if args.seconds is None else args.seconds
    replay(args.replay if args.replay else capture(args.interface_index, args.rssi, seconds))


if __name__ == '__main__':
    main()
