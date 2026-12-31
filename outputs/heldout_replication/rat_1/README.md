# Rat 1: a test on an animal the model never saw

The encoders were trained on rats 9, 10, 11, 3 and 4 and stay frozen here. The rules are in `agents/heldout_replication.py`, and the rule for the days is at the top of `agents/last_three_rats.py`. Rat 9 was re-scored first as a control and matched the saved poster numbers (largest R2 difference 0.0000, identical window counts).

**Rat 1 does not replicate the pre-stimulus result.** It is reported as it came out, with the same settings as the other rats.

Windows where each input predicts reflex size better than each control (one-sided sign test):

| Input | Shuffled | Same clock time |
|---|---|---|
| 1 s before, spectrum | 6 of 15 (p=0.85) | 9 of 15 (p=0.30) |
| 1 s before, 6 band powers | 9 of 15 (p=0.30) | 7 of 15 (p=0.70) |
| 1 s before, waveform | 5 of 15 (p=0.94) | 6 of 15 (p=0.85) |
| 30 ms after stimulus | 13 of 15 (p=0.004) | 9 of 15 (p=0.30) |

All four R2 values are below zero. The signal after the stimulus beats shuffled trials but not trials from the same clock time, so it is not evidence of a trial-by-trial link.

## The rat

| | Rat 1 (up) |
|---|---|
| Trials, days used | 362,440 of 574,195, 95 days |
| M and H peaks | 3.4 and 6.2 ms |
| Trials passing the M-wave rule | 15.0% |
| `H chg` (corrected) | +17.7%, below the 20% criterion |
| Plain average reflex, baseline to late conditioning | 90 to 96 uV (+7%) |
| EMG beyond 5000 uV, missing values | 0.00%, 0 |
| Median pre-stimulus ECoG | 32 uV |
| Cortical drift against sham | 8.8 against 6.3, fails |

Days before the amplification of the EEG channel was raised are left out. The tested days are 20 to 94 of the days used.

## Cautions

- **The ECoG is weak and unstable.** 32 uV compares with 181 to 254 uV in the nine rats before. The daily median is 7 to 9 uV on days 0 to 6 (before the tested days), about 30 uV until day 38, and then changes between about 26 and 490 uV from day to day. The lab's notes give no reason. This result may therefore say more about the recording than about the animal.
- **The stimulus changed during conditioning.** The log says that its duration went from 5 ms to 1 ms about 25 days after conditioning began.
- **The average EMG** has two peaks in the M range (about 2.0 and 3.4 ms) and a small, broad H-reflex. M and H are close together (3.4 and 6.2 ms), so some M-wave may spill into the H measure.
- **Few trials pass the M-wave rule** (15.0%, like rat 15 with 14.9%), which may make the test less sensitive.
- The standard script writes about "down-conditioning" whatever the direction. Ignore that line and use `H chg`.

## Use of AI

Claude (Anthropic) ran the existing scripts, looked up the lab's log notes and the daily ECoG size, and drafted this report. Tarun Senthil opened the average EMG plot and asked Claude to judge it; Claude judged it usable. No analysis setting or model was changed.
