import subprocess,os,json
exec(open('/home/user/work/cuts.py').read())
out=[]
for k,(f,s,d) in enumerate(CUTS):
    o=f'/home/user/work/seg/{k:02d}.mp4'; out.append(o)
    if f is None:
        cmd=['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c=0x0c0d0f:s=1920x1080:r=30:d={d}','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',o]
    else:
        w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f]).decode().split(','))
        if abs(w/h-16/9)<0.02:
            vf='scale=1920:1080:flags=lanczos,setsar=1,fps=30'
        else:
            vf=('split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:2,eq=brightness=-0.25[bg];'
                '[b]scale=-2:1080:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1,fps=30')
        cmd=['ffmpeg','-v','error','-y','-ss',str(s),'-i',f,'-t',str(d),'-filter_complex',vf,'-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-frames:v',str(int(round(d*30))),o]
    subprocess.run(cmd,check=True)
open('/home/user/work/seg/list.txt','w').write(''.join(f"file '{o}'\n" for o in out))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/home/user/work/seg/list.txt','-c','copy','/home/user/work/base.mp4'],check=True)
print(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0','/home/user/work/base.mp4']).decode())
