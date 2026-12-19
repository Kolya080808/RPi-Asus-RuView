# Project handoff

## December 19, 2026 — single-frame sensitivity

Added the offline [loss comparison](EXPERIMENTS.md#single-frame-loss-replay--december-19-2026)
in `scripts/check_gt_losses.py`. In 299 simulations removing a crossing
frame from walks 2–4 the candidate preserved 278 detections versus 116
with strict rejection. Walk 4 motivated the rule. No control produced
an event, but direction remained unresolved on walks 3 and 4.
Keep the panel unchanged pending a fresh reverse walk.

PC checks: `.venv/Scripts/python.exe -m unittest discover -s tests -q`
ran 236 tests (227 passed, nine skipped on Windows). Event totals matched
a separate raw NumPy replay. For each walk, removing the eighth frame
in windows at 12, 24, 36, 39, 42, 48, 57 and 63 s on each link under
each rule gave the same intervals and consensus as the original event
scorer on those window tables (128 comparisons).

## December 19, 2026 — independent reverse walk

The fixed detector missed 8ff519d3 because one AX56 gap invalidated
the middle crossing window. An exploratory replay using intact pairs
recovered the event but the peers disagreed on direction. See
[validation](EXPERIMENTS.md#independent-b-to-a-validation--december-19-2026).
The original scoring code and device configuration are unchanged.

## December 19, 2026 — second arm control at B

1a9a6b49 exceeded the fixed cutoff twice without consecutive high windows.
Both B controls avoided sustained events with the first calibration and
produced false events with the third. Only the first false event had
direction consensus. See [experiments](EXPERIMENTS.md) for the exploratory
before/after comparison. All five exports are available locally.

## December 19, 2026 — arm control at B

d49f613a had 748 usable records. No travel event at the original cutoff,
but calibration on the third walk falsely indicated A to B during arm
movement. See [control results](EXPERIMENTS.md#fixed-point-arm-control-at-b--december-19-2026).
Keep the original detector fixed for the next control.

## December 19, 2026 — offline dual-link motion comparison

`scripts/analyze_gt_walks.py` replays the three operator-confirmed walks
and the ordinary minute. Four interleaved amplitude groups reduced the
large stationary steps. The first walk calibrated a 0.04361905 joint
threshold. The other two produced one sustained event each. The reverse
direction agreed on both links, the third direction did not. All 47
individual stop windows from those two trials failed the absolute point
radius test. Do not infer position from this motion score.

See [reproduction and limitations](EXPERIMENTS.md#four-interleaved-gt-amplitude-groups--december-19-2026)
and [the fixed-point control](NEXT-STEPS.md). The user reports following
the agreed cues unless they say otherwise. Keep this separate from
independent timing observations. No device deployment or new capture.

PC checks used `.venv/Scripts/python.exe -m unittest discover -s tests -q`
(231 total, 222 passed, nine skipped on Windows). A separate NumPy replay
read LE int16 pairs directly at bytes [96,320), unwrapped the timer at
offset 20 and recomputed both links without importing the project decoder.
It matched all 73 joint window starts and scores to within 2e-17.

## December 19, 2026 — third walk

c18dc0f0 reversed the earlier AX56 A/B ordering. Both step bands also
occurred in ordinary background. See [experiments](EXPERIMENTS.md).
The offline comparison above supersedes the original movement baseline.

## December 19, 2026 — reverse walk

2dc3174c completed B to A. Lower AX56 step at B repeated, but no reverse
window passed the first walk's profile radius check. See [experiments](EXPERIMENTS.md).
The operator subsequently confirmed reverse timing.

## December 19, 2026 — first dual-link walk

Session 954f7428 completed with 745 records. The planned B interval had
a lower median step on AX56 than A. The operator confirmed the 10 s
crossing and cue timing. Other movement remains possible.
See [experiments](EXPERIMENTS.md) for replay results.

## December 19, 2026 — panel deployment and PC history

Applied panel operation `20261219T133627Z-17d92f` and imported six completed
PC recordings. Pi now has 19 sessions, 5,496 records and three saved points.
All six measurement endpoints replayed successfully. See [panel notes](PANEL.md).
Pi SSH to GT failed with permission denied. The GT authorized_keys file
was empty. The Pi public identity matched the original deployment manifest.
The approved collector access restoration passed an SSH check from Pi.
The subsequent dual panel test saved 195 records, bringing history to 20
sessions and 5,691 records before the guided walk.

## December 19, 2026 — dual background at 16:24 Moscow

The [ordinary background](EXPERIMENTS.md#ordinary-dual-link-background--december-19-2026)
is saved. Wait for the operator's readiness before starting A to B.
Use the same dual capture at 200 ms with RSSI, a padded minute and
independently observed transition times.

## December 19, 2026 — concurrent GT capture

GT eth6 delivered [two concurrent streams](EXPERIMENTS.md#concurrent-gt-measurements-of-ax56-and-ax58--december-19-2026).
Both repeaters use GT upstream. No direct repeater pair was observed.
The [PC recorder](RECORDING.md#dual-gt-recorder) retained 200 of 200 transfers
in the follow-up with 5 GHz RSSI. The initial mismatch remains unexplained.

## December 19, 2026 — repeat at 14:41 Moscow

The [second seated minute](EXPERIMENTS.md#seated-c-repeat--december-19-2026)
showed greater median variation than the first. The operator reported mouse
use and could not verify his brother's movements. Keep both trials. A fully
still two-person baseline remains unverified.

## December 19, 2026 — first seated reference captured

The planned minute at C has 600 usable frames. Confirm the actual stops,
timing and any activity with the operator before interpreting the
[comparison](EXPERIMENTS.md#planned-seated-reference-c--december-19-2026).
The A to B calibration remains pending.

## December 12, 2026 — empty-apartment reference saved

The PC retained 598 full GT records from the current AX56 link during a
user-reported empty minute. See [the background measurements](EXPERIMENTS.md#empty-apartment-direct-gt-to-pc--december-12-2026).
The next occupied two-point trial can use the same direct PC path and
100 ms interval. Prepare independent timing and position marks before capture.

## November 16, 2026 — GT calibration preflight

Pi read-only inspection found the panel active with 13 sessions, 2,120 records,
zero saved reference points and zero annotations across all sessions.
The operator was unavailable for the two
physical stops. No session was started. The next field step is the first
annotated near/far calibration on the GT/AX56 link. Check its export with
`--check-calibration` before collecting the reversed held-out session.
See the [recording protocol](RECORDING.md#offline-gt-two-point-evaluation).

The optional Pi read clock and standalone calibration check were implemented
and tested on the PC. The installed panel does not yet write these timestamps.
Existing exports can still be checked. The phone-to-replay time offset needs
an independent observation even when Pi read timestamps are available.

PC verification used `python -m unittest discover -s tests -q` (206 passed,
9 skipped on Windows), the Linux-only `test_native*.py` suite (all 9 passed
under WSL with the local test binaries), and `node --test tests/test_panel_ui.cjs`
(10 passed). The saved AX58 stream also reproduced the candidate slice and
provided a [low-bit padding check](EXPERIMENTS.md#ax58-candidate-word-alignment--november-16-2026).

## End-of-day checkpoint — November 13, 2026

Resume with one GT calibration session and one separately recorded, reversed
held-out session on the same GT/AX56 link, once device work is authorized.
Mark the same two physical points, allow about 20 seconds per observed stop,
and save the two annotated panel v2 exports. The exact points and clock
alignment still require field observations. [Protocol and PC scorer](RECORDING.md#offline-gt-two-point-evaluation).

PC loopback rehearsal verified that actual panel downloads and SQLite produce
identical scores. A short or gap-covered reference now produces explicit
coverage diagnostics with no two-point accuracy. The panel clock and form
endpoint fixes are local only. No Pi access or deployment is needed to score
existing exports. AX58 decoding remains parked at the 112-byte candidate
slice pending producer evidence. The working tree on main is uncommitted.
For verification, 203 Python tests passed on Windows and the remaining nine
Linux-only tests passed locally under WSL. Ten Node UI tests passed. At
closeout the inspector still reported nine AX58 frames, seven two-apart pairs
and an identical suffix within each parity starting at payload offset 208.

## GT controls and offline evaluator — November 13, 2026

Replayed both September trials locally. A fixed-position activity change
produced a profile shift comparable in magnitude to the near/far difference.
Five control windows all fell outside the two-point calibration radii. The
controls lack independent position labels. See [EXPERIMENTS.md](EXPERIMENTS.md)
for the directional and matched-movement checks. The [offline evaluator](RECORDING.md#offline-gt-two-point-evaluation)
now scores separate, observed sessions and compares four simple baselines.
The remaining empirical step is the reversed-order GT repeat on marked points.
No hardware or panel deployment changed.

## Offline AX58 checkpoint — November 13, 2026

Later the same day the loader search identified a populated two-chain image
and the candidate report addresses. Runtime selection and component stores
remain unverified. AX58 interpretation is parked pending producer evidence.
A local GT window comparison found reproducible near/far separation within
one traversal and overlap for middle/far. An independently labelled GT repeat
is the next practical milestone. Details in [EXPERIMENTS.md](EXPERIMENTS.md).

Resumed from November 2 on main at bc2f482. Seven same-parity comparisons
and the exact-build DMA path narrow the candidate coefficient slice to
[96,208) for this trial. The inspector now reports same-parity differences.
The component and tone/chain mapping is open. See [EXPERIMENTS.md](EXPERIMENTS.md)
for the evidence and [NEXT-STEPS.md](NEXT-STEPS.md) for the offline continuation.

## End-of-session checkpoint — November 2, 2026

User requested stopping for today after documentation reconciliation. No further
device work or capture is queued. Preserve all current uncommitted changes:
saved-record replay repair (already deployed on Pi), bounded AX58 supervisor
and readiness handshake, temporary Pi roaming/rollback, and offline payload audit.
No commit, tag or remote push was made. Devices were restored after the trial;
the earlier panel deployment intentionally remains applied.

Resume with offline PHY packing/valid-length identification in NEXT-STEPS.md.
The single active-trial authorization was consumed; no new trial follows
implicitly from this checkpoint. Confirm Pi availability when a future task
actually requires access. Existing recordings, build artifacts, deployment.json
and credentials remain local/ignored; Git alone does not contain the operational
baseline or reproduce the retained device evidence. Do not force-add them.

Validation is staged: full suite before the offline audit had 178 passes/nine
opt-in skips; the later audit added five passing tests and reran 20 raw-pipeline
tests. Nine Node UI tests and the separate five supervisor/four reader Linux
tests passed earlier. Final closeout changes are documentation only; diff check
passed. No claim of a full post-audit suite rerun or sustained device validation.

## Offline AX58 audit completed — November 2, 2026

The nine retained datagrams match the known Pi/AP addresses. Payload word 16 is
0x02011004, different from the GT gate; word 20 is a candidate timer whose
intervals differ from receive time. No AX58 IQ decoder or motion interpretation
has been enabled. New bounded audit script and five synthetic tests reproduce
structural findings; 20 raw-pipeline regressions also pass. Detailed offsets,
clock discrepancies and evidence are in EXPERIMENTS.md. No devices changed.
Next unresolved task is PHY packing/valid-length identification, then independent
validation with known conditions and bounded Pi transport integration.

## Active trial completed and devices restored — November 2, 2026

AX58 operation ee8a83f9ee78 produced nine complete raw Netlink datagrams;
independent parsing, journal replay and the radio transfer-count delta agree.
Raw AX58 data is now confirmed for this exact AP/Pi configuration, but the
payload is still undecoded. Pi was the wireless peer; reception/storage for this
trial ran on PC, not a live Pi collector. The one-trial authorization was used.

Pi roam 70f638a52d74 returned to its original AX56 BSSID and unchanged NM profile;
scoped cleanup and final checks passed for both devices. Neither device rebooted.
Final local checks: 178 Python tests passed, nine opt-in skips; nine Node tests
passed; diff check passed. Separate Linux native checks passed before dispatch.
Source state, exact-file scope and checks are in deployment.json; actual evidence,
limits and next work are in EXPERIMENTS.md. Continue offline AX58 format analysis
before another device experiment. Preserve all earlier panel-repair changes.

## Historical preflight before the successful trial - November 1-2, 2026

The user explicitly accepted one short active AX58 capture despite hang/reboot
and client interruption. Built a fixed AP/Pi supervisor, post-bind reader
readiness and a separate active manifest/rollback scope. No active trial has
been dispatched. Existing panel-repair edits remain preserved and deployed.

Fresh device checks identified the GT Managed backhaul on eth2 (not selected)
and Pi initially associated with virtual AP wl0.1. The exact installed module
hash matches the retained release. Later preparation refused because wl0.1's
association list was empty. Pi remained reachable; its cached active BSSID
independently showed the documented AX56 address A0:36:BC:16:85:B9. AX58's target
virtual AP BSSID is A0:36:BC:9B:BF:8A. No Wi-Fi scan or forced reconnect occurred.
At this preflight checkpoint reassociation approval was still pending. It was
subsequently granted and the one-shot trial completed, as recorded above.

Active prepare created no manifest entry; no helper upload, CSI command mutation
or remote setting change occurred. Baseline/evidence: recordings/ax58-active-20261101/.
Local Linux fake-wl tests initially failed because the fixture had CRLF; after
fixing it, all five supervisor tests passed (normal/readiness/add/enable/HUP).
Four Linux reader tests passed; five PC plan guards now pass, including Pi
roaming away. Full suite before the last guard addition: 183 discovered, 174
passed/nine opt-in skips, 79.718 s. Diff check passed. Exact proposed runtime and
recovery limits are in AX58-READER.md and ROLLBACK.md. Do not equate these local
results with driver safety, real CSI, live Pi forwarding or successful rollback
of an active monitor on the device.

Additional access observations: GT login using Pi's existing collector key was
refused; direct pinned GT login with the stored credential succeeded read-only.
An AX56 Paramiko attempt failed during host-key verification with a DSA parameter
error, before device diagnostics; no verification bypass or key change was made.
These are separate access issues, not evidence of device identity changes.

## Saved-record replay repaired and deployed — November 1, 2026

The user authorized choosing the next useful task while AX58 stays on the home
network. Selected the known panel replay failure; no further receiver fixtures
or radio experiments. Commit at restart: `91f133e`, clean working tree. Pi
availability was confirmed by the user and a read-only check.

Saved replay now segments ambiguous device-timer jumps without discarding raw
records or inventing a global time axis. Discontinuous sessions expose local
segment clocks, global seconds/duration null, and explicit break metadata. UI
uses record order and disables timed playback/new time labels; original labels
remain retained. LiveSignal's strict guard is unchanged. API contract: PANEL.md
and API.openapi.json. A restarted live window cannot plot null clocks at zero.

Deployment `20261101T181210Z-31c28c` applied/verified through existing panel-only
rollback, with checks before/after. Existing service briefly restarted; no
router, package, startup or schema change. Whole-history counts/raw digest
unchanged. The original 21-record October 20 session now returns HTTP 200,
one break/two segments; exact records and annotations match the before export.
Its first 1,186.090651 s candidate delta remains unexplained, not silently fixed.
Evidence: `recordings/replay-repair-20261101/`; backups/baseline in the deployment
manifest and corresponding panel-deploy directory. No new capture occurred.

Validation: full Python suite 174 discovered, 170 passed/four opt-in skips,
78.310 s; nine Node UI tests passed; diff check passed. Browser visual inspection
was not performed. AX58 source acquisition remains blocked under the existing
home-network constraint. Next separate panel investigation is initial-record
provenance; handling the uncertainty does not resolve its source.

## Ordinary source-acquisition decision point — October 28, 2026

After the Pi receiver check, returned to the actual AX58 source blocker.
Searched 31,934 additional documentation/script files (345,077,733 bytes) in the
retained GPL archive; no matching CSI acquisition documentation was found in
that scope. Official quick-start and Nexmon CSI upstream documentation also
provided no applicable stock AX58 procedure. Exact limits, links and retained
search evidence are in REPEATER-CSI-RESEARCH.md. No device access or code change
occurred in this review; current uncommitted work remains preserved.

Prepared concrete isolated-bench conditions in AX58-READER.md and updated
NEXT-STEPS.md. The user subsequently declined: AX58 must remain in the home
network. The isolated bench is not selected and is no longer awaiting approval.
Do not remove AX58 from service or activate the unqualified path. The live
acquisition goal is blocked under the current network-stability constraint;
materially new applicable compatibility evidence is needed to revisit it. Do not
resume driver-failure research, silently switch the target, or repeat receiver
fixtures as if they closed this blocker.

## Pi synthetic receiver acceptance — October 28, 2026

Continued autonomously with a bounded Pi check, after documenting and testing
its exact rollback scope. Added `scripts/pi_transport_probe.py`, six local tests,
and `rollback.py --pi-transport-only`. Operation `39ab258501ff` wrote only three
files under its unique temporary directory; no packages, settings, panel files,
credentials or router commands changed. Code ran from memory with bytecode off.

Pi received/journaled a generated 69,118-byte, 32-frame stream without mismatch;
SQLite quick_check passed. Files were retained on PC, then exact-file rollback
and an independent final inspection passed; manifest status is `restored`.
Pi boot and active panel state match baseline. PC replay independently yields
32 raw-only frames. This confirms Pi runtime/basic journal compatibility, not
real CSI, live SSH receipt on Pi, sustained capacity or active AX58 acquisition.
Evidence/limits: EXPERIMENTS.md; recovery scope: ROLLBACK.md.
Full local suite: 172 tests, 168 passed/four opt-in Linux skips (78.343 s);
six targeted probe tests and `git diff --check` passed.

## Receive-layer implementation — October 28, 2026

Following the user's request for autonomous continuation, implemented
`src/raw_transport.py` for bounded receipt from an already-started SSH channel
into the raw journal, with separate durable stderr and transport metadata.
It checks drained EOF and exit status, preserves partial failures, and does not
run device commands or decode AX58 as GT. Added `live-stream` provenance to the
journal validator; existing source origins remain valid. Older validators need
updating for that additive value. Full contract is in RAW-PIPELINE.md.

Tests include a real SSH socket pair wholly within the PC, without a listening
service or device connection. No Pi/router deployment, activation or manifest
change occurred; device rollback scope is unchanged. Active source acquisition,
Pi integration/capacity and AX58 decoding remain unfinished. This work supplies
the transport receiver required by that goal, not another offline importer.
Full local suite: 166 discovered, 162 passed/four opt-in Linux skips (78.079 s);
`git diff --check` passed. Evidence and commands are in EXPERIMENTS.md.

## Current scope and Pi availability — October 28, 2026

The user requested more caution after reporting safeguards and explicitly said
vulnerability discovery is not the task. Continue ordinary CSI acquisition and
compatibility work; do not expand the earlier synthetic failure scenarios. Keep
all existing research/code changes and evidence. The live AX58/Pi deliverable
remains unfinished; the passive reader result does not validate active capture.
NEXT-STEPS.md now separates the current acquisition plan from historical reviews.

One bounded SSH attempt to Pi timed out before remote commands ran. After the
user reconfirmed availability, one retry succeeded using the existing lab key
and strict known-host verification. Observed: aarch64, Python 3.13.5, panel
service active, project directory present, 11,444,280 KiB free on its filesystem
(18% used). This confirms access and basic readiness only, not CSI throughput
or panel endpoint acceptance. No remote changes or capture were made.

## Guarded ADD / association matrix — October 28, 2026

Continued PC-only investigation of alternative activation, retaining all prior
edits. Extended the local ARM harness with `--activation-matrix` and four tests
covering six states. The guarded ADD path handles absent peers but can return
success without binding/timer readiness. Explicit subsequent callback invocation
faults with an unbound slot, or after timer allocation failure. Normal binding
and SCB-init controls pass. Callback execution after failed init is hypothetical;
caller suppression and runtime concurrency are not proven. Do not promote these
results to a new historical-incident cause or a command-order workaround.

The new section in REPEATER-CSI-RESEARCH.md records addresses, exact scope and
remaining prerequisites. Artifacts: ignored
`recordings/ax58-activation-review-20261028/`. No device, deployment, firmware,
credential or capture-history change; no commit. No active alternative has
qualified. The live AX58/Pi goal remains open pending a lifecycle-safe design.
Full suite: 157 discovered, 153 passed/four opt-in Linux skips, 78.417 s;
`git diff --check` passed. Reproduction commands/logs are in EXPERIMENTS.md.

## Local ARM execution checkpoint — October 28, 2026

User requested continuous progress rather than stopping at intermediate findings.
Added bounded PC-only `scripts/emulate_ax58_lifecycle.py` and six optional
regression tests; installed/pinned Unicorn 2.1.4 only in the PC venv/research
requirements. The exact module's real peer-lookup instructions produce an
invalid ENB write to `0x210` at `.text+0x2b561c` for a synthetic absent peer and
retained slot. Present-peer/explicit-delete controls and sequential deferred
timer freeing passed. External kernel primitives are stubbed; this is not a
device incident reproduction or complete concurrency proof.

The maintained research document records the mapped-A32 reference survey and
its alias/indirect-call limits. Evidence is under ignored
`recordings/ax58-slot-closure-20261028/`. The proposed active sequence is not
ready; do not spend another turn on idle peer queries as an alleged safety fix.
An exact source invariant or separately evaluated AX58 acquisition method is
needed. The AX58/Pi target stays open. No devices, deployment, firmware, secrets
or historical captures were modified; no commit was made.
Validation: six emulator tests passed; full Python suite discovered 153 tests,
149 passed/four opt-in Linux skips. Dependency and diff checks passed. Commands,
durations, synthetic assumptions and evidence paths are in EXPERIMENTS.md.

## CSI slot/teardown continuation — October 28, 2026

Following the user's request to continue, PC-only inspection confirmed AP cubby
deinit registration, descriptor callback dispatch and asynchronous work submission.
ADD retains a MAC before its enabled check; AP deinit skips its CSI hook while
disabled; ENB later looks up nonempty slots without guarding a zero result.
The conditional absent-peer path is now explicit, not a reproduced crash or a
claim of complete teardown coverage. All active-safety flags remain false.
No device connection, activation, forced disconnect or deployment edit occurred.

Extended the audit and mutation regression tests. Exact evidence and the remaining
slot-invalidation invariant question are in REPEATER-CSI-RESEARCH.md; reproduction
artifacts are in ignored `recordings/ax58-slot-review-20261028/`. Do not resume
device activation on the strength of another userspace peer check. The live
AX58/Pi acquisition target remains unfinished; existing edits are preserved.
Audit and four targeted tests passed. Full local Python discovery: 147 tests,
143 passed and four opt-in Linux skips; `git diff --check` passed. Exact commands
and retained logs are in EXPERIMENTS.md.

## AX58 wrapper-lock continuation — October 28, 2026

User confirmed Pi availability and authorized continuation with network stability
as a priority. Work remained PC-only. The exact module shows matching locks in
ioctl/callback wrappers, task-aware deferred freeing and an AP CSI timer teardown
hook. These narrow the previous uncertainty without proving active-path safety.
The unchecked ENB peer lookup still needs a peer/CSI-slot invariant across
separate commands. Full scheduler/free and AP teardown caller coverage remains
open; next targets and addresses are in REPEATER-CSI-RESEARCH.md.

Extended the maintained stdlib audit with exact-word/relocation checks and
added optional retained-fixture regression tests for safety flags and altered
lock/gate/free evidence. Mapping-aware reproduction and disassembly are retained
under ignored `recordings/ax58-locking-20261028/`.
The expanded audit, three targeted regression tests and `git diff --check`
passed; exact commands and limitations are recorded in EXPERIMENTS.md.
No SSH, CSI activation, remote mutation, deployment change or commit occurred.
Stage 2 and the live AX58/Pi target remain unfinished.

## Active-plan preparation and final review — October 22, 2026

Prepared the bounded active-trial design in AX58-READER.md and extended the
hash-locked audit with shutdown/callback/free-path checks. Activation and active
rollback still require the ioctl/AP-peer lifetime and timer-wrapper/free-list
locking contracts. No active runner or active deployment entry was created;
no device connection/change occurred in this final preparation/review turn.
The completed passive trial and user report remain valid below.

Final review corrected contradictory passive manifest metadata to historical
`initial_execution_gate` and `unresolved_review`, clarified the old preparation
checkpoint, and added rejection tests for wrong/reused plans, missing rollback
check and failed final cleanup. Existing changes were retained; no commit.

Validation: `.venv/Scripts/python.exe -m unittest discover -s tests -q` passed
143 discovered tests in 11.969 s (139 executed, 4 optional Linux skips), including
18 passive-wrapper tests. `node --test tests/test_panel_ui.cjs` passed 7 tests.
The exact-module audit passed; 10 mutated relocations and 5 mutated instruction
sites were each rejected using in-memory copies. Original firmware unchanged.
`git diff --check` passed. These checks do not prove active-device safety.
Next inspect shared locks/serialization in ioctl, AP teardown and timer callbacks;
do not retry active acquisition or substitute command ordering as a workaround.

## Passive AX58 trial passed — October 22, 2026

After the user explicitly accepted the explained residual lifecycle uncertainty,
implemented and executed exactly one two-second protocol-23/group-mask-2 passive
trial, with CSI disabled. Operation `b9821d3edd5f` is now `restored`, outcome
`expected-no-data`. The reader returned exit 3, eight stdout magic bytes and
the exact zero-record diagnostic in 2.059 s. No CSI was acquired or decoded.

Fresh checks before upload/receive and after cleanup found unchanged boot and
both monitor states, empty peer lists and no userspace Netlink 22/23 listener.
The exact temporary file was removed and no owned process remained. A separate
post-run SSH rollback inspection also passed. The user subsequently reported
noticing nothing unusual during the trial; this is not an instrumented network
quality measurement. Pi was unused.

Next: establish the separately bounded active peer/activation contract and AX58
raw acquisition plan. This passive result does not authorize CSI enablement,
prove active-path safety, validate protocol 22, establish decoder compatibility,
or finish live acquisition/continuous Pi decoding. Static global-notifier review
remains incomplete; the user authorized this limited trial despite that limit.
See EXPERIMENTS.md for evidence and ROLLBACK.md for the exact recovery scope.

The earlier preparation-only checkpoint below is historical; `run` now exists
and requires an exact prepared plan, dry-check and explicit risk acceptance.
Full unittest discovery passed: 141 tests, 4 optional Linux skips (137 executed);
16 passive-wrapper tests are included. `git diff --check` passed. No commit.

## Passive AX58 preparation; execution gate remains — October 22, 2026

Implemented a separate preparation-only wrapper, passive rollback scope and
10 local failure/ownership tests. Plan `b9821d3edd5f` is `prepared-blocked` in
ignored `deployment.json:passive_reader_checks`; fresh AX58 read-only baseline
and `rollback.py --passive-reader-only --check` passed. No device file/process,
socket, monitor, setting or Pi state was changed. Pi availability was confirmed
by the user but Pi was not needed. Previous self-test plans remain separate.

Exact module A32/relocation inspection and bundled GPL source agree on NULL
Netlink configuration with no identified CSI bind/unbind hook. Global socket
release notifiers and installed-kernel correspondence remain to review; see
REPEATER-CSI-RESEARCH.md. There is no execution command or flag bypass. Next
resolve that review boundary and implement the bounded passive receive action,
then refresh baseline/rollback checks before any device execution. Active AX58
acquisition, Pi decoding and the panel replay repair remain unfinished.

Local full suite: `.venv/Scripts/python.exe -m unittest discover -s tests -q`
reported 135 tests, OK with 4 optional Linux cases skipped (131 executed).
Diagnostics from deliberate failures are expected. Native receive, live stop,
Pi load and real CSI decoding were not tested. No commit was created.

## Panel deployed; replay acceptance blocked — October 20, 2026

With user authorization, deployed the existing local panel fixes as operation
`20261020T145805Z-f9c6b3`. All 17 mapped file hashes were verified; service unit
and enablement were preserved. Database counts/raw digest were unchanged by
deployment; pre/post narrow rollback checks passed. No application source edits
were made in this task. Baseline/backups and recovery are in ROLLBACK.md.

Separate bounded GT acceptance `panel-acceptance-20261020` saved session
`210ad70f-fd78-4bfb-bb92-f776e36ef038` (21 prefixes). Pause stability, resumed
arrival and stop passed; replay failed 422. Inspection of timer fields shows a
large forward jump between seq 0 and 1, not a proven reset or pause-boundary
failure. Full results/limits are in EXPERIMENTS.md. GT boot identity was unchanged;
monitor disabled, peer list empty, csimond absent; history integrity remained OK.
The new manifest plan is `acceptance_failed_cleanup_verified`, not complete.
Prior verification metadata is archived without deleting its sessions.

Local validation: deployment tests 5, web-panel tests 13, capture-worker tests 7,
and Node UI tests 7 passed. Synthetic storage-failure diagnostics were expected.
No live storage-failure injection, browser visual acceptance, endurance run or
AX58 acquisition was performed. The AX58 primary milestone remains unchanged.

## Pi availability and deployment reconciliation — October 20, 2026

The user confirmed Pi availability in this chat. Subsequent read-only SSH/SFTP
and HTTP checks found the panel active, no active capture, and all four October 6
verification sessions present. The fourth contains 119 records with status
`captured`. Fifteen of 17 deployed panel files match local hashes; source diff
shows that Pi's `web_panel.py` and `web/app.js` lack local pause-readiness and
reader-cancellation fixes. See PANEL.md for scope and resource measurements.
This supersedes any inference from the earlier local review that these fixes
were already installed. Fresh reversible deployment and acceptance remain open.
No device state was deliberately changed, no raw CSI was read, and no token was
printed or retained. No capture or remote rollback action ran. Only local
documentation was updated; the manifest was not marked verified.

## Local project review and continuation — October 20, 2026

Reviewed the maintained application, scripts, native helper, tests, web client,
API contract, map configuration and project documentation against a clean working
tree at `1c43727`. Inventoried retained recordings, firmware, archives, databases
and access files by metadata; did not open credentials/private keys or query
operational history. Vendored/generated assets were identified separately from
maintained application code. Selected deployment status fields and October 6
capture-report metadata were inspected to reconcile the queue; this is not a
fresh device inventory. No device connection or external upload occurred.

The unfinished selected target remains AX58 live acquisition and continuous
decoding on Pi. The helper's ARM socket-free test is complete, and both recorded
self-test operations are restored. `reader_probe.py` exposes only that mode;
`raw_pipeline.validate_source` accepts only synthetic/offline origins, and
`process` requires a terminal journal. No AX58 decoder or live Pi orchestration
is implemented. The next bounded substep is the separately reviewed passive
reader plan in NEXT-STEPS, with CSI still disabled. Active acquisition retains
its peer/lifecycle safety gate; the user's incident finding is not reopened.

Re-ran the hash-locked `scripts/audit_ax58_contract.py` command documented in
REPEATER-CSI-RESEARCH.md: it passed and still reports `safe_to_enable: false`.
This reproduces the static AP/up and unguarded-lookup findings, not runtime
safety or an independent new measurement. The first sensing deliverable remains
validated moving-object position; scene-change traces do not establish it.

The GT panel repair is partially complete: October 6 deployments are applied,
but its separate capture-verification entry remains `testing`. Saved short-run
results and the unclosed acceptance are now recorded in PANEL.md. Do not mark
the manifest verified from this local review or treat the old queue text as
evidence that no repair was implemented.

Local checks: `.venv/Scripts/python.exe -m unittest discover -s tests -q`
reported 125 tests in 12.130 s, OK with 4 optional Linux tests skipped
(121 executed). `node --test tests/test_panel_ui.cjs` passed all 7 tests.
Expected failure diagnostics and cleanup messages came from fixtures/mocks,
not hardware. Optional native Linux execution and live/browser device checks
were not repeated. This review changes documentation only; no application,
manifest, credential, history or device state was changed.

## Stock network export comparison completed — October 16, 2026

The user selected investigation of CSI delivery directly to a Pi IP/port without
a helper, then comparison with AX56 and a stop for today with a commit title.
Both exact-release rootfs audits completed. No working stock network CSI export
setting was identified. RemoteWL IP/port options are remote command controls,
not an identified CSI stream sender; the inspected CSI paths use local Netlink.
This is a bounded negative finding, not a proof of universal impossibility.

Fresh read-only AX56 checks matched the installed module to the saved release
hash and found both radios AP/up, one peer each, disabled/empty CSI, zero
counters and kernel-only Netlink 22/23 entries. Boot ID unchanged. No device
mutation occurred in this investigation. The helper transport can potentially
be shared, but AX56 runtime/activation and its decoder are not validated by
AX58's socket-free self-test. See [NETWORK-CSI-EXPORT.md](NETWORK-CSI-EXPORT.md)
for evidence, commands, limits and the next per-device checks.

Correction after the user's inventory reminder: TP-Link is already recorded as
RE200 AC750 in R02 near the printer. A subsequent user-requested read-only check
identified `.155` through GT DHCP hostname RE200 and its TP-Link web page.
The subsequent normal browser visit and user-authorized login resolved hardware
`RE200 5.0` and firmware `1.0.4 Build 210408 Rel.37106n (8285)`; versions were
already visible before login. The direct HTTP 401 did not establish a credential
requirement. Credentials are now stored privately. No settings were changed.
An official V5 archive with matching version/build/release was retained locally;
region and installed-image equality remain unverified. The initial decompression
limit was resolved locally; the main stream shows VxWorks 5.5.1/MT7628 markers
and MIPS startup instructions. The existing ASUS Linux/ARM helper cannot run
unchanged on this candidate platform. No CSI sender was identified; capability
labels alone are not measurements. `scripts/audit_re200_profile.py` reproduces
the bounded hash-locked classification. See NETWORK-CSI-EXPORT.md for evidence.
Normal logout was verified, no settings changed. The comparison checkpoint is
complete; RE200 acquisition would require a separate platform-specific study.
Stop at the ASUS investigation checkpoint;
actual CSI reception and live decoding remain unfinished. No commit created.

## AX58 continuation: corrected diagnostics and reader build — October 15

Found and fixed an SSH terminal-state race: final bytes could arrive after
the empty-buffer sample but before EOF handling, returning a false empty success.
Two deterministic regression tests failed before the fix and passed afterward.
Earlier empty/partial diagnostic results are not reliable absence evidence.
Fresh checks with the fix report eth1 AP=1, BSS=up and the historical peer
authenticated/associated/authorized on channel 4/20 MHz. Boot ID is unchanged.
The new exact-build offline audit establishes the CSI lookup's AP-role/up
configuration gates; it does not prove lifecycle safety or remove capture blocks.

Built a minimal static ARM Netlink reader, separate from the Python application.
Its Linux build passed four socket-free local tests. The ARM build subsequently
passed the same socket-free framing self-test on AX58 (operation `54eb642bed79`).
The temporary file was removed and boot/CSI baseline verified unchanged. See
[AX58-READER.md](AX58-READER.md) for bounds, build, evidence and unvalidated areas.
An earlier upload (`794b24803b6e`) stopped at 24,576 bytes before execution due
to a nonblocking SSH window; its exact partial file was separately inspected
and removed through narrow rollback. Window-aware stdin sending now passes a
real local SSH test transferring 65,536 bytes through a 32,768-byte window.
Both plans are restored. The full Windows suite passed 122 discovered tests
(118 executed, 4 opt-in Linux cases skipped); all 4 Linux cases passed in WSL.
Next assess passive reception with CSI disabled under a separate bounded plan. Active
CSI and the AX58 decoder remain subsequent, uncompleted work. No user input is
currently required for that preparation; no commit was created.

## Active target: AX58 live acquisition — October 15, 2026

The user corrected the scope: acquire CSI on RP-AX58 and decode continuously on
Pi, as for the router. Offline import/recovery is supporting work, not completion
of this target. Commit only after the requested working result; no commit made.

Initial bounded read-only SSH checks reached AX58 and Pi. The installed AX58
module hash matches the previously inspected firmware module. Both monitors are
disabled, lists empty and counters zero. The eth1 association list contains the
same peer as the failed October 5 probe. The initial empty `sta_info` result
was superseded after fixing the SSH race above. Pi is available with
Python 3.13.5, low load and sufficient free disk for a short bounded experiment.
Exact observations, limitations and private evidence locations are in
[EXPERIMENTS.md](EXPERIMENTS.md#ax58-live-preflight--october-15-2026).

No remote mutation, upload, monitor enable, collector or service start occurred.
Acquisition remains blocked at the new-method reset-risk gate. The original
report in `dhd_watchdog_dos.zip` and the October 13 user-confirmed finding are
already retained; do not ask the user to resubmit them or reopen milestone 1.
Validate the exact AX58 activation/peer and reader path using the retained
firmware evidence before a new reversible device plan. A successful live result requires actual raw frames, separately
validated AX58 decoding, measured delivery/timing and verified cleanup. The
historical GT-integration recommendation below is superseded by this target.

## Completed: offline recovery and legacy GT import — October 15, 2026

The next local checkpoint is complete in `src/raw_recovery.py` and the
`recover`/`import-legacy` subcommands of `scripts/raw_pipeline.py`. Recovery
copies only verified committed chunks/events from a readable `running` journal
to a new database; arrival times and incomplete tails are preserved. The new
journal stays failed/incomplete and never claims confirmed EOF or zero loss.
Corruption, size/deadline violations and SQLite sidecars cause explicit refusal;
there is no damaged-page, hot-journal or uncommitted-write repair.

Legacy import reads one selected GT session from an offline SQLite copy. It
retains exact BLOBs, original sequence gaps, metadata/logs and an ordered-record
digest. Prefix and full-payload modes are explicit; mixed 320/2048 records are
refused. Short records and incomplete source sessions remain incomplete. Input
databases are opened read-only; existing outputs are never overwritten. The
provenance and upstream status are committed without a false-success window.

Twenty-one new tests passed, including an actual child-process `os._exit` after a
committed block, independent envelope unpacking, source nonmutation, fault/limit
checks and both CLI paths. A 70-record import also verified exact order/content
across multiple ingestion chunks. The full suite passed 106 tests; py_compile and
diff checks passed. Details and limitations: [RAW-PIPELINE.md](RAW-PIPELINE.md)
and [EXPERIMENTS.md](EXPERIMENTS.md). No real private history, devices, secrets,
network collection or deployment state was accessed/changed. No commit created.

This was the offline checkpoint, not completion of the live target above.
Stage 2 remains open;
Managed-mode/reset-risk gates and live queue/timing/Pi-load evidence are unchanged.

## Offline raw journal and deferred processing — October 15, 2026

Implemented `src/raw_pipeline.py` and local-file CLI `scripts/raw_pipeline.py`.
Ingestion commits complete input chunks before parsing or decoding, with source
provenance, offsets, local import clocks and integrity metadata. Processing uses
a read-only snapshot and writes results to a different new database. Partial
envelopes, receive errors and unsupported profiles remain recoverable as raw
bytes; Netlink frames are never fed to the GT decoder. Stage/error events retain
tracebacks when storage permits. Existing output paths are refused.

The version-1 envelope is a local fixture/import format, not a deployed device
protocol. Tests cover fragmentation, errors, actual SQLite page-limit failure,
late/slow processing and CLI operation. Details: [RAW-PIPELINE.md](RAW-PIPELINE.md).
Existing panel/history, device firmware/configuration and capture blocks remain
unchanged. No new dependencies, device connections, deployment or commits.
Pi was made available by the user but was not needed. The user attributes the
intervening PC BSoD to their graphics-driver update; no project cause is inferred.

Next: interrupted-journal recovery and a verified legacy GT import adapter.
Live reader/consumer integration, queue/drop/stop behavior and Pi load are still
unverified and need a separate reversible device plan. The prototype refuses
`running` journals after an abrupt interruption rather than claiming completion.
This checkpoint does not establish repeater acquisition or finish stage 2.

## Stage 2: ordinary ADD and reader contract — October 15, 2026

Offline work begun October 14 traced ADD, enable, peer lookup and Netlink export
in the two hash-verified release modules. ADD can succeed without activating a
peer timer. Both use `wlc_scbapfind`; the exact configuration-field semantics
and Managed upstream support remain unverified. A relocation survey links the
separate CSI association initializer to `wlc_ap_scb_init` in both images.

AX58's enable path uses the lookup result without the null/state checks present
in AX56. An independent stdlib ELF/A32 check confirms this local guard difference,
not a runtime failure or the incident cause. The user's prior watchdog finding
remains separately attributed. No device probe or command-order workaround is
authorized by these results; both capture paths stay blocked.

The raw-reader contract now covers both radio-unit/protocol selections, full
2,064-byte datagrams, opaque/unvalidated type/sequence fields and consumed-ring
failure behavior. Details and limits are in REPEATER-CSI-RESEARCH.md. Evidence
and reproducible local helpers are in ignored
`recordings/managed-contract-20261014/`. Next: offline raw-storage/processing
implementation and failure tests, with GT retained as the validated baseline;
resolve the remaining peer/lifecycle gates before any repeater integration.

No application code, device state, deployment manifest, credentials or history
changed. No new dependencies, device connections or commits. This checkpoint
does not complete stage 2 or implement the planned forwarder/storage workers.

## Stage 2 started: exact-release NIC export evidence — October 13, 2026

PC-only inspection downloaded official AX56/AX58 firmware images and verified
both published image hashes. Both NIC modules contain CSI Netlink export code;
AX58 GPL target selection and 25 byte-identical CSI function bodies link the
previously missing NIC implementation evidence to the release image. Both
handlers reject command 5, so the shared ADD_AP constant is not a viable
command substitution. A separate struct-based ELF/A32 check confirmed this
narrow static finding. Details, caveats and the method matrix are in
REPEATER-CSI-RESEARCH.md; checks and tool limitations are in EXPERIMENTS.md.

The user reaffirmed off-router receipt/storage and decoding. RECORDING.md now
defines a minimal source-local forwarder, separate Pi raw storage, asynchronous
Pi/PC decoding and a downstream panel. This is a design, not a deployed new
collector. Next: ordinary ADD/Managed-mode contract and offline raw-pipeline
validation. No repeater record, location estimate, live safety result or
operational incident resolution is claimed. All device capture blocks and
deployment state are unchanged; no device connection or commit occurred.

The user requested complete documentation reading after an incomplete initial
overview. The documentation, including the full decoder report and OpenAPI
contract, was read in full; AGENTS.md already requires the initial review, so
no duplicate rule was added. Optional PC-only analysis dependencies are in
requirements-research.txt. Existing untracked SSH-diagnostic files were preserved.

## User watchdog report documented; stage 2 is next — October 13, 2026

The user supplied `dhd_watchdog_dos.zip` as their incident analysis and asked to
document it and move the roadmap forward. The archive contains one static
GT-AX11000/DHD report, with no hardware reproduction or supporting binary.
The user subsequently confirmed the cause using their own objdump and additional
analysis. Record the CSI/DHD watchdog failure as a user-confirmed causal finding;
the assistant has not inspected that full evidence. The report, hashes and the
earlier limited excerpt/source checks remain in `REPEATER-CSI-RESEARCH.md` with
clear chronology and attribution, not as a rejection of the user's analysis.

The documentary review milestone is complete. Stage 2,
per-repeater support classification and alternatives, is now next in
`NEXT-STEPS.md`; it was not started by this documentation task. Capture safeguards
and `incident.resolved: false` are unchanged. No device connection, overload,
driver patch, firmware change, history deletion or commit occurred. The original
user ZIP is preserved locally and ignored by Git. See `EXPERIMENTS.md` for the
local review checks. This update supersedes the earlier recommendation to keep
the missing NIC implementation as the sole next roadmap task; that gap remains
relevant to assessing blocked acquisition methods in stage 2.
The user prefers separate data acquisition as a mitigation and to improve
localization. The candidate design in `RECORDING.md` separates source streams,
raw storage and processing; initial link assessments are sequential, whereas
later combined estimates require measured alignment. Safety and accuracy are
acceptance criteria still to test, not proven effects of this architecture.

## RP-AX58 offline review checkpoint — October 13, 2026

The user selected milestone 1 (AX58 incident review), not the panel repair.
PC-only work found the exact ASUS GPL build, narrowed the missing NIC-driver
source/ABI evidence and repaired incremental SSH diagnostics, including bounded
exec acknowledgement. Eighteen diagnostic tests and the full 65-test Python
suite passed; a separate reviewer approved the code and A/B/C plan after fixes.
No device connections, changes, captures, commit or push occurred;
the deployment manifest is unchanged. See `EXPERIMENTS.md` for validation and
`REPEATER-CSI-RESEARCH.md` for source hashes, hypotheses and the A/B/C plan.

The reboot cause remains unknown. `incident.resolved` is still false and both
repeater capture paths remain disabled. Next work is the exact-build NIC
implementation/build-selection gap, with optional narrowly scoped read-only
library identification only if needed; do not repeat the failed probe. Source
constants and a local diagnostic fix do not close the operational safety gate.

## User research integrated: repeater CSI and Pi architecture — October 5, 2026

The user supplied a research draft named `deep-research-report.md`. Its claims
were reviewed and rewritten as `docs/REPEATER-CSI-RESEARCH.md`; this is a
reviewed synthesis, not a verbatim move. The root file is no longer present in
the working tree. The review narrows claims about Netlink 23 and main-router capture of backhaul frames,
records the Pi as proposed collector/processor pending proof of an export path,
and documents the AX58 reboot as causal uncertainty. README now links both the
readable API reference and this research report. The authorized test/device
boundaries requested by the user are in `AGENTS.md`. No new device capture or
commit/push was performed for the API presentation work below.

## Embedded API documentation deployed to Pi — October 5, 2026

The reference is integrated into the workspace at
`http://192.168.50.100/#api-docs`, under the `02: API` sidebar section. It serves
locally bundled Swagger UI 5.33.1 against the tagged OpenAPI contract. “Try it
out” is enabled and sends actual requests; no request was executed during
verification. The old `/api/docs` URL redirects into the workspace. Final Pi
operation `20261005T183337Z-e75028` passed deployment verification and rollback
inspection: API v2 active, seven sessions and 1,881 records unchanged, SQLite
integrity `ok`, and the raw-history digest unchanged. Browser verification found
all 16 operations in four groups and confirmed light/dark-aware styling. OpenAPI
responses were corrected against the handler implementation, and direct
operation links remain in the API workspace route. API and rollback details are
in `PANEL.md` and `ROLLBACK.md`. No capture or
router/repeater change was made; no commit or push was created.

## Latest follow-up: AX56 inspected without capture — October 5, 2026

The user postponed committing and requested separate AX56 research. Read-only
inspection confirmed its distinct chip/driver, client-mode upstream links and
registered CSI subsystem; uptime increased and monitor state stayed disabled.
No acquisition utility or supported export contract was found in the checked
device paths and ASUS support material. See `HARDWARE.md` for technical inventory
and `EXPERIMENTS.md` for evidence, external sources and limits. No uploads,
monitor changes, captures, commit or push occurred. Capture remains blocked.
The next research options are exact-platform acquisition documentation/source
and a separately planned extra peer link on the validated main-router receiver.

## Active checkpoint: RP-AX58 reboot incident — October 5, 2026

Password access to both ASUS repeaters is verified. One attempted AX58 CSI probe
coincided with a confirmed reboot and the user's streaming interruption. No CSI
was saved; no AX56 capture was attempted. The exact failure stage/cause is unknown.
`EXPERIMENTS.md` records the timing, independent main-router observations, reader
buffering limitation and evidence locations. Both repeater capture paths are now
disabled in `scripts/repeater_probe.py`; retain read-only inspection and narrow
`rollback.py --repeater-only` support. Configuration restoration was verified
after reboot, not through confirmed trap completion. Do not repeat the live probe.
At the time this checkpoint was written, next work was offline incident/compatibility
analysis. The subsequent research review is summarized above and documented in
`REPEATER-CSI-RESEARCH.md`.
Earlier access-blocker entries below are historical and superseded by this check.

Offline follow-up completed: the saved AX58 log has a gap from 19:07:27 to reboot;
main-router events place the first recorded disconnect at 19:10:51. ELF metadata
matches ARM32 but cannot prove firmware compatibility. A synthetic local Paramiko
test confirmed that partial diagnostics can remain unwritten on timeout. Exact
cause remains unresolved; see the expanded `EXPERIMENTS.md` assessment. New plan
preparation is blocked while the incident is unresolved, and restored operations
cannot disable a subsequently enabled monitor. No remote connections were made
during this follow-up.

## Planning and repeater access: October 5, 2026

The user authorized trying repeater CSI acquisition and prioritized short
feasibility probes before long collector runs. `NEXT-STEPS.md` now describes
per-device evidence, bounded captures and rollback gates. `AGENTS.md` records
the preferred answer length, with flexible paragraph/list structure.

Pi access was confirmed by the user and verified with the existing pinned key.
Both repeater addresses answered unauthenticated SSH handshakes. Trusted host
entries were not found in the checked local/Pi files; the existing repeater login
method is unresolved. Observed, unverified fingerprints are in `HARDWARE.md`.
The user subsequently clarified that they only used the main router's AiMesh UI.
Existing lab RSA-key authentication as `admin` was rejected by both nodes;
the main-router password hypothesis remains untested. See the follow-up in
`HARDWARE.md`. A local interactive password login is the next access step. No remote
configuration/files were changed, no CSI captured and no rollback applied;
`deployment.json` and `scripts/rollback.py` remain unchanged until a concrete
remote change can be planned from verified initial state. Local documentation
validation: `git diff --check` passed; no code tests were needed or run.

## Current checkpoint: October 5, 2026 — user accepted live refresh

The user accepted the live graph and separate current/library deletion controls.
The deployed version is operation `20261005T104835Z-2915cd`. It uses a 600-point
live cache and cursor-based updates with a target 100 ms client interval, instead
of repeatedly decoding the entire history. The measured browser median update
interval was 0.115 s; the first line appeared after 1.538 s. These short-run
observations are not an end-to-end latency or endurance guarantee.

27 Python and 6 JavaScript tests passed in the implementation turn. Deployment
hashes, preserved history and before/after rollback inspections passed. Ten Pi
sessions remained after verification, including the three retained test captures
from this chat. This is the last verified count, not a live inventory.

Current operation, evidence and limitations: [PANEL.md](PANEL.md). Next work:
[NEXT-STEPS.md](NEXT-STEPS.md). Exact local backups and restore scope:
[ROLLBACK.md](ROLLBACK.md). No new sensing capability or location estimate is claimed.

The dated entries below describe earlier checkpoints and their counts.

## Update: October 5, 2026 — capture polling and deletion

Fixed capture identity loss after the first poll, restored live polling after page
reload, and separated current-capture deletion from library-selection deletion.
Paused deletion stops and joins the worker first; failed joins retain history.
Deployed operation `20261005T102745Z-8897cc` with exact backups and successful
rollback checks. A real 30-second capture produced 299 valid CSI prefixes and a
growing browser graph; its raw data remain as the eighth Pi session. Original
history is retained. Tests, evidence and remaining collector limitations are in
[PANEL.md](PANEL.md#capture-controls-fix-2026-10-05). No new sensing claim is made.

## Update: October 4, 2026 — panel iteration

Read-only Pi inspection found an existing bootstrap panel on port 80, served by
the enabled `ruview-lab-panel.service`, which had not been synchronized to this
checkout or its documentation. There were seven sessions, 1,881 raw records,
and no saved points/routes/activity labels. Sources were recovered into ignored
local backups before work. Existing user edits in this checkout were preserved.

The new local panel implementation is documented in [PANEL.md](PANEL.md):
reference map/points/routes, device inventory, session filtering, causal signal
replay, timed reference labels and raw export. No new sensing capability is
claimed; later October 4 updates enabled manual bounded capture. Database layouts and raw records are
preserved. Original capture map layouts are unknown. Deployment and rollback
use the existing service with the exact scope in [ROLLBACK.md](ROLLBACK.md).

Pi access is available on user request; see AGENTS.md. Use the existing SSH key
and pinned host key. No password was added to the repository.

Deployed and verified on the Pi on 2026-10-04 (operation
`20261004T201213Z-29ab70`). All seven target hashes, service state, database
counts/integrity and raw-record digest passed verification. Twenty local tests
passed; desktop/mobile UI workflows passed on a separate history copy, and
read-only replay of every Pi session passed. No test labels were added to the
Pi. Exact checks and remaining limitations are in [PANEL.md](PANEL.md).

## Update: September 30, 2026

The user supplied a Polycam apartment scan and marked the main router and three
repeaters. Plans, approximate coordinates, model assignments, and reported heights
are saved under `maps/home/`. See [HOME-MAP.md](HOME-MAP.md) for confirmed facts
and [NEXT-STEPS.md](NEXT-STEPS.md) for the proposed continuation.

The first usable sensing version should estimate the position of a moving object;
the ultimate capability priority is a three-dimensional human skeleton. The map,
timed movement annotation, and aligned capture/replay are development steps toward
those capabilities. Triangulation has been set aside. Position estimates must be
compared against separate reference labels. The panel/API and location model are not
implemented. No new remote changes or captures were made in the map work.
Repository documentation and code comments are maintained in English.

## Existing sensing baseline

The project's end goal is to replace a conventional surveillance system with one
that observes the environment through Wi-Fi radio signals, using ASUS routers and
repeaters. The current phase tests whether the built-in CSI Monitor on an ASUS
GT-AX11000 can serve as a sensing source, with a Raspberry Pi Zero 2 W as a local
collector and history server. A human skeleton and RuView features with minimal power
consumption are desired capabilities, not yet validated results.

As of September 29, 2026, the following facts have been confirmed:

1. The GT-AX11000 running 3.0.0.4.388_24548 reports Broadcom chipnum 0xaaa4 and provides
   `wl csimon`; the stock `/usr/sbin/csimond` receives data from Netlink subsystem 23.
2. The Pi Zero 2 W running Debian 13 ARM64 is accessible over SSH and can record the router's
   raw output. The Pi's built-in Wi-Fi is not used as a CSI source.
3. The useful dynamic region in the captures follows a 96-byte header and contains 224 bytes
   of CSI. It is decoded as 56 complex values, each consisting of `int16 I + int16 Q`.
4. The large tail extending to 2048 bytes alternates between two old samples and is not
   treated as fresh CSI.
5. When one person waved their arms, the normalized amplitude change metric rose
   from approximately 0.019 to 0.132. This is an indicator of motion across the entire scene.
6. Mean CSI profiles differed when standing in three areas of the room, but
   the boundaries were annotated manually and included transitions between positions.
7. Read-only diagnostics on the RP-AX58 (`192.168.50.136`) and RP-AX56 (`192.168.50.156`)
   advertise `csimon`, but no standalone `csimond` was found on either device.
   Working userspace capture from the repeaters has not yet been demonstrated; see
   [HARDWARE.md](HARDWARE.md) for details.

Do not claim skeleton reconstruction, joint recognition, medical measurements,
or established compatibility with RuView's pose pipeline based on this report.
These require synchronized CSI and video labels, repeated captures, loss measurements,
and evaluation on a held-out test. A camera is allowed only as a calibration tool;
the final system must operate without one.

The full technical report is in [RESEARCH.md](RESEARCH.md), the original
requirements in [REQUIREMENTS.md](REQUIREMENTS.md), operating instructions in
[RECORDING.md](RECORDING.md), hardware details in [HARDWARE.md](HARDWARE.md),
and rollback instructions in [ROLLBACK.md](ROLLBACK.md). Upstream RuView: [github.com/ruvnet/RuView](https://github.com/ruvnet/RuView).
