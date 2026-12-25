"""Does the average cortical trace show a response after the stimulus? Rats 9, 15 and 6.

Prints metrics and saves one figure of averages; never single trials. Rat 6 starts at day 4,
because its ECoG was stored differently and at lower amplification before that (lab log).
The chance level is the size of the same average over 30 ms pieces of the pre-stimulus second.

Usage: python agents/avg_ecog_check.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, zarr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
t=np.arange(150)/5
fig,ax=plt.subplots(1,3,figsize=(13,3.8))
for i,(a,d0) in enumerate((("9",0),("15",0),("6",4))):
    r=zarr.open(f"data/processed/animal{a}.zarr",mode="r"); d=np.asarray(r["day"][:]); k=d>=d0
    e=np.asarray(r["ecog"][:],np.float64)[k]; dd=d[k]; n=len(e)
    W=r["prestim_ecog_wave"]; idx=np.where(k)[0]
    pre=np.zeros(1000);
    for s in range(0,len(d),20000):
        kk=k[s:s+20000]; pre+=(np.asarray(W[s:s+20000],float)[kk]*2.441406).sum(0)
    pre/=n
    base=pre[-100:].mean(); avg=e.mean(0)-base; sem=e.std(0)/np.sqrt(n)
    # chance size: 30 ms chunks of the averaged pre-stimulus signal
    c=pre.reshape(-1)[:990].reshape(33,30); null=np.ptp(c,axis=1)
    odd,even=e[::2].mean(0),e[1::2].mean(0)
    B=dd//5; bl=np.array([e[B==b].mean(0) for b in np.unique(B) if (B==b).sum()>400])
    late=slice(15,150)   # after 3 ms, clear of the artifact
    rb=[np.corrcoef(b[late],np.delete(bl,j,0).mean(0)[late])[0,1] for j,b in enumerate(bl)]
    lp,lm=late.start+np.argmax(avg[late]),late.start+np.argmin(avg[late])
    print(f"rat {a} (days>={d0}) n={n}: at 0ms {avg[0]:.1f} uV; first-3ms p-p {np.ptp(avg[:15]):.1f}; 3-30ms p-p {np.ptp(avg[late]):.1f} (max {avg[lp]:.1f} at {t[lp]:.1f} ms, min {avg[lm]:.1f} at {t[lm]:.1f} ms); SEM {sem.mean():.2f}; pre-stim 30ms-chunk p-p median {np.median(null):.2f} max {null.max():.2f}; odd/even r {np.corrcoef(odd[late],even[late])[0,1]:.3f}; block-vs-rest r median {np.median(rb):.2f} min {min(rb):.2f} ({len(bl)} blocks)")
    lim=1.3*np.abs(avg[late]).max(); ax[i].set_ylim(-lim,lim); ax[i].axvspan(0,3,color="#e2e8f0"); ax[i].plot(t,avg,color="#0d9488"); ax[i].axhline(0,color="#94a3b8",lw=.8); ax[i].set_title(f"Rat {a}: average ECoG (grey: artifact, clipped)"); ax[i].set_xlabel("ms after stimulus"); ax[i].set_ylabel("µV from pre-stimulus mean")
fig.tight_layout(); fig.savefig("outputs/heldout_replication/rats_15_6/avg_ecog.png",dpi=140)
