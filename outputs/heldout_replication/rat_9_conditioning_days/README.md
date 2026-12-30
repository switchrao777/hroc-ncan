# Rat 9 with conditioning days only

The log of rat 9 says "Start HRdown" on day 24 and "Stopped conditioning" 8 days later. The recording went on for 12 more days, and the poster used them. Here they are left out (`agents/conditioning_days.py`): 204,461 of 283,315 trials remain. Encoders and settings are the same.

| Input | All days, above shuffled | Conditioning days only, above shuffled | Above same clock time |
|---|---|---|---|
| 1 s before, spectrum | 7 of 7 | 5 of 5 (p=0.03) | 5 of 5 |
| 1 s before, 6 band powers | 7 of 7 | 5 of 5 (p=0.03) | 5 of 5 |
| 1 s before, waveform | 2 of 7 | 1 of 5 | 1 of 5 |
| 30 ms after stimulus | 7 of 7 | 5 of 5 (p=0.03) | 4 of 5 |

**The relation between cortex and reflex before the stimulus is still there. The change of the reflex is not:** `H chg` is +7.8% at the end of these 8 days, against -98.3% with all days. Most of the decrease was recorded after the log entry. Whether conditioning had really stopped then is a question for the lab.

Rat 9 is one of the five rats that trained the encoders, so this is not an independent test. Five windows are few: 5 of 5 is the smallest p value that they allow.

## Use of AI

Claude (Anthropic) wrote `agents/conditioning_days.py`, ran the scripts and drafted this report. No analysis setting or model was changed.
