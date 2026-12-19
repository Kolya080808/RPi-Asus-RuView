# Experiments

## Single-frame loss replay — December 19, 2026

Run from the repository root in PowerShell. Use the first walk for
calibration throughout. The command reads local exports only.

```powershell
$dir = 'recordings/walk-954f7428'
$p = foreach ($id in '954f7428','2dc3174c','c18dc0f0','8ff519d3','d49f613a','1a9a6b49','c07eb779') {
    (Get-Item "$dir/$id*.json").FullName
}
.venv/Scripts/python.exe scripts/check_gt_losses.py $p[0] $p[1] $p[2] $p[3] --arms $p[4] --arms $p[5] --ordinary $p[6]
```

The JSON output is saved locally as loss-study.json. Each trial omits
one observed frame from one link, keeping the original shared grid,
other link, existing gaps, first-walk threshold .04361905 and direction
reference fixed. Restore that frame before dropping the next one. No
time rebasing or interpolation. Walks use [0,72) s, arm controls [7,67)
and the ordinary minute starts at 6.269469575 s. The active interval
is [35,45) for walks and [30,40) for arms on the original record clock.

The strict policy drops a window with an internal interval over 360 ms.
The intact-pair policy additionally allows one such gap up to 450 ms
per affected link, with at least 14 records and 12 valid differences.
Both keep the 360 ms edge limit and use only within-window differences.
A detection needs two adjacent joint windows above threshold. The
script checks each unchanged strict result against analyze_gt_walks.py.
A separate NumPy implementation using the raw timer and I/Q prefix
reproduced the event totals for both policies in all seven sessions.

| Trial | All omissions | Strict events | Intact events | Strict hits during walk | Intact hits during walk |
|---|---:|---:|---:|---:|---:|
| 954f7428 calibration | 715 | 687 | 713 | 72/100 | 98/100 |
| 2dc3174c reverse | 715 | 687 | 713 | 72/100 | 98/100 |
| c18dc0f0 repeat | 717 | 661 | 713 | 44/100 | 96/100 |
| 8ff519d3 reverse | 719 | 0 | 704 | 0/99 | 84/99 |
| d49f613a arms | 600 | 0 | 0 | — | — |
| 1a9a6b49 arms | 598 | 0 | 0 | — | — |
| c07eb779 ordinary | 591 | 0 | 0 | — | — |

The last two columns restrict omissions to the scheduled crossing and
count events overlapping it. Excluding calibration, hits rose from
116/299 to 278/299. On the two earlier comparison walks alone the
change was 116/200 to 194/200. The fourth walk already had a real gap
during crossing and motivated the rule, so its gain includes recovering
the original miss. With intact pairs, only 2dc3174c had direction
consensus among the three comparison walks (98 of its 100 crossing
omissions). No sustained event occurred in the 1,789 control variants.

These 4,655 scenarios reuse seven recordings. They do not measure
accuracy on new walks or resistance to burst loss. The candidate rule
remains offline. The panel and original evaluator have not changed.

## Independent B to A validation — December 19, 2026

Pi session 8ff519d3 at 19:29 UTC used the reversed points, both GT links,
75 s and 200 ms. The operator reported B to A. Timing follows the
schedule. All 747 stored 320-byte prefixes decoded with Pi read times
over 74.617 s. AX56 had 373 records and one cadence gap, AX58 had 374
and none. Panel and PC matched links, times and steps within 1e-14.
Replay analyze_gt_walks.py with 954f7428 first and 8ff519d3 second.
The export and validation-8ff519d3.json are in recordings/walk-954f7428/.

**Frozen result: missed crossing.** At cutoff .04361905 the joint scores
were .04625 at [36,39) and .05521 at [42,45). The AX56 interval from
40.002500 to 40.402544 s excluded [39,42), breaking adjacency. No event
or direction on any grid phase. None of 13 usable joint stop windows
exceeded threshold. All 26 per-link stop windows failed the location
radius check.

Post-hoc local check_single_gap.py in the export directory retained a
window with at least 14 frames per link, edge distances at most .36 s,
one internal gap over .36 s up to .45 s on an affected link and at least
12 intact differences. It omitted the difference across the gap without
interpolation. Direct NumPy replay from bytes [96,320) confirmed medians
.05344 (12 steps) and .09443 (14), joint .07393. This gave [36,45)
with the original cutoff and direction reference. AX56 voted reverse
(−.157), AX58 same (+.527), so direction remained unknown. Prior event
intervals on the other three walks and zero events on both arm controls
and ordinary background were unchanged. This rule was devised after
seeing the miss and is not part of the fixed detector.

## Repeat arm control at B — December 19, 2026

Session 1a9a6b49 at 19:16 UTC repeated the B protocol below. The operator
reported completion without exceptions. Timing uses the schedule, with no
independent action timestamps. Both GT links at 200 ms yielded 374 valid
320-byte prefixes each over 74.607 s, no cadence gaps, all Pi read stamps
present. Panel replay matched link, time and step (within 1e-14).
Use the same CLI with 1a9a6b49 as background and start 7. Local outputs
in recordings/walk-954f7428/ include arms-repeat-0.json (first calibration),
arms-repeat-2.json (third calibration) and arms-B-both.png.

All 20 joint windows passed. Direct NumPy replay agreed within 2e-17.
The same six before, three arm and nine after windows as below gave
median scores .01857, .04510 and .02485. The three full arm windows
starting at 31, 34 and 37 s scored .04510, .03650 and
.04814. Two exceeded .04362 but were nonadjacent. No sustained event
on any grid phase. With the third walk calibration (.03480), [31,40)
was a false travel event. AX56 voted same (+.196) and AX58 reverse
(−.243), so direction abstained. Both shifted grids also detected one
event without direction consensus.

Exploratory comparison across the three walks followed by both controls:
use stride 4 on the original record clock, average profiles over joint
three-second windows in [12,24) and [48,60), then compute RMS distance
between those two means per link. Window counts before/after were 2/4,
3/3, 3/4, 4/4 and 4/4. AX58 distances were .0682, .0472, .1061, .0218,
.0283. AX56 distances were .0976, .0871, .0724, .1800, .1180. These
intervals were selected after inspection. Both controls were at B.
Shifting each 12 s interval independently by −3, 0 or +3 s and requiring
two joint windows on each side gave AX58 ranges .0586–.0741, .0457–.0491,
.0991–.1105, .0186–.0274 and .0274–.0294 across nine combinations each.
For c07eb779 use the ordinary minute's own grid and omit combinations
ending beyond 60 s. All six comparisons were .0809–.0850, within the
overall walk range despite no sustained detection. Background activity
was uncontrolled. Do not use this distance alone to declare travel.

## Fixed-point arm control at B — December 19, 2026

The operator selected B because A was close to the router and reported
completion without exceptions. Scheduled arm movement was [30,40) s
without steps. Timing is relative to first GT record, with no independent
timestamps for the actions. Pi session d49f613a at 19:10 UTC was an
unguided 75 s dual GT capture at 200 ms. All 748 saved 320-byte prefixes
decoded with Pi read timestamps, 374 per link over 74.609 s, no cadence
gaps. Panel and PC matched on link and time throughout. One step differed
by less than 1e-17. The local export, arms-report.json and arms-B.png are
in recordings/walk-954f7428/.

Repeat the CLI below with d49f613a replacing c07eb779 and background
start 7. Add 7 s to reported window and event times. All 20 joint windows
were usable. Median scores for windows fully inside [10,30), [30,40)
and [40,67) were .01644 (6), .03712 (3) and .02076 (9). The remaining
two windows covered preparation or a boundary. Earlier B stop medians
were .01773, .01535 and .01866. Direct NumPy replay from bytes [96,320)
matched all 20 scores within 1e-17.

Peak .04195 at [34,37) stayed below the original .04362 cutoff. No
event or direction on any of the three grid phases. Repeating with
c18dc0f0 as calibration gave cutoff .03480 and a **false A to B**
at [31,37) with both links agreeing (cosines +.205 and +.054).
The false consensus persisted on both shifted grids. Keep the original
calibration fixed. One successful trial does not establish specificity.

## Four interleaved GT amplitude groups — December 19, 2026

The operator confirmed the timing and no noticeable scene change in the
third walk. For these trials, the operator reports following the cues
unless an exception is reported. The intervals below are still schedule
estimates relative to the first GT record. No synchronized external clock
or observed annotations were added.

### Reproduction on the PC

Run from the repository root in PowerShell with the retained panel v2 exports.
The input order sets calibration, reverse, repeat and ordinary background.

```powershell
$folder = 'recordings/walk-954f7428'
$paths = foreach ($prefix in '954f7428','2dc3174c','c18dc0f0','c07eb779') {
    (Get-Item "$folder/$prefix*.json").FullName
}
.venv/Scripts/python.exe scripts/analyze_gt_walks.py $paths[0] $paths[1] $paths[2] --background $paths[3] --background-start 6.269469575
```

The CLI reads completed 200 ms dual GT eth6 exports with 320-byte prefixes
or 2,048-byte records. It rejects changed points or GT identity, overlapping
prefixes, unsupported profiles and unresolved clocks. The JSON report uses
point indices in calibration order. A null cutoff indicates overlapping
calibration ranges. Missing windows are excluded, never scored as stillness.
The source exports, report.json and walk-comparison.png remain local.
The live panel and decoder are unchanged.

### Why four groups

Large differences in adjacent normalized amplitudes often repeated every
four indices. For each record, divide amplitudes at indices j, j+4, …,
j+52 by their own RMS for j = 0…3. Then take the RMS difference of
successive 56-value profiles per link. This removes a separate scale
factor from each group. Physical antenna, stream and tone assignments
are unknown. Real changes in relative group power can also be removed.

A separate check fits multiplicative gains from the ratio of consecutive
group norms on indices 0–27 only and predicts the next amplitudes on
indices 28–55 from the previous record. For each pair, divide the squared
prediction error by the target half's energy. Report the square root of
the mean across gap-free pairs wholly inside the stops or background.
The four-block control uses four contiguous groups of seven in each half.

| Session | Link | Pairs | Global | Stride 2 | Stride 4 | Stride 7 | Four blocks |
|---|---|---:|---:|---:|---:|---:|---:|
| First | AX56 | 202 | .1247 | .1091 | .0296 | .1277 | .1221 |
| First | AX58 | 206 | .1223 | .1135 | .0214 | .1279 | .1229 |
| Reverse | AX56 | 204 | .1074 | .0796 | .0261 | .1100 | .1058 |
| Reverse | AX58 | 206 | .1002 | .0751 | .0241 | .1039 | .1057 |
| Repeat | AX56 | 204 | .1239 | .1138 | .0317 | .1236 | .1181 |
| Repeat | AX58 | 208 | .1255 | .1082 | .0321 | .1315 | .1280 |
| Ordinary | AX56 | 285 | .1237 | .1033 | .0464 | .1230 | .1244 |
| Ordinary | AX58 | 295 | .1331 | .1007 | .0409 | .1352 | .1291 |

Across 1,230 within-stop pairs, the original step exceeded 0.12 in 313/552
pairs with byte 68 changed and 322/678 with it unchanged. For byte 69 the
counts were 430/672 and 205/558. Neither change is necessary or sufficient.
These are zero-based offsets. Pair counts here exclude the incoming step
from outside each interval, unlike the earlier descriptive medians.

### Movement and direction

Use the shared three-second grid with the existing coverage and gap checks.
Average the two link medians only when both windows are available. Use
[12,33) and [47,68) for stops and [35,45) for the crossing. On the first
walk only, take the midpoint between the maximum stop score and minimum
crossing score. Only stride 4 separated those calibration ranges, giving
0.04361905. No further tuning of the cutoff on the other walks.

| Session | Above cutoff during stops | Above during crossing | Detected interval (s) |
|---|---:|---:|---|
| First A to B, calibration | 0/9 | 3/3 | [36,45) |
| Reverse B to A | 0/10 | 3/3 | [36,45) |
| Repeat A to B | 0/11 | 2/3 | [36,42) |

Scan all available windows through 72 s, independent of cue labels.
Require two or more consecutive windows above threshold. The isolated
reverse score at 9–12 s did not qualify. The ordinary minute had 0/13
above threshold out of 20 possible windows. Seven lacked joint coverage.
This is uncontrolled occupancy, not an empty-apartment baseline.

With exactly one event, compare the mean profiles over 15 s before and
after it, leaving a 6 s guard on each side and requiring at least two
joint windows per side. Compare the after-minus-before vector with the
first walk's vector by cosine. Positive means the same direction and
negative means reversed. The joint vector concatenates both links before
unit normalization. Require both individual signs to agree for consensus.

| Walk | AX56 | AX58 | Joint | Consensus |
|---|---:|---:|---:|---|
| Reverse | −.278 | −.284 | −.274 | Reverse |
| Repeat | +.389 | −.106 | +.113 | Undetermined |

Shifting the grid by one and two seconds with fixed calibration preserved
the event counts and signs. These are sensitivity checks on the same data.
Rotating the first three CLI arguments to calibrate on the reverse or
repeat gave cutoffs .045442 and .034801. Both produced one sustained
event in each walk and none in the ordinary minute. The lower cutoff
also flagged one isolated background window at 3–6 s. The two A to B
walks still lacked consensus when compared in the opposite order.

The stride-4 nearest-profile radius test rejected all 47 usable individual
link windows at the stops of the two later walks. No absolute position
claim follows from the direction comparison.

An independent activity check used the September arm trial a184adec from
the local November 1 read-only backup. Applying the same stride-4 transform
at its original 100 ms cadence, the median of valid steps ending in
[1,8), [16,30), [43,54) was .01914, .07675, .01777. Arm movement at one
position also changes this score. For the December 12 empty AX56 recording,
the 95th percentile fell from .15802 to .07974, while the median was
.03065 after normalization. These single-link controls do not validate
the dual-link cutoff.

All three walks were explored during method development. Two comparisons
cannot estimate deployment accuracy. The fixed-point control above
subsequently tested the dual protocol.

## Repeat A to B — December 19, 2026

Pi session c18dc0f0 at 18:43 UTC used the original A and B definitions
and both GT links at 200 ms. All 747 stored 320-byte prefixes decoded
with Pi read timestamps over 74.808 s. AX56 had 372 records and three
cadence gaps, AX58 375 and none. Local replay matched every panel link,
time and step. Export and three.png are in recordings/walk-954f7428/.
No observed annotations were present. The operator later confirmed the schedule.

