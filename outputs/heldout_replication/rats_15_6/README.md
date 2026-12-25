# Rats 15 and 6: a test on animals the model never saw

The encoders were trained on rats 9, 10, 11, 3 and 4 and stay frozen here. The rules are in `agents/heldout_replication.py`. Rat 9 was reprocessed first as a control and matched the saved poster numbers (largest R2 difference 0.0000, identical window counts).

**Rat 6 replicates the pre-stimulus spectrum result. Rat 15 does not.** Both are reported as they came out, with the same settings.

Windows where each input predicts reflex size better than each control (one-sided sign test):

| Input | Rat 15, shuffled | Rat 15, same clock time | Rat 6, shuffled | Rat 6, same clock time |
|---|---|---|---|---|
| 1 s before, spectrum | 9 of 13 (p=0.13) | 6 of 12 (p=0.61) | 15 of 16 (p=0.0003) | 13 of 15 (p=0.004) |
| 1 s before, 6 band powers | 7 of 13 (p=0.50) | 8 of 12 (p=0.19) | 14 of 16 (p=0.002) | 14 of 15 (p=0.0005) |
| 1 s before, waveform | 6 of 13 (p=0.71) | 2 of 12 (p=1.00) | 7 of 16 (p=0.77) | 10 of 15 (p=0.15) |
| 30 ms after stimulus | 6 of 13 (p=0.71) | 5 of 12 (p=0.81) | 15 of 16 (p=0.0003) | 15 of 15 (p<0.0001) |

The effects are very small. All four R2 values are below zero in rat 15. In rat 6 the pre-stimulus R2 is -0.0055 for the spectrum (shuffled -0.0159) and 0.0060 for the band powers; after the stimulus it is 0.036.

## Each rat

| | Rat 15 (down) | Rat 6 (up) |
|---|---|---|
| Trials, days | 394,316, 67 | 454,286, 98 |
| M and H peaks | 3.2 and 7.8 ms | 4.0 and 6.4 ms |
| Trials passing the M-wave rule | 14.9% | 28.7% |
| `H chg` (corrected) | -44.0%, conditioned | +7.3%, below the 20% criterion |
| Plain average reflex, baseline to late conditioning | 107 to 101 uV (-6%) | 253 to 314 uV (+24%) |
| EMG beyond 5000 uV, missing values | 0.00%, 0 | 0.00%, 0 |
| Median pre-stimulus ECoG | 185 uV | 254 uV |
| Cortical drift against sham | 39.5 against 39.4, fails | 33.7 against 20.9, fails |

## Does rat 15's cortex respond to the stimulus?

Yes, but weakly. From 3 to 30 ms its average ECoG moves 10.6 uV peak to peak, against at most 2.1 uV in averages of the same length before the stimulus. Rat 9 gives 12.2 uV and rat 6 gives 14.5 uV (from day 4). The shape is less steady across 5-day blocks in rat 15 (median correlation of each block with the rest 0.55) than in rat 9 (0.94); rat 6 is lower still (0.24). The first 3 ms are stimulus artifact. An average cannot rule out artifact decay or pickup from the muscle. See `avg_ecog.png` and `agents/avg_ecog_check.py`.

## Cautions

- **Rat 6, days 0 to 3:** the ECoG is almost flat (about 3 uV, about 4% of trials). The lab log says that on day 3.9 the EEG channel changed to unrectified storage and its amplification went from 1000 to 10000. These days were kept, so the settings match rat 15's. They fall in one 5-day window, so removing it would change each count by at most one window. The input scaling was also fitted with those days included.
- **Rat 6, ECoG size:** 254 uV is above the 181 to 226 uV seen in the seven earlier usable rats.
- **Rat 6, M and H are close together** (4.0 and 6.4 ms), so some M-wave may spill into the H measure. This matters most for the result after the stimulus.
- **Rat 15** has the lowest share of trials passing the M-wave rule of any rat processed so far, which may make its test less sensitive. Rat 13 replicated with 19.7%.
- The standard script prints "down-conditioning WORKED" whenever H/M falls, whatever the direction or size. Ignore that line for both rats; use `H chg`.

## Use of AI

Claude (Anthropic) set up the environment, ran the existing scripts, wrote `agents/avg_ecog_check.py` and drafted this report. Tarun Senthil viewed the average EMG plots. No analysis setting or model was changed.
