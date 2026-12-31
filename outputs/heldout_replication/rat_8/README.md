# Rat 8: a test on an animal the model never saw

The encoders were trained on rats 9, 10, 11, 3 and 4 and stay frozen here. The rules for the days and the channel are at the top of `agents/last_three_rats.py`, the rules for the test in `agents/heldout_replication.py`. Rat 9 was re-scored first as a control and matched the saved poster numbers (largest R2 difference 0.0000, identical window counts).

**Rat 8 replicates the pre-stimulus result for the band powers, but not clearly for the spectrum.** The result of the rat is `8c7s`: channel 8c7, only the days until conditioning stopped. There the spectrum beats the shuffled control in 9 of 13 windows (p=0.13). The version with all days (`8c7`) is reported next to it.

Windows where each input predicts reflex size better than each control (one-sided sign test):

| Input | Conditioning days, shuffled | Conditioning days, same clock time | R2 (shuffled) | All days, shuffled | All days, same clock time | R2 (shuffled) |
|---|---|---|---|---|---|---|
| 1 s before, spectrum | 9 of 13 (p=0.13) | 10 of 13 (p=0.05) | -0.0171 (-0.0240) | 26 of 36 (p=0.006) | 21 of 35 (p=0.16) | -0.0208 (-0.0253) |
| 1 s before, 6 band powers | 13 of 13 (p=0.0001) | 11 of 13 (p=0.01) | 0.0019 (-0.0029) | 31 of 36 (p<0.0001) | 25 of 35 (p=0.008) | 0.0007 (-0.0028) |
| 1 s before, waveform | 11 of 13 (p=0.01) | 10 of 13 (p=0.05) | -0.0207 (-0.0240) | 20 of 36 (p=0.31) | 21 of 35 (p=0.16) | -0.0241 (-0.0240) |
| 30 ms after stimulus | 10 of 13 (p=0.05) | 7 of 13 (p=0.50) | -0.0132 (-0.0175) | 19 of 36 (p=0.43) | 20 of 35 (p=0.25) | -0.0163 (-0.0163) |

The effects are very small. All R2 values are below zero except those of the band powers, which are 0.002 and 0.001. A negative R2 means that the input does not predict reflex size better than the window's average, even where it beats the control.

## The rat

| | 8c7s, conditioning days (down) | 8c7, all days |
|---|---|---|
| Trials, days | 210,452, 70 | 527,066 of 527,067, 181 |
| Trials and days tested | 47,545, days 8 to 69 | 135,600, days 8 to 180 |
| M and H peaks | 3.4 and 8.2 ms | 3.6 and 8.4 ms |
| Trials passing the M-wave rule | 24.4% | 26.5% |
| `H chg` (corrected) | -12.6%, below the 20% criterion | +8.8%, below the 20% criterion |
| Plain average reflex, baseline to late conditioning | 138 to 167 uV (+21%) | 138 to 182 uV (+32%) |
| EMG beyond 5000 uV, missing values | 0.00%, 0 | 0.00%, 0 |
| Median pre-stimulus ECoG | 531 uV | 559 uV |
| ECoG samples at the limit of the recording range | not measured separately | 0.001% |
| Cortical drift against sham | 8.0 against 5.6, fails | 19.1 against 5.5, passes |

The log says "completed 50 days of down conditioning. About 20% down" on day 69.1. The recording went on in control mode. One trial (201838, day 64) has no second before the stimulus and is left out.

## The six EEG channels

This rat has one EMG and six EEG channels. The main channel is the one with the largest average response 7 to 18 ms after the stimulus in the last 10 days before conditioning. The rule was fixed before the recording was opened and does not look at the reflex, at a prediction or at anything after conditioning began. The result of the rat is the result of its main channel. The other channels were run once, with all days only, and are extra:

| Channel | Response, 7 to 18 ms | Ongoing ECoG at selection | Spectrum, shuffled | Spectrum, same clock | Band powers, shuffled | Band powers, same clock |
|---|---|---|---|---|---|---|
| 8c2 | 14.1 uV | 597 uV | 25 of 36 | 24 of 35 | 28 of 36 | 21 of 35 |
| 8c3 | 5.5 uV | 435 uV | 27 of 36 | 24 of 35 | 29 of 36 | 25 of 35 |
| 8c4 | 18.8 uV | 524 uV | 25 of 36 | 22 of 35 | 24 of 36 | 19 of 35 |
| 8c5 | 17.2 uV | 176 uV | 26 of 36 | 18 of 35 | 28 of 36 | 19 of 35 |
| 8c6 | 16.5 uV | 168 uV | 18 of 36 | 21 of 35 | 30 of 36 | 19 of 35 |
| **8c7** (main) | 18.9 uV | 501 uV | 26 of 36 | 21 of 35 | 31 of 36 | 25 of 35 |

**The choice was close.** 8c7 leads 8c4 by only 1%, and both other windows (3 to 30 ms and 11 to 18 ms) would pick 8c4. The rule stands. 8c4 gives a similar picture against shuffled trials with all days, but its band powers do not beat trials from the same clock time (19 of 35).

## Cautions

- **The rat did not reach the 20% criterion.** The plain average even rises, because the stimulus response (M) rose as well; `H chg` corrects for that.
- **The drift passes only with all days,** which include more than 100 days after conditioning stopped. It is not evidence of a change with learning.
- **The average EMG** has a tall artifact near 0.4 ms, two peaks in the M range (about 2.2 and 3.4 ms), two in the H range (about 6.7 and 8.3 ms) and a small extra bump near 10.7 ms.
- **The ECoG is more than twice as large** as in the nine rats before (181 to 254 uV), except in channels 8c5 and 8c6 (about 150 uV). Almost no samples are at the limit.
- **The six channels are not independent tests.** They come from the same animal, the same trials and the same reflex.

## Use of AI

Claude (Anthropic) ran the existing scripts and the checks, looked up the lab's log notes and drafted this report. Tarun Senthil viewed the average EMG plots of both versions and judged them usable. No analysis setting or model was changed.
