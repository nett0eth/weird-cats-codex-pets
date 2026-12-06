import numpy as np, subprocess, wave
SR=48000; DUR=37.0; A='/home/user/fear6/audio/'
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',A+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True); x=np.frombuffer(r.stdout,np.float32).reshape(-1,2); return x/np.abs(x).max()
dark=load('dark_7.mp3'); hope=load('hope_0.mp3')
N=int(SR*DUR); t=np.arange(N)/SR; out=np.zeros((N,2),np.float32)
def seg(m,off):
    i=np.clip(((t+off)*SR).astype(int),0,len(m)-1); return m[i]
gd=np.where(t<16.0,1.0,0.0); k=(t>=15.7)&(t<16.0); gd[k]=(16.0-t[k])/.3
gd[t<2.0]*=.7
gh=np.zeros(N); k=t>=17.5; gh[k]=np.clip((t[k]-17.5)/1.5,0,1)*.8; gh[(t>=26.6)&(t<27.0)]=0; gh[t>=27.0]=1.0
k=t>=34.5; gh[k]*=np.clip(1-(t[k]-34.5)/2.5,0,1)**1.5
out+=seg(dark,14.0)*gd[:,None]*.9 + seg(hope,4.5)*gh[:,None]*.9
w=wave.open(A+'sfx.wav'); s=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32767
s=s/np.abs(s).max()*.9; out[:min(N,len(s))]+=s[:N]*.8
out=np.tanh(out*1.1)*.92
fo=np.ones(N); k=t>DUR-.8; fo[k]=(DUR-t[k])/.8; out*=fo[:,None]
ww=wave.open(A+'mix.wav','wb'); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR); ww.writeframes((out*32767).astype(np.int16).tobytes()); ww.close()
print('peak',np.abs(out).max())
