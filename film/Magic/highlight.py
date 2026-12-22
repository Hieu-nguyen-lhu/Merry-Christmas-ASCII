from pathlib import Path
import imageio_ffmpeg as ff,subprocess as sp,cv2 as cv
f=ff.get_ffmpeg_exe()
inputs=[]
filters=''
for i,(n,t) in enumerate([(1,11.5),(2,14.9),(3,6.3),(4,18.2)]):
 p=next(Path('../..').glob(f'Noel-Magic-{n}-*.mp4'))
 inputs+=['-ss',str(t),'-t','4','-threads','2','-i',str(p)]
 filters+=f'[{i}:v]setpts=PTS-STARTPTS,scale=720:1280,fade=in:st=0:d=0.08,fade=out:st=3.88:d=0.12[v{i}];[{i}:a]asetpts=PTS-STARTPTS,afade=in:st=0:d=0.1,afade=out:st=3.84:d=0.16[a{i}];'
filters+=''.join(f'[v{i}][a{i}]' for i in range(4))+'concat=n=4:v=1:a=1[v][a]'
p='Chuyen-dong-16s.mp4'
sp.run([f,'-v','error','-y',*inputs,'-filter_complex',filters,'-map','[v]','-map','[a]','-c:v','libx264','-crf','16','-preset','veryfast','-c:a','aac','-b:a','192k','-movflags','faststart',p],check=True)
sp.run([f,'-v','error','-xerror','-i',p,'-f','null','-'],check=True)
v=cv.VideoCapture(p)
print('Preview frames',v.get(7),v.get(5))