For [12,33), [35,45), [47,68) median steps were 0.0441/0.1520/0.1494
on AX56 and 0.1395/0.1506/0.1473 on AX58. AX56 reversed the earlier
ordering, including by mean (A 0.0872, B 0.1082). With the same windows
and methods as below, training on 954f7428 gave 2/11 and 2/13 step
matches on AX56 and AX58. Training on 2dc3174c gave 3/11 and 3/13.
Neither training run accepted any of the 24 windows by profile radius.

Exploratory bins below 0.08, inclusive 0.08–0.12 and above 0.12 show
why the median can jump. Across all six stop intervals the counts were
297/1/318 on AX56 and 296/5/325 on AX58. Ordinary background c07eb779
also had both bands (109/17/160 and 117/2/177). In the third AX56 run
57/103 steps at A and 41/103 at B fell below 0.08. The bands are not
validated movement labels. The interleaved-group analysis above follows
up on these within-stop profile changes and packet metadata.

For gap-free triples within stops with both steps above 0.12, the RMS
distance between first and last normalized profiles was below 0.08 in
100/194 AX56 and 121/191 AX58 triples. It exceeded 0.12 in 94 and 69
respectively. Simple alternation between two fixed profiles cannot
explain all large changes under these thresholds.

## Reverse guided walk — December 19, 2026

Pi session 2dc3174c (18:39 UTC) used the same point definitions in reverse
order, B to A, at 200 ms on both GT links. All 743 saved 320-byte prefixes
decoded and had Pi read timestamps over 74.607 s. AX56 had 370 records
and three cadence gaps, AX58 373 and one. PC replay matched the panel API
on link, seconds and step for every record. The export and both.png are
in recordings/walk-954f7428/. No observed labels were present.

Median normalized steps for planned B [12,33), crossing [35,45) and A
[47,68) were 0.0202/0.1439/0.1490 on AX56 and 0.0206/0.1459/0.0377
on AX58. Lower AX56 variability at B recurred with order reversed.
AX58 changed substantially between runs. The operator later confirmed
timer adherence and indicated his brother remained at the computer.
Other movement cannot be ruled out.

Exploratory replay used evaluate_gt_points.windows and prototypes on
each link separately, with three-second windows fully inside [12,33)
and [47,68). Training on 954f7428 and testing 2dc3174c, nearest mean
step matched the plan in 9/11 AX56 and 9/12 AX58 windows. Nearest mean
profile matched 9/11 and 6/12 respectively. All 23 fell outside the
nearest training profile's leave-one-out radius. Swapping runs yielded
5/10 and 11/12 nearest-profile matches, again none within radius.
Adjacent windows share one visit. These counts cannot establish location
accuracy. The subsequent repeat is documented above.

## First guided A to B recording — December 19, 2026

Pi session 954f7428 at 18:34 UTC, both GT links at 200 ms, 74.809 s of
provisional time. All 745 saved 320-byte prefixes decoded and had Pi read
timestamps. Local export replay matched the panel API for link, time and
step. AX56 had 371 records and four gaps, AX58 374 and one. Local exports
of the walk and background c07eb779 are in recordings/walk-954f7428/.

The export had no observed annotations. The operator later confirmed
following the timer with a 10 s crossing. His brother appeared seated
at a computer, but movement could not be excluded. Timing relative to
the first sample was not independently measured. Using the cues relative
to first record, median normalized steps for ordinary background, A
[12,33), transition [35,45) and B [47,68) were 0.1298/0.1522/0.1501/0.0341
on AX56 and 0.1477/0.1478/0.1514/0.1454 on AX58. Background includes
the step ending at the first in-minute sample. AX56 rose again in the
57–60 s window. On the three-second grid, [12,33) and [48,66) retained
five windows each on AX56 and six each on AX58. Both links were usable
in four windows at A and five at B. The reverse trial above checked order.

## Pi panel dual-link trial — December 19, 2026

After verifying the original Pi collector identity and restoring its public
line on GT, a pinned SSH query from the Pi returned GT-AX11000 and idle
eth6. Session `d7337db7-5b8c-45b1-b581-47d920e4a7fd` used POST /api/captures
with both links, 200 ms, 20 s and RSSI enabled. The live sequence, link
labels and change values matched replay for all 195 saved 320-byte
prefixes. AX56 produced 96 frames with four gaps. AX58 produced 99 with
one gap. RSSI was available for 193 frames. Elapsed GT time was 19.802 s.
Transfers increased from 3,378 to 3,573, ACK failures from 17 to 22 and
overflows stayed at zero. The panel returned to idle. The GT monitor was
disabled with no configured peers or collector and both stations associated.
This was an unlabelled API test before the three guided walks.

## Ordinary dual-link background — December 19, 2026

The planned minute was 16:24–16:25 Moscow with ordinary PC use at C.
Occupancy and activity were uncontrolled. No walk was requested during
this capture. The 76 s GT eth6 dual trial at 200 ms retained 367 AX56
and 376 AX58 records in `recordings/gt-pair-20261219T132352Z-03362515/`.
All 743 prefixes matched incremental parsing and DDR rose from 2,635 to
3,378. ACK failures rose by 15, with zero overflows. Idle state verified.

Minimum PC receipt minus shared GT elapsed time places origin 6.269 s
before the minute. Residual spread was 0.383 s, fixed delay unknown.
AX56 had 293 frames, seven cadence gaps and median normalized step 0.12969.
AX58 had 298 frames, two gaps and median 0.14718. The 60 eth8 RSSI polls
per peer ranged from −63 to −61 and −54 to −53 dBm respectively.
On the shared three-second grid 14 and 18 windows passed coverage,
13 simultaneously. Five joint windows fit [1,24) and four fit [36,59)
when rehearsing the planned stops. This is coverage only. Compare the
future walk at the same cadence and retain observed timings separately.

## Dual GT capture with 5 GHz RSSI — December 19, 2026

At 13:21 UTC the PC ran `scripts/gt_pair.py --capture --interface-index 13 --rssi`.
The 20 s GT eth6 trial used the same two repeaters at 200 ms. The shell
disabled monitoring before allowing one more second for collector output.
The transfer counter rose from 2,435 to 2,635 with no additional ACK
failures or overflows. All 200 complete records matched the independent
incremental parser's prefixes after merging by stream index. Each peer
yielded 100 valid records spanning 19.802 s without cadence gaps. A fresh
SSH connection verified idle state and both associations. This single
matched run leaves the earlier two-transfer discrepancy unexplained.

The GT eth8 associated-station RSSI queries produced 21 samples per peer,
AX56 −63 to −61 dBm and AX58 −57 to −55 dBm. Polls use PC elapsed time
and may return cached values. Occupancy was uncontrolled. Data and derived
plots are under `recordings/gt-pair-20261219T132105Z-aeefdd7d/`.

Both repeater upstream radios pointed to GT on both bands. Read-only
checks of the existing scan caches yielded no usable cross-repeater
observations. The exact firmware command handlers reject ADD_AP (see
REPEATER-CSI-RESEARCH.md). The measured 5 GHz links have the same endpoints
as the 2.4 GHz links. Direct AX56–AX58 CSI remains unverified.

## Concurrent GT measurements of AX56 and AX58 — December 19, 2026

At 12:43 UTC, guests present, no timed reference. Both repeaters were
associated to GT eth6 on channel 4 and GT eth8 on 100/80. Both reported
GT upstream BSSIDs. Neither exposed the other as an associated station
on the inspected physical or virtual radios. The GT DHCP lease and pinned
SSH identity verified AX56 at .155 instead of its historical .156 address.

One 20 s GT eth6 monitor, two peer additions at 200 ms, one csimond 23 64
and a PC SSH receiver. Evidence in `recordings/gt-pair-20261219T124315Z/`
includes operation.sh, capture.json, router-stream.txt and separate AX56
and AX58 JSONL files retaining the original stream index. Group by GT
record bytes [4,10) before replay. Both streams share the GT address at
[10,16). Each has 99 complete 2,048-byte GT records, 19.631 s span,
roughly 5 Hz, no internal cadence gaps or timer breaks. All 197 transitions
alternate peers. Under the provisional microsecond clock, 94 of 99 AX56
records have an AX58 neighbor within 1 ms (median 0.137 ms, max 60.118 ms).
Use time differences when pairing. Both parsers agreed on 198 prefixes and
merging the split files reproduced all records. DDR count rose by 200,
with zero additional ACK failures or overflows. Two transfers remain
unaccounted for in the text stream. Both peers stayed associated and
idle checks passed after cleanup. This trial establishes short concurrent
GT acquisition. Guest activity was unlabelled.

## Seated C repeat — December 19, 2026

The operator reported his brother seated and still before this repeat.
Both were asked to sit quietly from 14:41 to 14:42 Moscow. Afterwards the
operator reported only moving the mouse. He did not observe his brother
during the minute. Mouse timing is unknown. Use this as a seated activity
reference with possible movement by a second person. The same GT eth6 / AX56 link,
100 ms interval and PC receipt alignment as at 14:36 yielded 599 frames
and 597 usable steps in the estimated minute. One cadence gap occurred.
Median change was 0.07643 versus 0.04847 previously and 0.03069 on
December 12. Moving the window one second either way gave 0.07641 and
0.08127. The highest ten-second median was 0.14376 at 30–40 seconds.
The source of the variation is unresolved.

The padded stream in `recordings/occupied-C-20261219T114100Z/` contains
818 full frames over 81.839 s, all decoded with matching live prefixes
and no clock breaks. GT transfers rose from 1,417 to 2,235 with one
additional ACK failure and no overflows. Idle state verified before and
after. The original run is retained separately.

## Planned seated reference C — December 19, 2026

Direct GT eth6 / AX56 to PC, 100 ms. The instructed interval was
14:36:00–14:37:00 Moscow with the operator seated at C and the brother
at his PC. Actual timing, occupancy and movement await operator confirmation.
The padded 82 s capture in `recordings/occupied-C-20261219T113600Z/`
retained 819 full 2,048-byte records spanning 81.828 provisional seconds.
All decoded, with zero cadence gaps or clock breaks. All live prefixes
matched the text replay. GT transfers rose from 598 to 1,417, with zero
additional ACK failures or overflows. Both idle checks passed.

The minimum PC receipt time minus GT elapsed time places replay zero
10.219 s before the planned start. Residuals span 71 ms and fixed delay
is unknown. The estimated minute contains 600 frames. Across 599 steps
median normalized profile change was 0.04847 and p95 was 0.17059, compared
with 0.03069 and 0.15802 on December 12 on the same link. The largest
ten-second block median was 0.13456 at seconds 20–30. See local
`comparison.json`. These separate days and unconfirmed activities limit
attribution. Confirm the conditions before assigning observed labels.

## Empty apartment, direct GT to PC — December 12, 2026

The operator reported an empty apartment. At 11:55 UTC the PC collected a
bounded 60-second GT eth6 / AX56 capture at 100 ms. Evidence is under
`recordings/empty-gt-pc-20261212T115512Z/`. Replaying the original text
stream yielded 598 full 2,048-byte records. Every prefix matched the
independently parsed live JSONL. The GT transfer counter increased by 598,
with one ACK failure and zero overflows. All records decoded. Provisional
elapsed time was 59.815 s with two cadence gaps and zero clock breaks.
Across 595 consecutive usable pairs, normalized amplitude-profile change
had median 0.03069, inclusive 95th percentile 0.15802 and maximum 0.24057.
This short reference describes background variation on this link under
reported absence. Its percentiles are descriptive. A matched occupied
recording is still needed for a presence comparison.

Both inspections confirmed an idle monitor, no peers and no collector
before and after the operation. The PC verified the pinned host and used
the existing GT credentials after the local collection key failed.

## Pi history verification and GT replay — December 11, 2026

The running panel listed 13 sessions and zero annotations. Compared the Pi
history with the November 1 pre-deployment SQLite backup in read-only
transactions. All session IDs, record counts and per-session 96-bit SHA-256
prefixes matched. The hash input for each row in sequence order was its
eight-byte sequence, four-byte length (both big-endian), and raw bytes.
Ten sessions contained records and three were empty. PC replay decoded all
2,120 records: 1,881 full 2,048-byte records and 239 saved 320-byte prefixes.
Eight nonempty sessions had continuous provisional timelines. Across all
sessions the replay flagged 15 cadence gaps, distinct from two clock breaks.

Both clock breaks occurred between records 0 and 1. In session `92004432`
the provisional delta was 108.002981 s, followed by 118 records spanning
11.705 s. In `210ad70f` it was 1,186.090651 s, followed by 20 records spanning
7.665 s. None of the four adjacent record prefixes occurred in another
session in this database. The repeated startup pattern still lacks evidence
of its cause. The retained signals support timing and profile analysis.
Independent position accuracy still requires observed stops on the current
link. No new capture was started.

## GT middle-position control — December 11, 2026

Replayed the September position trial from the November 1 read-only history
backup. Using `POSITION_RANGES` and `windows` from the November 13 analysis,
train `prototypes` on all three near and seven far windows. Reserve both
middle windows for inspection. At 18 and 24 seconds the nearest center was
far. Distances divided by its training radius were 0.640 and 0.768,
respectively, so the guarded classifier accepted both as far. In contrast,
the separate fixed-position activity control fell outside both-point
classification support in the November 13 comparison.

To check dependence on the minimum calibration size, enumerate all unordered
pairs of near windows and all unordered pairs of far windows. Refit the
centers and radii on each of the 3 × 21 combinations. Both middle windows
still chose far in all 63 fits. The radius admitted the 18-second window in
24 fits and the 24-second window in 15. The fits reuse the same data and
cannot be counted as independent trials. These results concern coarse
position cues within one traversal. A successful two-point calibration does
not establish detection of an untrained location between the two points.

## AX58 candidate word alignment — November 16, 2026

