import numpy as np,soundfile as sf,subprocess,sys
sys.path.insert(0,'/home/user/w2'); from plan import timeline,B0,BT
subprocess.run(['ffmpeg','-v','error','-y','-i','/home/user/w2/m2.mp3','-ar','48000','-ac','2','/home/user/w2/m2_48.wav'],check=True)
x,sr=sf.read('/home/user/w2/m2_48.wav'); T=timeline(); TEND=T[-1][4]
N=int(TEND*sr)+sr; out=np.zeros((N,2)); out[:len(x)]=x
rng=np.random.default_rng(3)
def impact(g):
    tt=np.arange(int(1.6*sr))/sr; f=38+70*np.exp(-tt*7); s=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-tt*2.2)
    nz=np.convolve(rng.standard_normal(len(tt)),np.ones(60)/60,'same')*np.exp(-tt*5)*0.6
    return (s+nz)*g
hits=[t0 for k,s,a,t0,t1,f in T if k in('card','end') and t0>=B0 and not s.startswith('THANK')]
for h in hits:
    i=int(h*sr); im=impact(0.28 if h<T[-1][3] else 0.45); out[i:i+len(im)]+=im[:N-i,None]
# end card: gentle swell under logo (music fades ~54)
pk=np.max(np.abs(out)); out=out/pk*0.95 if pk>0.95 else out
sf.write('/home/user/w2/audio.wav',out[:int((TEND+0.05)*sr)],sr)
print('hits',len(hits))
