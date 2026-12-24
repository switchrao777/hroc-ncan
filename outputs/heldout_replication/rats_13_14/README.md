# Rats 13 and 14: a test on animals the model never saw

The encoders were trained on rats 9, 10, 11, 3 and 4 and stay frozen here. The rules are in `agents/heldout_replication.py`.

Time windows where the model's summary of the cortical spectrum, in the second before the stimulus, predicts reflex size better than each control:

| Rat | Shuffled reflexes | Reflexes from the same time on other days |
|---|---|---|
| 13 | 16 of 17 | 15 of 17 |
| 14 | 18 of 22 | 16 of 21 |

The second control is the stricter one. The effect before the stimulus is very small: the best R2 is 0.02 in rat 13 and 0.004 in rat 14, both from the six frequency bands. The raw waveform before the stimulus does no better than shuffled reflexes.

`H chg` in `final/summary.txt` is measured after the effects of the stimulus and background activity are subtracted, so it can pass -100%. The plain average reflex fell 20% in rat 13 and 42% in rat 14 from baseline to late conditioning.