Reran the local structural inspector on the original 19,538-byte stream
`ee8a83f9ee78` (SHA-256 `bed6904c71800308fd6066264e9afb7a25d8a2a3c8f21a4ba49fdc15c0294248`).
The union of changed offsets across seven two-apart comparisons matched
the November 13 result. The nine 112-byte slices at payload offsets [96,208) were distinct.
For each slice, unpack 56 signed little-endian halfwords and take the even
and odd word indices separately. Each group contains 252 values. The first
group spans −2,049 to 2,005 and contains 132 odd values. The second spans
−2,077 to 2,175 and contains 121 odd values. Every residue modulo 16 occurs
in each group. Direct byte slicing, taking the low nibble of payload bytes
at 96 and 98 with stride four up to 208, produced all 16 values even when
the two frame parities were counted separately. This rules out a common
zero-padded low bit in either group under that alignment. These counts are
properties of the saved bytes. They
do not establish converter resolution, phase convention or the PHY's ordering.

## GT calibration and Pi read-clock rehearsal — November 16, 2026

Read-only checks on the Pi at about 19:11 UTC found an active panel service,
healthy v2 API, 13 sessions, 2,120 records, 11,718,803,456 free bytes, no
active capture and zero saved reference points. A separate GET of the session
list accounted for all 2,120 records. It reported nine captured, two stopped,
one interrupted and one failed session, with zero annotations across all 13.
The history therefore has no observed stationary intervals for this scorer.
SQLite 3.46.1 passed the JSON validity check. File hashes matched the CRLF versions of
`web_panel.py` and the OpenAPI document at PC commit `77a642d`.
Installed `live_signal.py` and `web/app.js` matched historical file versions
from `97d8f90` and `bc2f482` respectively. No files were deployed.

On PC loopback, the same two synthetic 63-record GT sessions produced
identical evaluations from downloaded exports and local SQLite, including
the optional read-clock metrics. A fragmented pipe fixture checked that two
records completed in the same read shared its timestamp. A separate clock
fixture with a missing stamp and a repeated stamp gave 350 ms residual
range. A separate CLI check of an unannotated synthetic 121-record legacy
export returned exit 3, zero timestamped records and no scores. The
standalone calibration check uses the same reference coverage as the
two-session scorer. These checks establish software behaviour. The
operator could not occupy the points, so there is no new RF evidence or
measured localization accuracy from this session.

## GT panel export and dwell time rehearsal — November 13, 2026

Exercised the panel annotation and v2 export endpoints on PC loopback with a
disposable database. Each synthetic session had 63 GT-compatible 320-byte
records 500 ms apart, two 15-second stops and 0.5 s reference uncertainty.
The held-out order was reversed. The CLI produced identical JSON from the
two downloaded exports and from the SQLite snapshot. Six windows qualified
(three per point). Nearest profile scored 6/6 and calibration majority 3/6
on this constructed signal. These figures check the software path only.
Separately, two synthetic 10,000-record exports at 100 ms, the panel export
limit, produced 333 full held-out windows, 329 eligible, all 329 scored.

The evaluator now reports how many reference windows per point survive the
signal checks. A held-out stop [0.7,4.8) can contain zero complete three-second
grid windows even with perfect reception. In a separate fixture [0,6) contains
two complete windows, both rejected by internal gaps. Both cases produce
insufficient-reference status, with different counts and no accuracy. Running
against the actual November 1 backup of the two September sessions reports
insufficient calibration labels. A boundary regression also reproduced panel
duration 11.999999999999973 s after 120 increments of 0.1 s. Tick-based
comparison retains the last [9,12) window at zero uncertainty. The local
panel now sums integer deltas and returns exactly 12 s in this case.
Its annotation endpoint accepts 12.000 s and rejects 12.001 s. A separate
integer-timer reconstruction matched all returned sample times for synthetic
wraparound traces of 6,001, 3,001 and 1,201 samples at the three supported
cadences (about ten minutes each, with jitter). The form defaults stay inside
the last whole millisecond of a recording. Existing Pi deployment is unchanged.

**Future dwell duration.** Used only timestamps and gap locations from the
595-record position session and 592-record arm session identified below.
Place two hypothetical equal stops on each timeline with a five-second
transition. Slide the start in 100 ms increments from zero while both stops
fit. Use the evaluator's capture-anchored grid and signal coverage checks and
trim each stop by the indicated uncertainty at both ends. The table counts
placements with at least two usable windows at each stop (the calibration
minimum). These overlapping placements are a deterministic sensitivity check,
not independent trials or new position labels.

| Seconds per stop | Uncertainty per edge | Position trace | Arm trace |
|---:|---:|---:|---:|
| 15 | 1 s | 230 / 249 | 211 / 249 |
| 15 | 2 s | 192 / 249 | 153 / 249 |
| 18 | 1 s | 189 / 189 | 189 / 189 |
| 18 | 2 s | 180 / 189 | 171 / 189 |
| 20 | 1 s | 149 / 149 | 149 / 149 |
| 20 | 2 s | 149 / 149 | 149 / 149 |

With 20-second stops the minimum per point was three windows at 1 s uncertainty
and two at 2 s, in both traces. Direct modulo-32-bit timer slicing and NumPy
checks of sample-to-edge and within-window spacing reproduced the 15- and
20-second rows. This motivates a 20-second starting duration for the next
trial. Future acquisition, timing uncertainty and RF classification performance
require separate measurement.

Closeout validation on the PC:

- `.venv/Scripts/python.exe -m unittest discover -s tests -q`: 212 discovered,
  203 passed on Windows; nine Linux-only cases skipped there.
- `python3 -m unittest discover -s tests -p 'test_native*.py' -v`: all nine
  Linux-only cases passed separately in local Ubuntu WSL. Set
  `RUVIEW_READER_TEST_BINARY` to the retained x86 reader and
  `RUVIEW_SUPERVISOR_TEST_BINARY` to the x86 test supervisor from
  `recordings/ax58-active-build-20261101/`. The latter points to the local
  fake wl script. No device execution.
- `node --test tests/test_panel_ui.cjs`: ten passed. The new check covers
  the editable interval at a fractional-millisecond replay end.
- The calibration/held-out CLI returns code 3 and JSON with no scores for
  unusable references. A truncated v2 export returns 1 with no JSON on stdout.
  Fifty thousand deterministic comparisons against a separate decimal interval
  implementation agreed on reference eligibility, including overlaps.

## GT position and motion controls — November 13, 2026

Two retained GT eth6 sessions have matching recorded peer/AP fields, nominal
100 ms cadence and continuous provisional clocks. They include 595 records
from the near/middle/far traversal and 592 from the fixed-position arm
experiment. The operator gave rough activity cues for both. The exact position
in the arm experiment relative to the near/far markers is unknown.
The two sets of 320-byte measurement prefixes are disjoint (595/592 unique,
zero shared). Both use the legacy GT-to-AX58 peer, identified on October 6.
The repaired panel's GT-to-AX56 link is a different measurement geometry.

Reproduce locally (JSON on stdout, read-only database):

```powershell
.venv/Scripts/python.exe scripts/compare_gt_controls.py --history history-snapshot.sqlite3
```

Each packet contributes its 56 amplitudes divided by the packet RMS. Within
each documented interval, start three-second windows at its left edge and
drop the partial last window. Require samples near both window edges and
no internal step longer than 1.8 nominal intervals. The position intervals
are trimmed by three seconds at each end as in the previous entry. The control
uses the existing [1,8), [16,30), [43,54) intervals. This leaves 3 near, 2
middle, 7 far, 1 still-before, 2 arm-motion and 2 still-after windows. Two
position windows and four control windows were excluded by the gap/coverage
rule. Whole-session replay counted three and seven cadence gaps respectively.
These describe observed spacing; source-side loss is unknown.

| Comparison | Distance between mean 56-tone profiles | Projection along the near-to-far direction |
|---|---:|---:|
| Near to far | 0.775 | +0.775 |
| Still before to arm motion at the same spot | 0.817 | +0.046 |
| Still before to still after at the same spot | 0.633 | +0.088 |
| Arm motion to still after | 0.683 | +0.042 |

The size of a profile change can be as large for a change in activity as for
a change in position. The directions differ in these data. As a separate
check, pair the near and far windows with the most similar median step
between normalized observations, choosing the pair using only that scalar.
The selected windows start at 3 and 36 s, with steps 0.05892 and 0.05848.
Their profile distance remains 0.776. This single pair cannot isolate
position from elapsed time, facing direction or other changes.

On a forced nearest-center comparison, all five activity-control windows
choose near. Their distances to that center are 2.300–2.452. For comparison,
the largest leave-one-window-out calibration distances are 0.294 for near
and 0.531 for far. Requiring support inside the nearest point's training
radius abstains on all five. This illustrates why coverage must accompany
accuracy. The control has no independent near/far reference, so five
abstentions give no estimate of false positives or location accuracy.
The radius is an exploratory baseline chosen after inspecting these two
sessions. Reserve later whole sessions to test it without retuning.

Independent check: direct LE int16 extraction, modulo-32-bit integer timer
differences, NumPy hypot/normalization and explicit omission of each calibration
window reproduced the window counts, distances, projections and radii above.
The [16,19) control window has 29 records but ends 196.487 ms before the
boundary; the 180 ms edge tolerance excludes it even though its internal
steps pass. Moving the window origins within the cue intervals and varying
the width checked sensitivity to the grid. For widths 2/3/4 s, try all integer
offsets 0 through width minus one. Four of nine settings retain both controls:
near/far centroid distance 0.772–0.787, still/arms 0.817–0.842, projection
+0.046 to +0.048. Five settings lack a complete covered still-before window,
including every four-second setting. Both analyses use the same two sessions.
An independent RF repeat is pending.

There is a practical distinction between exploring the hand-cued controls
and scoring a future blind test. On a three-second grid fixed at capture
start, the original still-before interval [1,8) contains just one full slot,
[3,6). Its internal cadence gap excludes it. There are **zero** usable
still-before windows on that grid. The one retained exploratory window starts
at 1 s. Do not slide the grid after seeing held-out labels to recover a score.
Longer independently timed stationary stops give the next test more coverage.

Local validation: `.venv/Scripts/python.exe -m unittest discover -s tests -q`
ran 206 tests (197 passed, nine opt-in Linux tests skipped). The 13 new
evaluator tests cover reversed order, duplicate and partially overlapping
streams, conflicting annotations, uncertainty, gaps, all supported cadences,
abstention, label swapping, changed geometry and the read-only CLI.
`node --test tests/test_panel_ui.cjs` passed nine tests. The November 1 local
panel-history snapshot reproduced the historical control JSON exactly.
Running the held-out CLI against the actual September sessions in that
snapshot correctly refused scoring because observed point annotations are
absent. All checks in this entry ran on the PC.

## AX58 producer search and GT position baseline — November 13, 2026

**AX58.** Used the retained release 24694-g71d4ea1 wl.ko identified below.
Read its ARM code with Capstone and resolved the ELF relocations with
pyelftools. In wlc_vasip_init, 0x38f06c counts bits in a hardware mask.
For count 2 and D11 core revision 130, the minor revision at hardware context
+0x4af selects the descriptor: 0/1 selects vasip_11ax_2x2_fw, 2/3 selects
vasip_11ax_2x2_160_fw (0x38f188–0x38f1a8). The minor-revision reader stores
register bits 14–15 at +0x4af (0x28351c–0x283520). Other supported paths in
this selector use three or four mask bits. The plain 2x2 image has just one
program word and one map word. The 2x2_160 descriptor is the populated
two-chain candidate. The saved BCM6756 identity and two RSSI-like entries
support this choice indirectly. The retained AX58 evidence examined does
not report the wl0 D11 major/minor and mask used by the loader. Boot-log
revision 132 belongs to the M2M core. The image name does not give the
bandwidth of the capture.

Four relocations at descriptor offsets 0/4/8/12 select its map, sizes,
program and initialized data. The program has 16,528 words (66,112 bytes),
SHA-256 019ddb513d3bd04d41f3ff88f65e24c54a80cb2032fbc3227de33503b9a08b5b.
Read map entries 5/6 as LE32 and size entries 5/6 as LE16. They give
0x24000/0x24400 and 0x400 each. Independently, wlc_vasip_addr_int at
0x38ef10 doubles the map offset before adding the base. Slot spacing is
therefore 2,048 bytes. For **this image**, payload [96,208) corresponds to
word ranges [0x24010,0x24048) / [0x24410,0x24448) in 16-bit address units.
The initializer at 0x38f110 walks (word count, destination, data) blocks.
All seven blocks in the candidate DMW terminate below 0x9b01 in the same
address units. None initializes either report buffer. The GPL member index
lists the Broadcom AC/common VASIP directories without producer source files.
The module has no debug sections. No standalone LE32 literal for either
slot base or first candidate coefficient was found in the program bytes.
That search misses encoded, split or indirect addressing. The ARM loader and
the copies above establish neither the producer loop bounds nor component
order. Further AX58 decoding requires a matching producer listing with
instruction semantics, a report specification or a known complex test vector.

**GT.** Reused only the 595 records of the documented position session
60d03eaf-0351-4b28-ad17-d169bc5f2ac1 from history-snapshot.sqlite3 opened
read-only. Sequence numbers are contiguous; provisional duration 59.811626 s.
Using src/decoder.py, normalize each packet's 56 amplitudes to unit RMS,
average within nonoverlapping three-second windows and take Euclidean distances
between window means. Use the original near/middle/far cue intervals
[0,15), [15,30), [30,60). Removing three seconds at each end leaves 3/3/8
windows. Each unordered pair within a group is counted once.

| Window groups | Pair count | Min / median / max distance |
|---|---:|---|
| Near / near | 3 | 0.120 / 0.276 / 0.323 |
| Middle / middle | 3 | 0.303 / 0.471 / 0.479 |
| Far / far | 28 | 0.090 / 0.290 / 0.661 |
| Near / middle | 9 | 0.592 / 0.875 / 0.913 |
| Near / far | 24 | 0.720 / 0.833 / 0.964 |
| Middle / far | 24 | 0.287 / 0.426 / 0.664 |

With the full intervals, the near/middle minimum falls to 0.283 and their
within-group ranges overlap it. Middle/far also overlap within-group spread
with either trim. Near/far separation is the most consistent observation
here (full-window minimum 0.677, far/far maximum 0.661). These are repeated
windows from one traversal with coarse timing. Position, elapsed time and
activity are confounded. The latest retained panel history backup inspected
(November 1) contains zero session_annotations, map_points and map_routes.
There is no independently labelled repeat in that evidence for a localization
accuracy estimate. Reserve whole new sessions for evaluation.

## AX58 two-buffer comparison — November 13, 2026

