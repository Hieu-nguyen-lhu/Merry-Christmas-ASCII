from pathlib import Path
import imageio_ffmpeg as ff,subprocess as sp,cv2 as cv
from music import seconds
F=ff.get_ffmpeg_exe()
args=[];f=''
for i in range(4):
 n=i+1
 args+=['-threads','2','-i',str(next(Path('../..').glob(f'Merry-Christmas-{n}-*.mp4')))]
 start=[19.48,20.05,21.30,24.60][i]
 f+=f'[{i}:v]scale=540:960:flags=lanczos,split=3[a{i}][b{i}][c{i}];[a{i}]trim=0:5,setpts=PTS-STARTPTS[op{i}];[b{i}]trim={start}:{start+5.6},setpts=PTS-STARTPTS[msg{i}];[c{i}]trim=start={seconds[n]-4},setpts=PTS-STARTPTS[end{i}];[op{i}][msg{i}][end{i}]concat=n=3:v=1:a=0[out{i}];'
f+='[out0][out1][out2][out3]xstack=inputs=4:layout=0_0|540_0|0_960|540_960[v]'
sp.run([F,'-v','error','-y',*args,'-filter_complex',f,'-map','[v]','-map','0:a','-af','afade=t=out:st=13.3:d=1.3','-t','14.6','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','Xem-nhanh.mp4'],check=True)
v=cv.VideoCapture('Xem-nhanh.mp4')
print(v.get(7),v.get(5));assert int(v.get(7))==876
sp.run([F,'-v','error','-xerror','-i','Xem-nhanh.mp4','-f','null','-'],check=True)
