# Rat 7: a test on an animal the model never saw

The encoders were trained on rats 9, 10, 11, 3 and 4 and stay frozen here. The rules for the days and the channel are at the top of `agents/last_three_rats.py`, the rules for the test in `agents/heldout_replication.py`. Rat 9 was re-scored first as a control and matched the saved poster numbers (largest R2 difference 0.0000, identical window counts).

**Rat 7 replicates the pre-stimulus result, for the spectrum and for the band powers.** The result of the rat is `7c6s`: channel 7c6, only the days until conditioning stopped. The version with all days (`7c6`) is reported next to it and agrees.

Windows where each input predicts reflex size better than each control (one-sided sign test):

| Input | Conditioning days, shuffled | Conditioning days, same clock time | R2 (shuffled) | All days, shuffled | All days, same clock time | R2 (shuffled) |
|---|---|---|---|---|---|---|
| 1 s before, spectrum | 13 of 13 (p=0.0001) | 12 of 12 (p=0.0002) | 0.0004 (-0.0198) | 21 of 22 (p<0.0001) | 17 of 20 (p=0.001) | -0.0159 (-0.0352) |
| 1 s before, 6 band powers | 13 of 13 (p=0.0001) | 11 of 12 (p=0.003) | 0.0114 (-0.0025) | 19 of 22 (p=0.0004) | 18 of 20 (p=0.0002) | 0.0088 (-0.0036) |
| 1 s before, waveform | 10 of 13 (p=0.05) | 8 of 12 (p=0.19) | -0.0173 (-0.0190) | 10 of 22 (p=0.74) | 12 of 20 (p=0.25) | -0.0359 (-0.0300) |
| 30 ms after stimulus | 13 of 13 (p=0.0001) | 10 of 12 (p=0.02) | 0.0187 (-0.0134) | 21 of 22 (p<0.0001) | 18 of 20 (p=0.0002) | 0.0039 (-0.0247) |

The effects are very small. The spectrum beats both controls in every window, but its R2 is about zero, so it does not predict reflex size better than the window's average. The band powers reach an R2 of 0.011.

## The rat

| | 7c6s, conditioning days (down) | 7c6, all days |
|---|---|---|
| Trials, days | 631,107, 82 | 782,392 of 784,164, 130 |
| Trials and days tested | 65,714, days 21 to 81 | 83,484, days 21 to 129 |
| M and H peaks | 3.4 and 7.6 ms | 3.4 and 7.8 ms |
| Trials passing the M-wave rule | 14.2% | 13.8% |
| `H chg` (corrected) | -38.0%, conditioned | -25.5%, conditioned |
| Plain average reflex, baseline to late conditioning | 138 to 118 uV (-14%) | 138 to 112 uV (-19%) |
| EMG beyond 5000 uV, missing values | 0.00%, 0 | 0.00%, 0 |
| Median pre-stimulus ECoG | 674 uV | 693 uV |
| ECoG samples at the limit of the recording range | not measured separately | 0.018% |
| Cortical drift against sham | 4.8 against 6.7, fails | 10.6 against 6.7, fails |

The log says "Completed 50 days of down-conditioning. Stopped conditioning" on day 81.9. The recording went on in control mode. Days after the entry about broken wires in the neck (day 129.8) are left out of both versions.

## The six EEG channels

This rat has one EMG and six EEG channels. The main channel is the one with the largest average response 7 to 18 ms after the stimulus in the last 10 days before conditioning. The rule was fixed before the recording was opened and does not look at the reflex, at a prediction or at anything after conditioning began. The result of the rat is the result of its main channel. The other channels were run once, with all days only, and are extra:

| Channel | Response, 7 to 18 ms | Ongoing ECoG at selection | Spectrum, shuffled | Spectrum, same clock | Band powers, shuffled | Band powers, same clock |
|---|---|---|---|---|---|---|
| 7c2 | 7.3 uV | 702 uV | 13 of 22 | 15 of 20 | 14 of 22 | 14 of 20 |
| 7c3 | 8.5 uV | 569 uV | 20 of 22 | 17 of 20 | 20 of 22 | 19 of 20 |
| 7c4 | 8.5 uV | 548 uV | 20 of 22 | 15 of 20 | 20 of 22 | 17 of 20 |
| 7c5 | 14.1 uV | 660 uV | 20 of 22 | 17 of 20 | 19 of 22 | 16 of 20 |
| **7c6** (main) | 42.6 uV | 654 uV | 21 of 22 | 17 of 20 | 19 of 22 | 18 of 20 |
| 7c7 | 6.5 uV | 554 uV | 21 of 22 | 16 of 20 | 19 of 22 | 18 of 20 |

The choice was clear: 7c6 responds three times as strongly as the next channel. The spectrum and band powers beat the shuffled control in all channels except 7c2.

## Cautions

- **Few trials pass the M-wave rule** (14.2%), the lowest share so far together with rats 1 and 15.
- **The ECoG is about three times as large** as in the nine rats before (181 to 254 uV). It is stable over the days, and almost no samples are at the limit. Each rat's signal is scaled by its own size before the test.
- **The average EMG** shows only a small early deflection near 0.3 ms, and shoulders on the M-wave (about 1.8 ms) and on the H-reflex (about 6 ms).
- **The six channels are not independent tests.** They come from the same animal, the same trials and the same reflex.
- The standard script's drift plots compare against a sham split. The drift fails that test, so it is not evidence of a cortical change with learning.

## Use of AI

Claude (Anthropic) ran the existing scripts and the checks, looked up the lab's log notes and drafted this report. Tarun Senthil viewed the average EMG plots of both versions and judged them usable. No analysis setting or model was changed.
