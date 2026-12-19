"""Import completed PC GT streams over the existing pinned Pi connection."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shlex
import uuid
import zlib

import deploy_panel as deploy
from gt_pair import PEERS
from decoder import PROFILE, text_records
from web_panel import link_measurements, MAX_RECORDS


def build(folder):
    capture = json.loads((folder / 'capture.json').read_text())
    paired = 'peers' in capture
    if paired:
        if capture['exit'] or capture['status'] != 'restored' or set(capture['peers']) != set(PEERS.values()):
            raise ValueError('Expected a completed GT pair')
    elif capture['error'] or capture['peer'] != PEERS['AX56']:
        raise ValueError('Expected a completed AX56 session')
    data = (folder / 'router-stream.txt').read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    sid = str(uuid.uuid5(uuid.NAMESPACE_URL, 'ruview-pc/' + digest))
    rows = list(text_records(data.decode('ascii')))
    if not 0 < len(rows) <= MAX_RECORDS or any(len(row) != 2048 for row in rows):
        raise ValueError('Incomplete PC stream')
    if not paired and (len(rows) != capture['records'] or
                       any(row[4:10].hex(':').upper() != capture['peer'] for row in rows)):
        raise ValueError('Unexpected single-link stream')
    stamp = re.search(r'\d{8}T\d{6}Z', folder.name).group()
    start = datetime.datetime.strptime(stamp, '%Y%m%dT%H%M%SZ').replace(
        tzinfo=datetime.timezone.utc).timestamp()
    experiment = folder / 'experiment.json'
    if experiment.exists():
        start = json.loads(experiment.read_text()).get('started_unix', start)
    meta = dict(interface='eth6', decoder=PROFILE, interval_ms=capture['interval_ms'],
                link='both' if paired else 'AX56', peer=capture.get('peer'),
                peers=capture.get('peers', [capture.get('peer')]), pc_source=folder.name,
                stream_sha256=digest, clock='PC operation start, provisional GT elapsed time')
    levels = folder / 'rssi.jsonl'
    if levels.exists():
        meta['pc_rssi'] = [json.loads(line) for line in levels.read_text().splitlines()]
    replay = link_measurements(list(enumerate(rows)), meta)
    summary = replay['summary']
    if summary['invalid_records'] or not summary['timeline_continuous']:
        raise ValueError('Unsupported recording')
    return dict(id=sid, start=start, end=start + summary['duration_s'], metadata=meta,
                raw=[row.hex() for row in rows])


# Runs from stdin data in one SQLite transaction. Compare the entire imported
# row set before accepting a retry or reverting an unchanged import.
REMOTE = """
import json, sqlite3, sys, zlib
mode = sys.argv[1]
items = json.loads(zlib.decompress(sys.stdin.buffer.read()))
db = sqlite3.connect('file:/home/pi/ruview-lab/history.sqlite3?mode=rw', uri=True)
with db:
    db.execute('BEGIN IMMEDIATE' if mode in ('apply','undo') else 'BEGIN')
    if db.execute("SELECT 1 FROM sessions WHERE status IN ('running','paused')").fetchone():
        raise RuntimeError('Active capture')
    for item in items:
        sid = item['id']
        header = (sid,item['start'],item['end'],'captured',json.dumps(item['metadata']),'')
        rows = [(sid,i,bytes.fromhex(raw),'{}') for i,raw in enumerate(item['raw'])]
        old = db.execute('SELECT * FROM sessions WHERE id=?',(sid,)).fetchone()
        if old is None and mode == 'apply':
            db.execute('INSERT INTO sessions VALUES (?,?,?,?,?,?)',header)
            db.executemany('INSERT INTO records VALUES (?,?,?,?)',rows)
            old = db.execute('SELECT * FROM sessions WHERE id=?',(sid,)).fetchone()
        if old is None and mode == 'check':
            print(sid,'pending',len(rows))
            continue
        if old != header or db.execute('SELECT * FROM records WHERE session=? ORDER BY seq',(sid,)).fetchall()!=rows:
            raise RuntimeError('Session changed or absent: '+sid)
        if mode == 'undo':
            if db.execute('SELECT 1 FROM session_annotations WHERE session=?',(sid,)).fetchone():
                raise RuntimeError('Annotated session')
            db.execute('DELETE FROM records WHERE session=?',(sid,))
            db.execute('DELETE FROM sessions WHERE id=?',(sid,))
        print(sid,mode,len(rows))
"""


def run(mode, folders=None):
    manifest = deploy.load_manifest()
    if folders:
        names = [str(p.resolve().relative_to((deploy.ROOT / 'recordings').resolve())) for p in folders]
    else:
        names = manifest['gt_imports'][-1]['folders']
    items = [build(deploy.ROOT / 'recordings' / name) for name in names]
    ids = [item['id'] for item in items]
    with deploy.connect() as client:
        if mode == 'prepare':
            plan = dict(folders=names, ids=ids, before=deploy.database_state(client), status='prepared')
            manifest.setdefault('gt_imports', []).append(plan)
            deploy.save_manifest(manifest)
            mode = 'check'
        plan = manifest['gt_imports'][-1]
        if ids != plan['ids'] or len(set(ids)) != len(ids):
            raise ValueError('Import sources changed or duplicated')
        if mode == 'apply':
            if plan['status'] != 'checked' or deploy.database_state(client) != plan['before']:
                raise RuntimeError('Require a checked import against unchanged history')
        if mode == 'undo' and plan['status'] != 'applied':
            raise RuntimeError('Only an applied import can be reverted')
        command = 'python3 -c ' + shlex.quote(REMOTE) + ' ' + mode
        stdin, stdout, stderr = client.exec_command(command, timeout=60)
        stdin.write(zlib.compress(json.dumps(items).encode()))
        stdin.channel.shutdown_write()
        result = stdout.read().decode()
        if stdout.channel.recv_exit_status():
            raise RuntimeError(stderr.read().decode())
        print(result)
        if mode == 'check' and plan['status'] == 'prepared':
            if result.count(' pending ') != len(ids):
                raise RuntimeError('Refusing to take ownership of pre-existing sessions')
            plan['status'] = 'checked'
            deploy.save_manifest(manifest)
        if mode in ('apply', 'undo'):
            plan['status'] = 'applied' if mode == 'apply' else 'rolled_back'
            plan['after'] = deploy.database_state(client)
            deploy.save_manifest(manifest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['prepare', 'check', 'apply', 'verify'])
    parser.add_argument('folders', nargs='*', type=Path)
    args = parser.parse_args()
    if bool(args.folders) != (args.mode == 'prepare'):
        parser.error('Supply folders only with prepare')
    run(args.mode, args.folders)