Reused the November 2 stream below (operation `ee8a83f9ee78`, nine datagrams,
same SHA-256). All ranges here are half-open and relative to the payload.
Run the existing inspector command below with a new output path. Its
`two_apart` field compares frames in receive order. Seven comparisons of
frame n with n+2 give the union of differing ranges
`[20,23), [28,29), [68,70), [96,208)`. Each pair differs at 207.
There are nine distinct 112-byte slices at [96,208). The remaining 1,840
bytes at [208,2048) repeat exactly A/B/A/B/A/B/A/B/A. Their SHA-256
prefixes are 8e828e8ac5942790 and 6492488cb29ab20e. An independent parser
reassembled the original stream from ordered chunks in the read-only raw
journal, checked the stream hash and reproduced the two suffixes by direct
slicing. This is a second extraction of the same trial.

The matching AX58 wl.ko (SHA-256 dabb2f7e716d63f4ffa9163773b7f87c15050cb442d021db528194f0b25e68a8)
provides independent evidence for the boundary between host and PHY data.
In wlc_csimon_record_copy (0x2b5ec0), the host writes fields before offset
64. It writes offset 16 as a halfword and 18 and 19 separately. It selects
VASIP shared offset index 5 or 6 and submits an m2m_dd_xfer to ring item
+64 for 0x7c0 (1,984) bytes at 0x2b61f8. The success path toggles the index
modulo two. wlapi_get_svmp_addr_csi_rpt independently maps report numbers
0/1 to indices 5/6. The GPL bcm_csimon.h describes the 2,048-byte ring item.
Thus [64,96) is a 32-byte PHY-side prefix to the varying run. The transfer
length includes both the candidate coefficients and the alternating suffix.
The data support excluding the suffix from fresh-sample analysis for this
profile. They cannot distinguish stale memory from stable per-slot contents.

For each [96,208) slice, interpret consecutive byte pairs as signed words.
All 504 little-endian values fit [-2077,2175], versus [-32517,32764] for
big-endian (only 71/504 fit signed 13-bit range). Three LE values exceed
signed 12-bit range. Grouping adjacent LE words into 28 complex candidates
also gives structure: for each frame form z from consecutive pairs and compute
abs(sum(z[2:] * conj(z[:-2]))) divided by the product of the two vector norms.
The nine values round to 0.96–0.98, versus 0.43–0.71 at lag one. This supports
testing two interleaved series. Swapping the components preserves this score.
Neither the observed numerical width nor this correlation establishes effective
precision, I/Q order, sign convention, scaling, chain count or tone ordering.
The copy routine transports opaque PHY bytes. A producer definition or known
input/output vector for this build is needed to label the 28 pairs.

Local checks: six inspector tests and twenty raw-pipeline tests passed with
`unittest discover -s tests -p test_ax58_payload.py` and
`unittest discover -s tests -p test_raw_pipeline.py`. No new RF trial.

## Offline AX58 structure audit — November 2, 2026

Analyzed only the nine retained frames from ee8a83f9ee78; no network/device
commands. Added scripts/inspect_ax58_payload.py, a bounded read-only audit with
exclusive report creation. Reproduce with:

```powershell
.venv/Scripts/python.exe scripts/inspect_ax58_payload.py --input recordings/ax58-active-20261101/ee8a83f9ee78/20261101T233945Z-63aa99aa7f1e/stdout.bin --output <new-local-report.json>
```

All offsets below are payload-relative, after the retained 16-byte Netlink
header. The stream SHA-256 remains bed6904c71800308fd6066264e9afb7a25d8a2a3c8f21a4ba49fdc15c0294248.
The private structure.json beside the original evidence contains all fields,
intervals, payload hashes and changing byte offsets, without assigning IQ values.

| Offset | Observation across nine records | Interpretation limit |
|---|---|---|
| 4..9 | Exact known Pi MAC | Agrees with independently recorded peer baseline |
| 10..15 | Exact known AX58 AP BSSID | Agrees with independently recorded association |
| 16..19 | LE word 0x02011004 | Different from GT decoder gate 0x04041004; semantics unvalidated |
| 20..23 | Increasing LE uint32 | Candidate timer only, units and RF event unknown |
| 24..27 | Constant 0x89947124 | Not a per-record timestamp in this sample |
| 28..31 | Signed view [-47 or -48, -30, -128, -128] | RSSI-like pattern only; no unit/calibration established |
| 96..2047 | Dense bytes; changes present | Not established as 976 int16 coefficients or any other IQ layout |

Nine payload hashes are distinct; 1,947 byte positions vary, including offsets
20,21,22,28,68,69 in the first 96 bytes. Changing data alone does not establish
motion, a valid coefficient region, valid tail length or absence of stale bytes.
The retained GPL bcm_csimon.h (dec941981c85-bcm_csimon.h) defines a 2,048-byte
ring item and explicitly allows actual data to be smaller; it does not define
the observed PHY coefficient layout. Prior sender analysis independently supports
a 16-byte transport header plus 2,048-byte copy, not valid measurement length.

Candidate word deltas: 504044, 503957, 504025, 563832, 445555, 502575, 504011,
504003 ticks. Under an unvalidated microsecond hypothesis their total is
4.032002 s, versus 4.0559531 s of reader monotonic time. Per-interval residuals
range from -74.4436 to +88.00532 ms. Thus the two clocks are approximately
consistent over this short span but cannot be substituted sample-by-sample.
Buffering/polling is a possible explanation, not proven; nine records cannot
identify clock units, drift, wrap behavior or loss. No production timestamp
conversion or GT decoder change was introduced.

Independent byte slicing/int.from_bytes extraction reproduced all address and
candidate timer fields; this checks extraction, not their physical meaning.
Tests: five test_ax58_payload tests passed (including every partial-frame cut,
error flags, length mismatch, non-increasing clock and modular candidate delta);
20 test_raw_pipeline tests passed. Commands: unittest discover -s tests -p
 test_ax58_payload.py -v and -p test_raw_pipeline.py -q using the project Python.
Source hash remained unchanged. Next: establish PHY word packing and valid data
length from applicable retained source/build evidence before enabling any decoder.
A later separately scoped capture with known conditions is needed to validate
signal response; this sample contains no motion ground truth.

## AX58 first active AP/Pi acquisition — November 2, 2026

User authorized one active trial and temporary Pi reassociation. Operation
`ee8a83f9ee78` ran at 2026-11-01 23:39:45 UTC (November 2, 02:39 Moscow).
Source: RP-AX58 firmware 3.0.0.4.388_24694-g71d4ea1, wl0.1 AP/radio 0,
identified Pi peer, Netlink protocol 23/group 2. Installed module hash and
baseline are retained in deployment.json. Requested interval 500 ms; monitor
window five seconds, reader eight seconds. ADD/enable/disable/delete and reader
all exited zero. No second active attempt was made.

Nine complete 2,064-byte datagrams arrived in 19,538 envelope bytes. Reader
sequences are 0..8, all truncated=false and receive_error=null. Independent
manual envelope parsing agrees with raw_pipeline replay: nine frames, zero
invalid envelopes. The radio DDR transfer counter independently increased
0 -> 9; ACK-failure/overflow counters stayed zero. Reader receive-time intervals
are approximately 520 ms except one 416 ms; these are not verified RF timestamps
or a driver-loss measurement. Netlink length fields equal 2,064; type/sequence
fields differ on one datagram and are not interpreted as reliable counters.

Raw SHA-256: bed6904c71800308fd6066264e9afb7a25d8a2a3c8f21a4ba49fdc15c0294248.
Private evidence: recordings/ax58-active-20261101/ee8a83f9ee78/
20261101T233945Z-63aa99aa7f1e/ (stdout.bin, stderr.bin, events.jsonl,
validation.json, raw.sqlite3, derived.sqlite3). SQLite ingestion is explicitly
an offline import of retained live evidence; journal reconstruction is byte-
identical. All frames remain raw-only with profile=null. No GT decoder applied,
no validated AX58 coefficients, motion/localization or pose result claimed.

Pi roam plan 19d800f2a36b was rejected before acquisition and returned to its
original association; evidence retained. A single ordinary directed ASUS_65
SSID discovery refreshed Pi's BSS cache. Plan 70f638a52d74 then confirmed AX58
association and returned to the original AX56 BSSID/profile after roughly 61 s.
The guardian's final log and a separate SSH identity/boot check agree. Scoped
check/apply/check preserved the log locally and removed only its owned remote
file. AX58 retained its boot ID, both monitors are disabled/empty, no CSI
userspace listener or helper remains, and exact temporary binaries were removed;
a later active-reader check passed. This excludes observed device reboot, not
all possible transient impact on other home clients. Original state and rollback
are recorded in deployment.json and ROLLBACK.md.

Final local validation: `.venv/Scripts/python.exe -m unittest discover -s tests -q`
ran 187 tests in 78.066 s: 178 passed and nine opt-in native tests skipped.
The separate local Linux runs passed all five supervisor and four reader tests
before device dispatch. `node --test tests/test_panel_ui.cjs`: nine passed.
`git diff --check` passed (only Windows line-ending notices). Full Python log:
recordings/ax58-active-20261101/final-tests.log. These tests use fixtures;
their simulated device-cleanup messages are not additional device experiments.

Next: inspect AX58 payload structure/timing offline, then design a separately
bounded Pi receiver integration. One short success does not establish sustained
safety, losslessness, a validated decoder or a deployable observation system.

## Active-trial preflight and local supervisor checks - November 1-2, 2026

User explicitly accepted one active AX58 trial and its reboot/hang risk. All
activity in this checkpoint remained read-only on devices. Monitors were disabled
and empty, installed module hash matched the retained build. Eth1 BSS was down;
eth2 had the Managed GT upstream connection. Virtual AP wl0.1 was up with Pi
initially present, independently identified from Pi wlan0 address. A later
prepare recheck found that list empty; no plan entry/upload/activation followed.
Pi NetworkManager cached BSSID showed AX56 A0:36:BC:16:85:B9; target AX58 AP
address read directly was A0:36:BC:9B:BF:8A. No scan was triggered. The radio
association snapshot is not a guarantee against later roaming.

Private baseline/command evidence: recordings/ax58-active-20261101/.
Build manifest: recordings/ax58-active-build-20261101/build.json. Both ARM
executables are ELF32 little-endian ARM, flags 0x5000200. Static builds use the
already installed Zig 0.15.2; no router package/runtime installation.

Linux supervisor tests replace wl with a harmless logging fixture and use a
socket-free fake reader. Initial failures were exit 127 from a CRLF shebang;
correcting the fixture produced five passing cases in 15.250 s. They cover
ordinary command order/output separation, no activation before readiness,
cleanup after ADD/enable errors, and HUP. Four Linux native-reader tests passed.
Five PC active-plan tests pass, including changed peer/path/bounds, reboot,
partial-file refusal, explicit risk gate and Pi disappearing before activation.
Full Windows discovery before the last guard test: 183 tests, 174 passed/nine
opt-in skips, 79.718 s; log retained in the preflight evidence directory.
Diff check passed. No live cleanup or acquisition claim follows from these tests.

## Saved-record replay acceptance — November 1, 2026

Before update, GET measurements for October 20 session
`210ad70f-fd78-4bfb-bb92-f776e36ef038` returned 422. Read-only export retained all
21 prefixes and labels locally. Independent uint32 extraction at offset 20
again gave a first delta of 1,186.090651 s under the provisional interpretation.
Local segmented processing retained all 21 samples, one discontinuity/two
segments, one ordinary gap and median within-segment interval 0.200021 s.
Global duration is unknown; a stale initial record remains only a hypothesis.

Panel deployment `20261101T181210Z-31c28c` used the existing 17-file mapping,
original-byte/mode backups, service/history baseline and checked panel-only
rollback. Deployment verified identical whole-history counts/raw hash and active
service. Post-deployment GET returns 200 for the same session with the expected
segmentation. Exported records and annotations compare equal before/after.
Raw concatenation SHA-256:
`893362248e0b2548f0333a4e902ca73c6d6c8f1c319cc5847466dc83354743db`.
Post-deployment `scripts/rollback.py --panel-only --check` passed. No rollback
apply was needed; no radio settings, capture, package, schema or history change.

