import numpy as np, subprocess, wave, os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
SR=48000; DUR=34.5; OFF=10.0
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,np.float32).reshape(-1,2)
m=load(S+'src/mintfilm_music_t1.mp3'); m=m/np.abs(m).max()*.85
N=int(SR*DUR); t=np.arange(N)/SR; src=np.clip(((t+OFF)*SR).astype(int),0,len(m)-1); mus=m[src].copy()
g=np.ones(N); k=t<2.0; g[k]=.55+.45*(t[k]/2.0)**2
k=(t>=19.95)&(t<22.0); g[k]=0
k=(t>=19.85)&(t<19.95); g[k]=(19.95-t[k])/.1
out=mus*g[:,None]
w=wave.open(S+'audio/sfx2.wav'); s=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32767
out[:min(N,len(s))]+=s[:N]*1.0
out=np.tanh(out*1.05)*.95
fo=np.ones(N); k=t>DUR-.8; fo[k]=(DUR-t[k])/.8; fi=np.minimum(1,t/.05); out*=(fo*fi)[:,None]
ww=wave.open(S+'audio/mix2.wav','wb'); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR); ww.writeframes((out*32767).astype(np.int16).tobytes()); ww.close()
print('peak',np.abs(out).max())
