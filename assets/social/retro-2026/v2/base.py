import subprocess,sys
sys.path.insert(0,'/home/user/w2'); from plan import timeline
T=timeline(); outs=[]
def dims(f): return tuple(map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f]).decode().split(',')))
for i,(k,s,a,t0,t1,fade) in enumerate(T):
    n=round(t1*30)-round(t0*30); d=n/30; o=f'/home/user/w2/seg/{i:02d}.mp4'; outs.append(o)
    if k!='clip':
        cmd=['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c=0x0c0d0f:s=1920x1080:r=30','-frames:v',str(n),'-c:v','libx264','-crf','14','-pix_fmt','yuv420p',o]
    else:
        w,h=dims(s)
        if abs(w/h-16/9)<0.02: pre='fps=30,scale=1920:1080:flags=lanczos'
        else: pre=('fps=30,split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:2,eq=brightness=-0.3[bg];'
                   '[b]scale=-2:1080:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0')
        z0,z1=(1.22,1.30) if i%2==0 else (1.30,1.22)
        vf=pre+f",scale=3840:2160:flags=lanczos,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,setsar=1"
        if fade: vf+=f",fade=t=in:st=0:d=0.35,fade=t=out:st={d-0.35:.3f}:d=0.35"
        cmd=['ffmpeg','-v','error','-y','-ss',str(a),'-i',s,'-filter_complex',vf,'-an','-frames:v',str(n),'-c:v','libx264','-crf','14','-pix_fmt','yuv420p',o]
    subprocess.run(cmd,check=True)
    got=int(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',o]).decode())
    if got!=n: print('WARN',i,got,n)
open('/home/user/w2/seg/list.txt','w').write(''.join(f"file '{o}'\n" for o in outs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/home/user/w2/seg/list.txt','-c','copy','/home/user/w2/base.mp4'],check=True)
print('done')