Evidence in ignored `recordings/replay-repair-20261101/`: before export,
local-replay.json, remote-acceptance.json and full-tests.log. Synthetic regression
checks cover wrap, repeated/backward/large jumps, invalid records, filter restart,
API annotation refusal without mutation, record-order rendering and live-window
handling. Commands/results:

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests -q
node --test tests/test_panel_ui.cjs
git diff --check
```

Python: 174 discovered, 170 passed/four opt-in skips, 78.310 s. Node: nine
passed. Diff check passed. Actual browser visual inspection was not performed.
The original acquisition controls were not re-tested; their October 20 evidence
is retained. Initial stream provenance remains an open source-side question.

## Ordinary acquisition documentation search — October 28, 2026

PC-only search streamed the already retained exact-release ASUS GPL archive;
no archive code executed and no private records or devices accessed. The selected
31,934 documents/scripts total 345,077,733 bytes; no `csimon`/`csimond` or
`channel state information` matches. Runtime 37.200 s. Exact selection, exclusions,
public-source checks and limited negative conclusion are documented in
REPEATER-CSI-RESEARCH.md. Helper and JSON report:
`recordings/ax58-normal-acquisition-20261028/` (ignored).

Reproduction:

```powershell
.venv/Scripts/python.exe recordings/ax58-normal-acquisition-20261028/search_documentation.py
```

The scanned count/byte total also matches the separate candidate count from
the previously retained complete archive member index. This checks selection
coverage, not independence of the negative content-search result. No active
acquisition procedure was established. Proposed isolated-bench conditions are
in AX58-READER.md, pending user decision; no device plan applied. Only documents
changed; `git diff --check` passed, no test-suite rerun for these documentation
changes. Prior code validation remains the 172-test checkpoint below.

## Pi receiver runtime/storage smoke check — October 28, 2026

Operation `39ab258501ff`, manifest scope `pi_transport_checks`. After local
payload/rollback guard tests, preparation recorded boot/panel state and absence
of `/tmp/ruview-transport-39ab258501ff`. Pre-run narrow rollback check passed.
Code was delivered through stdin to bounded Python, loaded in memory, and
created only the three planned output files. No package installation, router
access, service restart or operational-history write occurred.

Generated 32 envelopes with opaque 2,064-byte payloads: 69,118 total stream
bytes, 17 journal chunks, 29 stderr bytes. Receiver returned zero producer exit,
`received`, SQLite quick_check `ok`, and exact input/output equality. Reported
receive/verification interval: 0.022502 s. This small, memory-fed synthetic run
is not a sustained throughput, radio timing or SD power-loss benchmark.
There was no AX58 traffic and no actual SSH producer channel consumed on Pi;
the channel interface was synthetic (actual SSH channel behavior was tested
separately on PC in the preceding checkpoint).

Stream SHA-256:
`5b0bab98a03f9f7345cebcf6495ec5dcc8de9ee8325d994d0a97b2dde2dcad72`.
The three outputs were copied to ignored `recordings/pi-transport-39ab258501ff/`
and checked byte-for-byte before removal. Post-run check, scoped rollback apply,
and a separate final check passed. Manifest status `restored`; boot ID and active
panel service unchanged; no matching probe process or temporary directory left.
SSH stdout/stderr/events and `report.json` remain on PC.

Independent PC replay used:

```powershell
.venv/Scripts/python.exe scripts/raw_pipeline.py process --raw recordings/pi-transport-39ab258501ff/raw.sqlite3 --output recordings/pi-transport-39ab258501ff/derived.sqlite3
```

Result: 32 frames, zero invalid frames; a separate read-only SQL query confirms
all 32 are `raw-only`. No CSI decoding/measurement claim follows. The source
origin remains `synthetic`. Commands for preparation/run/cleanup are documented
in ROLLBACK.md. No existing recording was read or removed.

Local validation: `.venv/Scripts/python.exe -m unittest discover -s tests -q`
discovered 172 tests, 168 passed/four opt-in Linux skips in 78.343 s; output is
`recordings/pi-transport-39ab258501ff/full-tests.log`. Six targeted probe/rollback
tests also passed after organizing the test cases. `git diff --check` passed.
Cleanup messages in the unit-test log are mocked fixture output; actual Pi
cleanup is supported by the separate deployment/SSH evidence above.

## Bounded channel-to-journal receiver — October 28, 2026

Implemented `src/raw_transport.py` and nine local tests in
`tests/test_raw_transport.py`. Generated envelope: 2,170 bytes, containing one
opaque 2,064-byte candidate Netlink payload. No private recording was used.
Fixtures cover fragmented stdout/stderr, committed prefix observed through a
separate SQLite connection before a later receive error, early exit without
EOF, nonzero/missing status, byte budgets, existing-output refusal and provenance.
An independent transport exercise uses actual Paramiko client/server channels
over `socket.socketpair()` on the PC, sending exit status before final data.
Exact bytes/SHA-256 and separately stored stderr match; replay stays raw-only.
No listening server or project-device connection is created by this test.

Validation:

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests -q
git diff --check
```

Full suite: 166 discovered, 162 passed, four opt-in Linux skips, 78.079 s.
Log: ignored `recordings/transport-readiness-20261028/full-tests.log`.
`git diff --check` passed. Printed capture-cleanup messages in that test log
are fixture output, not evidence of remote actions in this run. Dependencies
unchanged. No remote deployment/configuration/firmware/capture-history change.
This validates bounded local receipt and its error handling, not Pi throughput,
AX58 RF acquisition, remote cleanup or a source-specific decoder. The receiver
requires a separately reviewed dispatch/termination/rollback owner; it does not
supply an active source command or claim the end-to-end target is finished.

## Ordinary acquisition readiness — October 28, 2026

Scope: read-only Pi availability check after the user requested ordinary CSI
work without further failure experiments. First SSH connection timed out in
five seconds. User reconfirmed Pi availability; one retry succeeded, with strict
host checking, BatchMode and the existing lab key. Remote commands:

```sh
uname -m
python3 --version
df -Pk /home/pi
systemctl is-active ruview-lab-panel.service
test -d /home/pi/ruview-lab && echo PROJECT_DIRECTORY_PRESENT
```

Observed: aarch64; Python 3.13.5; filesystem 14,434,168 KiB total,
2,360,840 KiB used, 11,444,280 KiB available (18%); service active; project
present. SSH exit 0. The initial timeout does not identify its cause. No router
connection, capture, deployment, configuration or file change on devices.
No throughput, end-to-end panel or AX58 acquisition claim follows from this.
An attempted refresh of the official ASUS support page timed out; no new
vendor-supported CSI procedure was verified from that attempt.

## Guarded ADD and callback matrix — October 28 continuation

PC-only original ARM instruction execution, same hash-locked module. The new
`--activation-matrix` starts from a synthetic already-enabled state; it does not
run or recommend an enable-before-ADD sequence. Six scenarios cover absent
peer, existing peer with bit 0x02 clear/set, ADD allocation failure, later SCB
initialization, and SCB-init allocation failure. SCB binding initially is zero.
Peer lookup, callback bodies and `wl_add_timer` execute original instructions;
allocation and kernel operations are explicit stubs. Calls after failed init
are deliberate conditional tests, not proven runtime-reachable paths.

Observed: absent/bit-clear ADD returns 0 without binding/timer. The bit-clear
case followed by the selected auth callback faults at `.text+0x2b5a94`, write
address `0x0c`. Allocation failure returns -22 with null timer; deliberately
invoking the callback then faults at `.text+0x22214c`, read address `0x25`.
Existing bound-peer and later successful SCB-init controls pass. Exact state
snapshots and stub calls are in
`recordings/ax58-activation-review-20261028/activation.json`; mapping-aware
callback/registration disassembly and its helper are alongside it.

Reproduction:

```powershell
.venv/Scripts/python.exe scripts/emulate_ax58_lifecycle.py --module recordings/source-classification-20261013/ax58-a15a0ecf225d-wl.ko --activation-matrix
.venv/Scripts/python.exe -m unittest discover -s tests -q
git diff --check
```

Matrix completed. Full suite discovered 157 tests: 153 passed, four opt-in Linux
skips, 78.417 s; full output retained in the same evidence directory. This rerun
also checks that starting with an unbound SCB preserves the earlier ENB/timer
results. Ten emulator tests now cover both matrices. Diff check passed.
No new dependency beyond the previously pinned Unicorn, no device access,
firmware/deployment/history change, or commit. Active alternatives remain
unqualified; research conclusions and limitations are in REPEATER-CSI-RESEARCH.md.

## Original ARM instructions in synthetic memory — October 28 continuation

PC only, no SSH/device operations. Installed optional `unicorn==2.1.4` in the
existing venv and pinned it in requirements-research.txt; no device dependency
changed. `scripts/emulate_ax58_lifecycle.py` uses the same hash-locked module as
the static audits and explicit synthetic objects/stubs, with per-invocation
instruction/time bounds. It executes the real peer-lookup functions. The selected
AP deinit runs before an explicit synthetic hash-table peer removal; the full
kernel/SCB free chain and scheduling are not modelled.

ADD/deinit retained MAC `020000000001`. Absent-peer ENB reached an unmapped
four-byte write at address `0x210`, PC `.text+0x2b561c`, after 179 instructions,
with the enabled byte already set. Present-peer ENB returned zero after 232
instructions; explicit DEL cleared the slot and empty ENB returned zero after
151. These controls do not establish capture or safe command ordering.
Mode +0x100=0 timer controls retained a queued timer through cancellation,
skipped its cancelled callback, and freed it in a later freelist pass; an
unqueued timer was freed directly. Kernel cancellation/locking/allocation calls
are stubbed, so this does not establish concurrent or device stop safety.

An independent mapped-A32 `.text` immediate-field/named-relocation survey found
18 external named CSI references and no undecoded mapped A32 spans. It found
no additional named peer-removal CSI hook; computed aliases/indirect paths are
outside that claim. Reproduction helper and results, disassembly, emulator JSON
and full test logs remain under ignored `recordings/ax58-slot-closure-20261028/`.
The research document records the decision to keep the proposed active sequence
blocked. No live failure or historical incident reproduction is claimed.

Checks:

- `.venv/Scripts/python.exe scripts/emulate_ax58_lifecycle.py --module recordings/source-classification-20261013/ax58-a15a0ecf225d-wl.ko`: completed the classified fault and control scenarios.
- `.venv/Scripts/python.exe -m unittest discover -s tests -p test_ax58_emulation.py -v`: six passed, 29.615 s.
- `.venv/Scripts/python.exe -m unittest discover -s tests -q`: 153 discovered, 149 passed, four opt-in Linux skips, 42.024 s.
- `.venv/Scripts/python.exe -m pip check`: no broken requirements.
- `git diff --check`: passed.

Synthetic failure/cleanup logs in the suite are expected, not device actions.
All prior edits and historical capture data were retained; no commit was made.

## CSI slot and AP registration review — October 28 continuation

PC-only, same module/header hashes as the wrapper-lock review below. No device
connection or experiment. Mapping-aware function inspection and independent
stdlib exact-word/branch/relocation checks confirmed AP callback registration,
ADD MAC persistence before the enabled test, disabled AP teardown CSI gating,
and ENB's nonempty-slot iteration with unchecked peer lookup. These establish a
conditional unsafe path, not its observed occurrence or whole-program reachability.
`wl_schedule_task` submits to `queue_work_on`; pre-lock/free interleavings remain
unproven. Findings and remaining prerequisites are in REPEATER-CSI-RESEARCH.md.

Evidence directory: ignored `recordings/ax58-slot-review-20261028/`, containing
the mapping-aware reproduction helper, disassembly, function/caller JSON,
`independent-audit.json` and complete `unittest.log`. Existing evidence is retained.
Reused the audit command below; it passed with active/runtime safety flags false.
`python -m unittest discover -s tests -p test_ax58_contract.py -v` passed four
tests, now including eleven altered instruction sites and seven altered
relocation targets across the three mutation checks. The complete local command
`.venv/Scripts/python.exe -m unittest discover -s tests -q` discovered 147 tests:
143 passed, four opt-in Linux native-reader tests skipped. Synthetic error logs
and mocked cleanup messages are expected test output, not remote operations.
`git diff --check` passed. No dependencies, deployment changes or commits.

## AX58 wrapper-lock review — October 28, 2026

Local Windows PC only; no device experiment, connection, raw acquisition or
change to deployment state. User reported Pi available, but this review did not
need it. Inputs: retained AX58 module SHA-256
`dabb2f7e716d63f4ffa9163773b7f87c15050cb442d021db528194f0b25e68a8`
and GPL header SHA-256
`efcba85dff6df5ad80e82777bb04e35fea16011f5f80a41b9a04be4134fdd1d5`.

Mapping-aware Capstone/pyelftools inspection of ioctl, timer, free-list and AP
peer teardown functions found shared wrapper-lock offsets and additional
lifetime bookkeeping. Exact findings, addresses and remaining uncertainty are
in REPEATER-CSI-RESEARCH.md. Reproduction helper, function/caller metadata and
disassembly are in ignored `recordings/ax58-locking-20261028/`.
Independent stdlib instruction/relocation checks passed using:

```powershell
.venv/Scripts/python.exe scripts/audit_ax58_contract.py --module recordings/source-classification-20261013/ax58-a15a0ecf225d-wl.ko --header recordings/ax58-review-20261012/gpl-selected/efa9a95e39e1-wlioctl.h
.venv/Scripts/python.exe -m unittest discover -s tests -p test_ax58_contract.py -v
git diff --check
```

Audit passed with active-safety/runtime flags still false. Three tests passed,
including rejection of five altered lock/gate/teardown instruction sites and
four altered call targets. Tests require optional retained firmware/header
fixtures and skip when absent. Diff whitespace check passed. The earlier full
suite in this chat preceded these edits; only the relevant new tests were rerun.
These checks validate evidence extraction and conservative reporting, not live
locking, safe monitor activation, complete teardown coverage or CSI decoding.

## Active lifecycle preparation and final local checks — October 22, 2026

No device experiment in this checkpoint. The retained exact AX58 module was
inspected through disassembly and independently checked A32 words/relocations
in the extended `audit_ax58_contract.py`. DSB timer cancellation/free ordering,
disabled callback rearm and wrapper cancellation/free paths are now explicit;
their locking/lifetime safety remains unproved. Exact offsets, input hashes and
the audit reproduction command are in REPEATER-CSI-RESEARCH.md. The bounded
active design and missing implementation/rollback prerequisites are in AX58-READER.md.

The positive audit passed. Additional local fault checks patched only the
in-memory `read_elf` return: each of the 10 newly checked relocation targets was
replaced with `unexpected_target`, and one byte was flipped at each of the five
new instruction-block starts. Each of these 15 cases raised ValueError; original
module/header files remained unchanged. This tests fail-closed audit behavior,
not runtime safety or an independent hardware measurement.

Final Python suite: 143 tests in 11.969 s, OK with 4 optional Linux skips
(139 executed; 18 passive-wrapper tests). Node UI suite: 7 passed.
Commands: `.venv/Scripts/python.exe -m unittest discover -s tests -q` and
`node --test tests/test_panel_ui.cjs`. `git diff --check` passed. Review added
wrong/reused-plan, missing-dry-check and final-cleanup-failure regressions;
metadata now separates the initial execution gate from later accepted risk.
No new firmware, dependency, device setting, raw session or commit was created.

## Authorized passive AX58 trial — October 22, 2026

The user explicitly requested a trial after the remaining release-notifier risk
was explained. Exactly one protocol-23/group-mask-2 run used the reviewed ARM
helper, two-second interval, 64-record ceiling and duration+2 emergency alarm.
CSI stayed disabled. Fresh rollback inspection passed before execution.

Operation `b9821d3edd5f`; receive UTC 14:17:57–14:17:59 (17:17:57–17:17:59
Moscow). SSH receive elapsed 2.059 s; exit 3; stdout 8 bytes (`RUVRAW1` magic),
stderr 53 bytes (exact zero-record diagnostic). Zero datagrams were reported;
this is expected with monitoring disabled, not a negative CSI capability test.
Evidence root: `recordings/passive-reader/b9821d3edd5f/20261022T141757Z-8d4799071756/`.
The manifest preserves execution baseline, risk acceptance, receive status,
output sizes, diagnostic path and verified cleanup timestamp.

