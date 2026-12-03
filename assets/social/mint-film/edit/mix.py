import numpy as np, subprocess, wave
SR=48000; DUR=34.5
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,np.float32).reshape(-1,2)
m=load('mintfilm_music_t4.mp3'); m=m/np.abs(m).max()*.85
N=int(SR*DUR); out=np.zeros((N,2),np.float32)
t=np.arange(N)/SR; src=((t+4.0)*SR).astype(int); src=np.clip(src,0,len(m)-1); mus=m[src]
g=np.ones(N)
g[(t>=20.0)&(t<22.0)]=0
for a,b in ((19.94,20.0),): k=(t>=a)&(t<b); g[k]=(b-t[k])/(b-a)
k=t>=28.0; g[k]=np.clip(1-(t[k]-28.0)/6.2,0,1)**1.6
k=t<4.0; g[k]*=.8
out+=mus*g[:,None]
w=wave.open('sfx.wav'); s=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32767
out[:min(N,len(s))]+=s[:N]*1.1
out=np.tanh(out*1.05)*.95
fo=np.ones(N); k=t>DUR-1.0; fo[k]=(DUR-t[k])/1.0; out*=fo[:,None]
ww=wave.open('mix.wav','wb'); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR); ww.writeframes((out*32767).astype(np.int16).tobytes()); ww.close()
print('peak',np.abs(out).max())
