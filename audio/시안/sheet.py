import sys, subprocess, numpy as np, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"]="Malgun Gothic"
names=sys.argv[1:-1]; out=sys.argv[-1]
lab=["1 지금","2 건조","3 넓게","4 낮게","5 거칠게","6 먹먹"]
fig,ax=plt.subplots(len(names)*2,6,figsize=(18,3.2*len(names)))
for r,nm in enumerate(names):
    for c in range(6):
        p=f"snd/{nm}_{c+1}.mp3"
        raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-ac","1","-f","s16le","-ar","22050","-"],capture_output=True).stdout
        x=np.frombuffer(raw,np.int16)/32767
        a=ax[2*r,c]; a.plot(np.arange(len(x))/22050,x,lw=.4); a.set_ylim(-1,1); a.set_title(f"{nm} {lab[c]}  {len(x)/22050:.2f}s rms {20*np.log10(np.sqrt((x**2).mean())+1e-9):.0f}dB",fontsize=8)
        ax[2*r+1,c].specgram(x,NFFT=512,Fs=22050,noverlap=384,cmap="magma",vmin=-120); ax[2*r+1,c].set_ylim(0,11000)
plt.tight_layout(); plt.savefig(out,dpi=60)