Before/after monitor states and counters matched, peers stayed empty, boot ID
was unchanged, and no userspace protocol-22/23 listener or owned helper process
remained. Exact helper bytes were verified before deletion; path absence was
checked afterward. Separate pinned SSH rollback inspection at UTC 14:18:20–21
also passed. No active CSI, firmware/settings change, Pi operation or history
deletion occurred. No repetition or alternative protocol was attempted.

The user subsequently reported noticing nothing unusual during this trial
(October 22 chat response). This is a subjective observation supporting the
technical checks, not an instrumented packet-loss or latency measurement.
Local full suite after the run implementation: 141 tests in 12.594 s, OK,
4 optional Linux cases skipped (137 executed). All 16 passive-wrapper tests
passed, including exact receive arguments, upload mismatch, transport failure,
unexpected exit with cleanup and refusal without explicit risk acceptance.
`git diff --check` passed. Synthetic error logs do not describe device faults.
The test does not resolve the active peer race, all kernel lifecycle paths,
protocol-22 behavior, actual CSI payload or live Pi processing. Next work remains
the separately evaluated active acquisition contract, not unrestricted capture.

## Passive AX58 reader preparation — October 22, 2026

Prepared operation `b9821d3edd5f` using read-only pinned SSH. Both radios had
disabled CSI monitors, empty peer lists and no userspace Netlink 22/23 reader;
the proposed `/tmp/ruview-passive-b9821d3edd5f` file was absent. Preparation and
the separate `rollback.py --passive-reader-only --check` agreed on unchanged
boot identity and monitor state. No upload, executable, socket or active capture
was started. Pi availability was confirmed, but no Pi access was needed.

Evidence: ignored `deployment.json:passive_reader_checks` and per-command
stdout/stderr/metadata in `recordings/reader-probe/` and
`recordings/repeater-diagnostics/`, UTC 13:37:03–13:37:33. No raw CSI records
were obtained; loss and receive behavior are not measured. No rollback apply
was needed. At this preparation checkpoint the plan was `prepared-blocked`;
the subsequent authorized trial and restored state are recorded above.

Local tests: 10 new passive plan/outcome/ownership tests; complete unittest
discovery reported 135 tests in 12.041 s, OK, 4 optional Linux cases skipped.
Covered complete no-data evidence, unexpected exits/partial output, foreign or
partial files, changed boot/monitor/file, live process refusal and preservation
of existing manifest fields. These mocks do not establish kernel safety.

Independent exact-word/relocation checking corroborated the saved disassembly's
NULL Netlink cfg; the retained GPL source exposes a global release notifier
path still requiring review. Details and hashes: REPEATER-CSI-RESEARCH.md.
The first source-read attempt incorrectly treated the GPL ZIP as a flat tree;
the corrected read streamed its nested TGZ without extracting or changing files.

## GT panel deployment acceptance — October 20, 2026

After fresh reversible panel deployment, ran one bounded 20-second-budget
GT-AX11000 eth6 capture at 200 ms using the configured associated AX56 peer.
Session `210ad70f-fd78-4bfb-bb92-f776e36ef038` retained 21 320-byte prefixes.
The driver script paused after at least ten records, waited for confirmed pause,
held for two seconds, resumed until ten additional records, then stopped.
Polling confirmed stable count/countdown during pause, new records after resume,
and terminal `stopped` with no active capture. The budget is not elapsed wall
time; capture was deliberately stopped early.

Replay GET returned 422, `Device timer repeated or reset; start a new capture`.
Separate read-only extraction of uint32 timer fields at offset 20 found no
nonincreasing adjacent values. Seq 0 -> 1 instead jumps by 1,186,090,651 ticks
(1,186.090651 seconds under the provisional microsecond interpretation).
Seq 11 -> 12 spans 4,080,392 ticks around pause; other observed intervals range
from 168,905 to 231,666 ticks. `LiveSignal.add` rejects deltas above ten seconds,
explaining the 422 without proving a reset. A stale initial buffered record is
a hypothesis, not established provenance. Do not discard it or widen the guard
without a checked acquisition-boundary model. No loss count can be inferred
reliably from this discontinuous stream.

Evidence is retained in ignored `recordings/panel-acceptance-20261020/`:
`baseline.json`, `verify.py`, `result.json` (polls, checks, timer metadata and
cleanup outcome). The script exits unsuccessfully on the replay error; earlier
control assertions did pass. The timer extraction checks stored field values
separately from API replay, but is not an independent RF-time measurement.

Post-test narrow cleanup check found GT monitor disabled, empty peer list and
no csimond; boot identity matched baseline. SQLite quick_check was OK with
13 sessions/2,120 records, an increase of exactly one session/21 records.
Raw history was not deleted. Capture verification remains
`acceptance_failed_cleanup_verified`; AX58 acquisition, full raw payloads,
localization, browser visual behavior and endurance were not tested.
An additional digest over all prior raw records, excluding only the new session,
matched the pre-test baseline. `git diff --check` passed for documentation.

## RE200 V5 offline platform classification — October 16, 2026

Completed bounded decompression after the user resumed work. The official
matching-build image contains a main LZMA stream at offset 49,264, decoded to
5,194,576 bytes with EOF verified, within 32 MiB decoder/16 MiB output bounds.
Initial offset 49,262 failed because of two padding bytes; the earlier bootloader
memory-limit failure was separately resolved with a 96 MiB PC-only budget.
Main-image VxWorks 5.5.1/MT7628 labels are supported independently by MIPS
little-endian startup instruction decoding. No unchanged ASUS Linux/ARM reader
reuse is possible on this candidate platform. Its region and installed-image
equality are not verified. CSI/beamforming capability labels do not establish
measurement export; no usable sender was identified. No remote settings changed.

Reproduction, hashes and limits: NETWORK-CSI-EXPORT.md and the new
`scripts/audit_re200_profile.py`. The CLI completed; invalid-image rejection,
existing-output preservation, `py_compile` and `git diff --check` passed. The
earlier 125-test suite result remains historical; it was not rerun for this
standalone offline classification tool. Raw reports are retained privately.

## RE200 management identification — October 16, 2026

Final continuation: the user supplied the local password; one normal browser
login succeeded. Hardware `RE200 5.0` and firmware `1.0.4 Build 210408
Rel.37106n (8285)` were observed. The login page already exposed the versions,
so the earlier HTTP-only blocker below was not evidence of required login.
The firmware page confirmed the values without selecting update/check actions.
The credential was stored only in the ignored private store and normal logout
selected. No configuration changed. An official version/build/release-matching
V5 archive was downloaded to the PC; region/installed-image identity are not
verified. Initial decompression hit its 64 MiB memory cap; driver/CSI analysis
was not completed. See NETWORK-CSI-EXPORT.md for hashes and exact limitations.

Earlier HTTP-only attempt (superseded for identification):

The user requested an attempt to resolve the remaining hardware profile.
Pinned GT-AX11000 SSH reads found DHCP hostname RE200 at `.155`; an independent
HTTP GET returned a TP-Link repeater page. `.113` is leased to HPC7596B, despite
the shared translated ARP MAC. Only `.155` received HTTP requests.

Referenced static login resources were inspected. The exact device metadata
read traced from firmwareModel (`POST /?code=2&asyn=0`, body `0|1,0,0`) returned
401, so neither revision nor firmware was obtained. No stored TP-Link login is
available; no passwords were guessed or reused from ASUS. No settings changed.
Bounds, request plans, raw evidence and limitations are in NETWORK-CSI-EXPORT.md
and private `recordings/re200-identification-20261016/`. The management address
is now identified; CSI capability and exact firmware profile remain open.
This continuation changes documentation only; `git diff --check` passed.

## Stock network CSI export comparison — October 15–16, 2026

Question: can AX58 send CSI straight to a Pi IP/port without a forwarding helper,
and can AX56 use exactly the same approach? Completed bounded firmware/rootfs
audits found no working stock configuration for either device. This does not
prove every hidden export path absent. RemoteWL IP/port controls were checked
against CLI usage and command tables, not assumed to carry CSI. Detailed scope,
hashes, path classifications and reproduction: [NETWORK-CSI-EXPORT.md](NETWORK-CSI-EXPORT.md).

AX58 audit read 1,769 regular files (78,091,074 bytes), including 541 ELFs;
AX56 read 1,651 (76,206,302 bytes), including 498 ELFs. All 25 named CSI
functions in each module were surveyed through ELF relocations: the discovered
network export targets remain local Netlink. Generic network imports, OUI/libc
false positives and AX56's bundled 43684 firmware blobs were retained with
explicit limitations. Directory-entry totals agree with the earlier inventories;
this is consistency, not independent algorithmic confirmation.

Independent live evidence for AX56: pinned SSH, matching firmware/kernel and
bounded module readback hash, two AP/up radios, one association each, disabled
empty CSI with zero counters, kernel-only Netlink 22/23 and unchanged boot ID.
The initial `sha256sum` command was unavailable; its batch stopped. A separately
planned readback computed the hash on the PC, without installing anything.
No remote mutation, socket listener, new service or CSI activation occurred in
this investigation. No new rollback owner was needed. Prior self-test plans
remain restored; no repeat of the October 5 experiment was attempted.

Checks: both audit CLIs completed; `python -m unittest discover -s tests -q`
passed 125 discovered tests in 12.774 seconds (121 executed, 4 optional native
Linux skips). The three new tests cover invalid input, SCSI false positives
and a CSI marker beyond the first 5,000 bytes of a line. `py_compile` for both
audit scripts and `git diff --check` passed. Existing Linux helper tests were
not rerun because native code did not change in this step.

Conclusion: the helper transport is a candidate for reuse on AX56, not a
validated identical acquisition/decoder profile. AX56 helper execution and both
active CSI streams remain unvalidated. Correction on October 16: the inventory
already names TP-Link RE200 AC750, R02 near the printer. Its revision, firmware
and IP remain unknown. Official revision-specific downloads and the EU V1 manual
were checked (sources and limits in NETWORK-CSI-EXPORT.md); no matching-build
CSI audit or device access was performed. The earlier missing-model statement
was incorrect. The ASUS comparison checkpoint is complete; stop as requested,
retain evidence, propose a commit title and leave the live acquisition goal open.

## AX58 socket-free ARM reader validation — October 15, 2026

The local compiler is pinned in `requirements-native-build.txt`; ARM ELF and
four local Linux socket-free tests are documented in [AX58-READER.md](AX58-READER.md).
`reader_probe.py` supports only a socket-free test, with manifest baseline and
`rollback.py --reader-only --check` required before upload. No CSI enable,
ADD, protocol selection or active reader mode is exposed by this wrapper.

First operation `794b24803b6e` failed during nonblocking SSH `sendall`, before
chmod/execution. Separate readback found a 24,576-byte exact prefix of the
28,516-byte build, no matching executable process and unchanged boot identity.
Its precise size/hash was recorded as `inspected_partial` in the private
manifest; narrow rollback check/apply/check passed. The incomplete transfer
was not retried in place. Neither raw evidence nor old incident data was deleted.

The sender now advances its stdin offset after each successful `send` and waits
boundedly for window updates on timeout. A real local SSH socket-pair test
independently transmitted 65,536 exact bytes through a 32,768-byte window.
This extends the diagnostic collector only for explicit stdin <=65,536 bytes;
it never logs stdin contents or reconnects/retries a remote command.

New operation `54eb642bed79` recorded a fresh baseline and passed rollback dry
check. Exclusive upload/readback and chmod succeeded. AX58 executed the static
ARM helper with only `--self-test`: exit 0, two envelopes of 2,064 and 17 payload
bytes, exact synthetic byte patterns, counters/timestamps and truncation/error
metadata all verified independently by the Python wrapper. Full evidence:
`recordings/reader-probe/20261015T192651Z-66e550dee166/`. This is executable/SSH
framing validation, not real CSI or Netlink delivery. The self-test opens no socket.

Exact temporary file removal, no matching process, unchanged boot ID and both
CSI monitor/peer/counter baselines were checked after execution and again with
the standalone narrow rollback check. Both operations are `restored` in
`deployment.json:reader_self_tests`. No Pi file/service changes or router settings
were made. Full Windows suite: 122 discovered, 118 executed successfully and
4 optional Linux skips; all 4 Linux tests passed separately in local WSL.
Compile checks passed. Live receive, lifecycle under active CSI, decoding and
forwarding to Pi are not validated; next is a separately bounded passive-reader
plan with monitors still disabled. No commit created.

## AX58 live preflight — October 15, 2026

**Superseded empty-output interpretation:** later this day a deterministic
local test reproduced a race in `ssh_diagnostics.collect`: final stdout/stderr
arriving after the empty-buffer sample but before EOF handling were discarded
while returning status zero. Two regressions failed before the fix (including
loss of byte-limit enforcement), then passed when buffers were rechecked after
terminal state. Earlier raw logs are retained unchanged; empty results below
cannot establish missing state or programs. This is a demonstrated failure
mechanism, not proof of the timing of every earlier SSH result.

Corrected read-only queries in `recordings/ax58-corrected-preflight-20261015/`
show eth1 AP=1/BSS=up, historical peer authenticated/associated/authorized,
DWDS_ACTIVE and channel 4/20 MHz; wl0.1 AP/up with empty association list;
eth2/wl1.1 AP/down with empty lists. Loader/libc listing now returns sizes
138,516 and 1,254,272 bytes. Boot ID remains unchanged. Commands and complete
streams are saved with 10-second/256-KiB per-command bounds; no retries,
uploads, monitor changes or process/service changes were performed. An earlier
runtime inventory attempt failed because this shell lacks `command`; the later
successful directory listing was a different read-only method, not evidence
that a failed `command -v` proved programs absent.

The new local BSS audit and minimal-reader build are documented in
[repeater research](REPEATER-CSI-RESEARCH.md#ax58-bss-field-audit-and-reader-candidate-october-15)
and [AX58-READER.md](AX58-READER.md). Linux socket-free reader tests passed four
cases. The Windows full suite initially passed 111 discovered tests (3 optional
Linux tests skipped); the fourth Linux backpressure test was added afterward
and passed in WSL. No ARM helper execution or real CSI reception is claimed.

Purpose: resume the user-selected AX58-to-Pi live acquisition target without
repeating the October 5 failing activation. Authenticated pinned-host SSH used
read-only commands, sequentially, without retries; each diagnostic was journaled
locally with a 10-second deadline and 256 KiB output cap. Plans were written
before each batch. The connection helper separately checks `productid` using
its existing diagnostic bounds. No files/settings/processes were deployed or
changed on either device; no rollback action was necessary.

Observed on AX58:

- Firmware `3.0.0.4.388_24694-g71d4ea1`, kernel `4.19.183`, ARMv7.
- `/lib/modules/4.19.183/extra/wl.ko` SHA-256
  `dabb2f7e716d63f4ffa9163773b7f87c15050cb442d021db528194f0b25e68a8`
  exactly matches the offline inspected release module. `/proc/modules` lists
  `wl` as live; this is not a dump/hash of loaded executable memory.
- Netlink 22/23 have kernel entries (port ID zero), no userspace listeners.
- Both `eth1`/`eth2` monitors disabled, peer lists empty, transfer/ACK/overflow
  counters zero. The eth1 association list contains the same address as the
  October 5 incident; eth2 has an empty list. `wl0.1` lists another peer whose
  identity was not established; it was not queried or used for an experiment.
- `ap` returns 1 on eth1, eth2 and wl1.1, but empty on wl0.1. These getters
  do not establish the BSS configuration fields used by `wlc_scbapfind`.
- `eth1 status` and `eth1 sta_info <historical-peer>` return zero bytes with
  exit status zero; `eth2 status` reports not associated. Do not interpret
  these empty/inconsistent observations as a validated active CSI partner.
- Boot ID unchanged across the recorded AX58 boot checks; initial uptime
  increased from 183325.27 to 183325.54 seconds. The final status/sta_info batch
  did not include an additional boot-ID check. No CSI activation was attempted.

Pi reports aarch64, Python 3.13.5, load averages 0.00/0.00/0.00 and 11,444,480
KiB available on the filesystem holding the project. These are readiness
observations, not a collector throughput/storage durability test.

Private evidence and exact command plans are under ignored
`recordings/ax58-live-{preflight,radio-preflight,module-preflight,link-preflight}-20261015/`
(the first directory is `ax58-live-preflight-20261015`) and
`recordings/pi-live-preflight-20261015/`; connection model checks are in
`recordings/repeater-diagnostics/`. Raw stdout/stderr and diagnostic events are
retained. No payloads were received: decoder, frame timing and loss remain
unvalidated. Independent link to prior static evidence is the on-device file
hash; it confirms applicable bytes, not the cause of the historical reboot.

Decision: keep the capture block. Same-build risk and the historical peer are
still present. Establish a safe activation/reader contract before any new mutation.
The original report and October 13 user-confirmed cause are already retained;
requesting that report again was unnecessary. Rereading the original ZIP on
October 15 confirmed its recorded SHA-256 and the existing decision to proceed
to stage 2 without reopening the documentary incident review. New-method safety
validation is distinct from asking the user to prove the old incident again.
This preflight does not complete the user's live acquisition task.

## Completed offline recovery and GT history import — October 15, 2026

Scope: `src/raw_recovery.py`, the existing raw pipeline/CLI and generated local
SQLite fixtures. No device, private history or credential access. Recovery
validates and copies a committed snapshot into a new failed/incomplete journal;
it preserves chunk clocks, events and partial tails. Import reads one session
in the existing GT history schema and preserves exact BLOBs, sequence values,
session diagnostics and provenance. It does not reuse legacy derived values.
Full behavior and bounded refusal conditions are in [RAW-PIPELINE.md](RAW-PIPELINE.md).

Independent checks: a child process ingested one block and exited with
`os._exit(73)`, bypassing Python cleanup; the readable `running` journal was
copied successfully and processed only as partial. Before/after hashes showed
the source unchanged. This tests abrupt process exit between commits, not a PC
power cut, BSoD, a crash during SQLite commit or hot-journal repair. Separate
test-side `struct` unpacking checked imported envelope bytes and sequence gaps
against generated legacy BLOBs. Decoded first/last I/Q pairs matched the fixture
integers; full logs and unknown clocks/loss were preserved in provenance.

Twenty-one new tests also cover incomplete tails, corrupt bytes/clocks, byte/row
and diagnostic limits, deadlines, failed copy transactions, sidecar refusal,
existing-output protection, prefixes, short/failed/running sessions, unsupported
profiles, identity conflicts, invalid sequences/BLOB types and CLI exit codes.
A 70-record fixture additionally crossed multiple ingestion chunks and retained
every original sequence and byte in order, checked with independent unpacking.
No raw data or source files were deleted. The tests use disposable fixtures,
not operational history or a radio producer.

Final validation:

- `.venv/Scripts/python.exe -m unittest discover -s tests -p 'test_raw*.py' -q`:
  40 raw-pipeline/recovery tests passed in 3.179 seconds before the additional
  multi-chunk regression case; that case is included in the final full run.
- `.venv/Scripts/python.exe -m unittest discover -s tests -q`:
  all 106 tests passed in 12.007 seconds. Expected failure logs and printed
  cleanup reports originate from fixtures/mocks, not device actions.
- `.venv/Scripts/python.exe -m py_compile src/raw_pipeline.py src/raw_recovery.py scripts/raw_pipeline.py tests/test_raw_recovery.py`:
  passed.
- `git diff --check`: passed; Git's LF/CRLF conversion notices are not whitespace
  errors. No Git settings were changed.

Acceptance: the defined offline recovery/SQLite-import step is complete and
marked accordingly in NEXT-STEPS. No physical disk repair, actual user-history
import, live queue/drop validation, source-local reader, Pi performance test or
device deployment is claimed. Next work requires a separate GT integration
plan and leaves repeater acquisition blocked. Work stops at this checkpoint.

## Offline raw-storage/processing prototype — October 15, 2026

Scope: Python implementation and synthetic PC-only tests, with no router,
repeater or Pi connections. The user offered Pi access and requested a bounded
checkpoint without DoS; no live collection, overload, service change or remote
rollback was attempted. The intervening PC BSoD was attributed by the user to
their graphics-driver update, not to the research.

`src/raw_pipeline.py` and `scripts/raw_pipeline.py` implement a new raw journal
and separately created derived database. Exact input chunks are committed before
parsing; unknown profiles and Netlink datagrams are not forced through the GT
decoder. Partial envelopes and failures preserve committed evidence. Both
databases retain stage events and full error tracebacks when storage permits.
Existing database/output paths are refused. The format, CLI, limits and recovery
gaps are documented in [RAW-PIPELINE.md](RAW-PIPELINE.md).

Twenty new tests cover fragmented framing, preserved partial input, transport
failure, unknown profiles, prefix classification, receive errors, real SQLite
`SQLITE_FULL` induced with a page limit, byte budgets, delayed/slow processing,
decoder exceptions, raw integrity checks, metadata validation, output protection,
persisted diagnostics and a subprocess CLI round trip. Input reconstruction is
checked directly against the generated stream; raw database hashes before/after
processing provide a separate nonmutation check. SQLite `integrity_check` also
passes after the induced storage failure. These checks do not simulate physical
power loss, exhaust the PC disk or establish any RF/driver safety result.

Validation on the final code:

- `.venv/Scripts/python.exe -m unittest discover -s tests -q`: 85 tests passed
  in 10.777 seconds. Failure tracebacks and cleanup messages are expected local
  test-fixture output, not device actions.
- `.venv/Scripts/python.exe -m py_compile src/raw_pipeline.py scripts/raw_pipeline.py tests/test_raw_pipeline.py`:
  passed.
- `git diff --check`: passed. No UI/browser or device tests were run because
  the panel, deployment and existing collection paths were not changed.

Limitations: only deferred processing of terminal journals is implemented.
An abrupt termination can leave `running`, which processing refuses. A full
store cannot guarantee the current uncommitted chunk or even the failure event;
the raised error is not suppressed. Unknown loss/timing remain unknown. This
checkpoint is complete locally; live repeater support and stage 2 remain open.
Next: bounded interrupted-journal recovery and a verified legacy GT import
adapter before a separately planned live integration.

## Ordinary ADD and reader contract — October 14–15, 2026

PC-only static inspection of the existing official AX56/AX58 `wl.ko` files,
using their previously recorded SHA-256 values. No new CSI records or device
connections. Mapping-aware disassembly covered six relevant functions per
module and surveyed their ELF relocation callers. This avoids the October 13
linear disassembler's stop at AX56 inline data. Both lookups can return zero;
AX56's enable consumer checks that result, while AX58's corresponding consumer
does not. A separate stdlib ELF/A32 reader verified dispatch targets, relocation
names, zero-return instructions, byte gates and the consumer guard difference.
It does not prove a live failure or identify the prior incident's cause.

The ordinary ADD/peer-mode findings, AP-named association caller, reader framing
and loss limitations are documented once in
[REPEATER-CSI-RESEARCH.md](REPEATER-CSI-RESEARCH.md#ordinary-add-and-reader-contract-2026-10-1415).
Managed upstream support, exact lookup field names, runtime lifecycle safety,
interface/unit mapping and repeater payload interpretation remain unverified.
No source is newly enabled or classified as operational.

Evidence/helpers: ignored `recordings/managed-contract-20261014/` (the start date).
Original public modules/images and private history were not modified. The first
post-disassembly search used a Windows wildcard path unsupported by `rg` and
failed; the corrected directory plus `-g '*.asm'` search succeeded. No evidence
was inferred from the failed search. The saved GPL inventory had no matching
`wlc_bsscfg.h`, `wlc_scb.h` or `wlc_scb.c` names, so field names are not asserted.

Validation:

- `.venv/Scripts/python.exe recordings/managed-contract-20261014/inspect_contract.py`
  passed both input-hash checks and emitted mapping-aware disassembly/callers.
- `.venv/Scripts/python.exe recordings/managed-contract-20261014/verify_contract.py`
  passed both independent opcode/branch checks. Its evidence scope is narrower
  than the complete research conclusion.
- `.venv/Scripts/python.exe -m py_compile recordings/managed-contract-20261014/inspect_contract.py recordings/managed-contract-20261014/verify_contract.py`
  passed.
- `.venv/Scripts/python.exe -m unittest discover -s tests -q` passed all 65
  tests in 8.683 seconds. Expected exceptions/logs came from simulated failure
  fixtures; printed cleanup messages are mock results, not device actions.
- `git diff --check` passed. Application code and dependencies are unchanged;
  UI tests, hardware checks and remote rollback commands were not run.

The next implementation checkpoint is the offline raw-storage/processing
boundary in RECORDING.md. Repeater deployment requires the remaining static
and operational safety gates plus a separately recorded reversible plan.

## Stage 2 exact-release firmware inspection — October 13, 2026

Scope: official public firmware downloads, the existing AX58 GPL archive,
saved panel report metadata and PC-only static analysis. No device connection,
monitor change, new capture, firmware execution, deployment or rollback action.
Per-image/module hashes, source URLs, method classification and limits are in
REPEATER-CSI-RESEARCH.md under the stage 2 checkpoint. Originals and inspection
helpers are retained in ignored `recordings/source-classification-20261013/`.

Both official firmware image hashes matched ASUS release descriptions; ZIP
CRC checks passed. AX56 rootfs traversal indexed 2,366 entries with zero bad
blocks reported; AX58 traversal indexed 2,521 entries. NIC sender functions
were found in both release modules. All 25 AX58 CSI function-body hashes match
the GPL prebuilt object. A second reader using only `struct` confirmed the
0..4 command dispatcher and -2 default return in each firmware module, separately
from the pyelftools/Capstone disassembly. This independently checks the narrow
static ADD_AP rejection, not runtime mode support or safe acquisition.

Tool limitations were retained rather than interpreted as device failures:
the AX56 whole-container listing hit a non-UBIFS volume, the CLI's Windows path
handling produced an empty root listing, and its official image has a 20-byte
erase-block remainder. Explicit volume selection and POSIX inode traversal
resolved listing. A false AX58 SquashFS magic match was rejected by the
superblock version check. Linear disassembly stops on inline data in two AX56
functions; conclusions are limited to verified code regions. No new sensor data
exists to validate payload decoding, timing, loss, station mode or localization.

The local inspection environment adds only the optional packages pinned in
requirements-research.txt. Existing application requirements and device software
are unchanged. The user's follow-up requires off-router receipt/storage and
decoding; the planned boundary and offline failure scenarios are in RECORDING.md.

Validation after installing the optional inspection dependencies:
`.venv/Scripts/python.exe -m pip check` reported no broken requirements;
`.venv/Scripts/python.exe recordings/source-classification-20261013/verify_static.py`
passed both command-dispatch checks and the 25-function AX58 comparison;
`.venv/Scripts/python.exe -m unittest discover -s tests -q` passed all 65 tests.
Expected failure-path logs came from local fixtures, including simulated storage
and SSH failures; cleanup messages do not represent device operations.
`git diff --check` passed. No application code changed in this checkpoint.
Device behavior, full raw acquisition and the proposed processing boundary
remain untested at runtime.

## User-supplied DHD watchdog report review — October 13, 2026

Input: `dhd_watchdog_dos.zip`, containing only `F-01-dhd-csimon-watchdog.txt`.
The user describes it as the incident explanation and asks to proceed to the
next roadmap stage after documentation. No reported trigger was executed.
The archive remains unchanged locally; hashes, claim-by-claim assessment and
the distinction between the GT/DHD report and the AX58 incident are in
`REPEATER-CSI-RESEARCH.md`, under the user-supplied watchdog report section.

Local checks found that both timer predicates are false for return `-40`;
replacing the operator cannot fix the proposed failure case. Eight representative
return/Boolean-flag combinations were evaluated and agreed, independently of
the Boolean-algebra argument. Matching AX58 GPL headers define `BCME_NODEVICE`
as `-40`; the inspected DHD watchdog uses logical `&&` and its conditional
file-output branch, not the described ring-overflow path, can return that code.
Those sources do not independently verify the report's different compiled GT
binary. The contemporaneous GT and AX56 uptimes also do not support a mesh-wide
reboot during the saved incident. Results and extracted header hashes are in
ignored `recordings/user-incident-review-20261013/`.

Initial outcome: the short report alone left causal links unverified. The user
then explicitly confirmed the incident cause based on objdump and additional
analysis. The current record therefore attributes the CSI/DHD watchdog cause
to the user's confirmed finding; the full binary evidence was not inspected by
the assistant. The preceding excerpt checks retain their limited scope and do
not substitute for reviewing that evidence. Documentary milestone 1 is complete;
stage 2 classification is next at the user's direction. The preference for
separate source acquisition and processing is in `RECORDING.md`, with safety and
localization benefits still requiring validation. Runtime capture/preparation blocks and the unresolved manifest
incident are unchanged. No device was contacted or changed, and no dynamic
reproduction, driver patch or new CSI capture was performed.

Validation: archive inventory/read and local predicate/source checks completed;
`git diff --check` passed. This follow-up changes documentation and the ignore
entry for the input archive only; application tests were not rerun. The earlier
65-test result below belongs to the preceding diagnostic-code task.

## RP-AX58 offline incident review and diagnostic repair — October 12–13, 2026

Scope was entirely on the PC: retained October 5 logs/ELF, public ASUS source
downloads and local SSH simulations. No router, repeater or Pi connection was
made; no CSI was captured, history removed, device state changed or rollback
executed. Operation `99256b673931` remains restored with an unresolved incident.

The ASUS **Others** download category supplied the exact GPL archive for
`3.0.0.4.388_24694`, including build suffix `g71d4ea1`. Its indexed 337,401
members include CSIMON headers and a DHD sender, but not the NIC
`wlc_csimon.c` implementation referenced by `wl.mk`. Shared constants agree
with parts of the retained collector, without proving installed-build safety.
The static ELF symbol comparison uses GPL toolchain libraries, not copies of
the installed libraries, and remains preliminary. Sources, hashes, search
scope, hypothesis table and the separately reviewed A/B/C test plan are in
[REPEATER-CSI-RESEARCH.md](REPEATER-CSI-RESEARCH.md), in the October 12–13 review.
Downloaded artifacts and comparison reports are retained locally under ignored
`recordings/ax58-review-20261012/`. No proprietary binaries or raw device logs
were added to Git or submitted to external services.

Two diagnostic failure mechanisms are distinguished from the reboot cause:
the old BufferedFile read could retain a short fragment on timeout, and Paramiko
exec acknowledgement could wait indefinitely despite the supplied channel
timeout. The new reader owns the channel before dispatch, drains both streams
incrementally, syncs each received chunk, bounds acknowledgement/output waiting,
and records incomplete outcomes instead of fabricating success or retrying.

Validation on 2026-10-13:

- `.venv/Scripts/python.exe -m unittest discover -s tests -p test_ssh_diagnostics.py -q`:
  18 passed. Direct Paramiko buffers and actual local SSH over socket pairs
  cover short/binary/no-newline output, channel close, transport loss, missing
  exec acknowledgement, missing exit status, late output, nonzero status,
  size limits, disk errors, fast-command dispatch races and stalled channel
  close. No lab device is involved.
- `.venv/Scripts/python.exe -m unittest discover -s tests -v`: 65 passed;
  full output is in the ignored evidence folder as `tests-final-20261013.txt`.
  The suite's printed capture-cleanup messages come from mocked rollback tests,
  not live device inspection.
- `git diff --check`: passed. No dependency or UI changes required JavaScript
  checks; no live rollback check was run.

A separate reviewer approved the A/B/C plan and final code after identifying
the unbounded exec acknowledgement and a fast-command completion race; both
were repaired and covered by regressions. The reviewer independently reran the
18 diagnostic tests and reported no remaining substantial findings. This is a
review of reasoning/code, not a new measurement of the AX58 incident. The local
rekey/close fallback test is synthetic; real device rekey behavior is untested.

These tests establish local output-preservation/error behavior, not recovery
of the missing incident bytes, elimination of radio reset risk or usable CSI.
Cause remains undetermined. The operational incident gate is still closed.

## RP-AX56 capability research — October 5, 2026

After the AX58 incident, the user requested a separate AX56 investigation.
Only authenticated read-only diagnostics were performed: model/firmware/kernel,
radio driver/revisions/modes, CSI state, associated links, program-file inventory,
boot messages, help and uptime. `HARDWARE.md` records the device-specific results.
No capture attempt was made. Final monitor state remained disabled/empty with
zero counters, and increasing uptime independently supports that this inspection
did not reboot the node. The existing capture block remains in force.

External check on the same date: the official
[ASUS RP-AX56 firmware page](https://www.asus.com/us/supportonly/rp-ax56/helpdesk_bios/)
and its public product API list installed release `3.0.0.4.386_51891`, dated
June 30, 2023. The release notes discuss AiMesh/GUI and security fixes; they do
not supply a CSI acquisition interface or establish compatibility with the
GT-AX11000 collector. The checked
[driver/download page](https://www.asus.com/us/supportonly/rp-ax56/helpdesk_download/)
and Linux 32/64-bit API results supplied no GPL/CSI collector package. This is
limited to those returned pages/categories, not proof that ASUS has no source
release or support information elsewhere. Page/API responses were retained in
the ignored local evidence folder; firmware was not downloaded or installed.

**Conclusion:** AX56 has a registered CSI subsystem, a different chip/driver
profile from AX58, and identified upstream radio links. There is still no
verified compatible userspace acquisition method or raw record. The lack of a
CSI-named executable and the presence of monitor commands do not settle whether
acquisition is possible. A repeat of the failed AX58 procedure would add network
risk without resolving the compatibility gap first.

Next research branches: seek vendor-provided exact-platform acquisition/format
documentation or matching source artifacts, and assess whether the already
working GT-AX11000 receiver can observe the AX56 peer as an additional radio
link. The latter would still be CSI received at the main router, not CSI exported
by AX56, and requires a separately reviewed experiment and rollback plan before
changing monitoring. Neither branch establishes triangulation or localization.

## RP-AX58 reboot during CSI feasibility probe — October 5, 2026

The user confirmed administrator password access to RP-AX58; the same credentials
also authenticated RP-AX56. Both devices reported ARMv7, disabled CSI monitors,
empty monitor peer lists and a kernel Netlink 23 endpoint. Associated upstream
links were identified separately for the two radios. These observations did not
establish a working capture API or binary compatibility.

A single RP-AX58 experiment, operation `99256b673931`, attempted the retained stock
GT-AX11000 collector on eth1 with a bounded eight-second observation. Local
checksum verification passed after the temporary upload; the rollback plan check
passed before execution. The SSH capture started around 19:10:38 Moscow time and
timed out at 19:11:03. The saved capture file contains zero bytes; no CSI record
was obtained. The reader requested 4096-byte chunks, so a timeout could discard
an internally buffered partial chunk. Consequently the empty file does not prove
the remote program emitted nothing, and the last completed remote step is unknown.

The user reported a likely node reboot and streaming interruption. At 19:14:04
Moscow time the node's uptime was 189.26 seconds, implying boot around 19:10:55
(approximate, subject to device clock synchronization). The current boot log says
`Last RESET due to SW reset`, reason `0x80000000`. Independently, the main router
logged node reconnection events after 19:11; its own uptime was about 512349 seconds,
and RP-AX56 uptime about 434250 seconds. The evidence establishes a recent AX58
reboot with strong temporal association to the probe, not a proven exact trigger.
No panic/oops trace explaining the reset was identified in the saved logs.
Watchdog/driver failure remains a hypothesis; a software-reset label alone does
not distinguish it from other reboot paths. Retrieved crashlog text includes boot
messages and must not be presented as a causal crash backtrace.

After reboot: both monitors disabled, no monitored peers or collector, temporary
file absent. This is recovery after reboot, not verified shell-trap cleanup.
The ignored deployment manifest stores initial state, file hash, final inspection
and the unresolved incident. Local raw diagnostic logs and filtered main-router
events are retained under `recordings/repeater-inspection-20261005/`.

Capture execution has been removed/disabled for both repeaters; no AX56 capture
was attempted. Next work is offline compatibility and incident analysis, with
read-only health checks as needed. Do not reproduce the failing probe on the live
mesh. Any future device experiment needs a separate reviewed plan and explicit
discussion of possible connectivity loss; a short duration does not bound driver
crash impact.

Local checks after disabling capture: `.venv/Scripts/python.exe -m unittest
discover -s tests -v` passed all 34 tests, including seven repeater safety tests.
`python scripts/rollback.py --repeater-only --check` passed against AX58 after
recovery, and `git diff --check` passed. These checks validate local safeguards
and the observed restored state, not firmware safety or a successful capture.

### Offline follow-up (same day; no device connections)

The saved main-router log places the first recorded AX58 deauthentication at
19:10:51 Moscow time, followed by disassociation at 19:10:52 and re-association
on one radio at 19:11:23. Together with the uptime-derived boot estimate this
narrows the disruption window, but neither source identifies the last completed
probe step. The final correctly dated pre-boot AX58 syslog line is an SSH login
at 19:07:27. There are no saved AX58 syslog entries for 19:10. This evidence gap
means absence of a panic, watchdog or collector message cannot exclude a failure
in any of those components. Post-boot watchdog firmware-check messages occur
after recovery and are not evidence that a firmware update caused this incident.

Static inspection of the retained collector found an ELF32 little-endian ARM
executable, 9,716 bytes, with interpreter `/lib/ld-linux.so.3`, dependencies
`libc.so.6` and `ld-linux.so.3`, and referenced symbol version `GLIBC_2.4`.
Embedded attributes name Cortex-A9; the compiler string reports GCC 5.5.0 from
Buildroot 2017.11.1. The previously saved repeater inspection reports ARMv7 and
both library paths exist. This rules out a simple claim that an AArch64-only
executable was copied to ARMv7, but does not verify library symbol versions,
instruction/ABI compatibility, or the driver/userspace CSI contract. No collector
startup output or successful receive was saved. Netlink endpoint numbering alone
does not fill that gap. The metadata agrees with the earlier retained strings
report, while neither source proves runtime compatibility.

The installed Paramiko source shows that `BufferedFile.read(4096)` accumulates
data until the requested size, EOF or an exception. An independent, local
in-memory stream test returned 39 diagnostic bytes and then raised a timeout:
zero bytes reached the caller, while all 39 remained inside its buffer. The old
capture loop did not flush that buffer on failure. This establishes a diagnostic
loss mechanism, not that 39 bytes (or any bytes) arrived during the real incident.
Artifacts `collector-elf-metadata.json` and `buffering-check.json` are retained
alongside the ignored incident logs. No live crash reproduction was performed.

**Assessment:** the reboot and its temporal association with the probe are
confirmed; a precise causal attribution to collector startup, monitor operation,
driver failure or watchdog action is not possible from the saved evidence.
Do not label this a proven ABI mismatch or a proven kernel panic. Before any
future live work, obtain authoritative compatibility information for the exact
firmware and assess a diagnostic path that preserves output during disconnects.
The next research can use offline vendor documentation or already obtained
firmware/source artifacts; it must not silently turn into a repeated live probe.

Local safeguards now also reject preparing a new operation while an incident
is unresolved. A restored operation cannot claim ownership of a later enabled
monitor, even when the peer happens to match. These changes preserve the incident
manifest and prevent stale rollback from affecting later device activity.

Follow-up validation: `.venv/Scripts/python.exe -m unittest discover -s tests -v`
passed all 36 tests (nine repeater safeguards); `git diff --check` passed. A scan
of tracked and non-ignored candidate files found one numeric substring match in
an existing hexadecimal illustration in `RESEARCH.md` (line 541), not a stored
credential. No other supplied-password matches or OpenSSH/RSA private-key headers
were found. Credentials, deployment state, raw
incident logs and the proprietary binary remain ignored. This is a targeted
current-file check, not an audit of all historical commits or all possible secrets.

## Format capture

GT-AX11000, eth6, monitored peer `A0:36:BC:9B:BF:89`, channel 4, interval
500 ms: 16 records. A second check at 100 ms: 98 records. In both cases,
the dynamic words occupy bytes `0x60..0x13f`, and the tail alternates between
two values. In the second capture, the driver reported 99 transfers, 1 ACK
failure, and 0 overflows; 98 records were saved.

## Motion test

Session `a184adec-4489-4322-996e-41b059851ed4`, 60 seconds, 592 records.
One person stood in the long room, then waved both arms, then stood still again.
According to the user, no other people were moving. Median change in
normalized amplitude: 0.0189 initially, 0.1316 during motion, 0.0181 afterward.
The interval with high change was approximately 13.0–38.6 s. Chat commands were not
synchronized with the recording clock, so the boundaries are approximate.

## Position test

Session `60d03eaf-0351-4b28-ad17-d169bc5f2ac1`, 60 seconds, 595 records.
Three coarse segments: near the router, the middle of the room, and the far end.
Estimated median RMS amplitudes: 1586, 1545, and 1527 raw units. Distances
between mean normalized profiles: 0.597, 0.759, and 0.315. Transitions
between positions fall within the windows, and annotations were made through chat commands.
The result shows sensitivity to scene position, but does not provide a person's
coordinates and is not a trained room classifier.

## Confounded test

The first session, `c2cd2e65-6601-4b07-be59-2bb2a41773c3`, includes the user's father
moving in the same room throughout the recording. It is retained as a collection check,
but is not used to draw conclusions about the user's hand movements.

## Planned localization validation protocol

Moved from NEXT-STEPS on 2026-10-06; no new experiment results are implied.

### 5. Collect a small repeatable dataset

Start with points in R08, R07, and R02 after the user selects their exact locations.
Use separate bounded sessions and repeat each condition:

- Stillness and arm movement at a fixed point.
- Walking between marked points, including stops and changes of direction.
- An empty apartment/room baseline with the user's exit interval labeled.
- Motion elsewhere in the apartment to test cross-room confusion.

Record other occupants, doors, facing direction, changed furniture/devices, and
unusual network activity. Vary route order, speed, and stops. Keep whole later
sessions, preferably from another day, out of threshold/model tuning. Neighboring
frames from one recording must not be split randomly into train and test sets.

Done when recordings and labels can be replayed and independently checked,
including transitions and uncertain intervals.

### 6. Evaluate simple location estimates before expanding scope

First compare room/zone classification against simple baselines on held-out
sessions. Report confusion between zones, false motion events per hour, missed
motion, detection delay, and the fraction of time with insufficient data.
If testing continuous positions later, report distance errors and uncertainty.
The runtime predictor must not receive the test's reference route or cue sequence.

Use the earlier repeater feasibility results when choosing the sensing sources.
If observations do not distinguish zones reliably, investigate additional
supported peer links on the ASUS or revisit the documented repeater blockers.
Identify the current monitored peer before treating its link as a
known path on the map. Device placement does not establish a working sensor.
