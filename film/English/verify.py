from music import seconds
from pathlib import Path
import subprocess as sp,imageio_ffmpeg as ff,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
import json
F=ff.get_ffmpeg_exe()
panels=[];records=[]
for n in range(1,5):
 p=next(Path('../..').glob(f'Merry-Christmas-{n}-*.mp4'))
 v=cv.VideoCapture(str(p));w,h,r,count=[int(v.get(i)) for i in (3,4,5,7)]
 assert (w,h,r,count)==(1080,1920,60,seconds[n]*60)
 times=[3.1,12.1,18.9,seconds[n]-4.1,seconds[n]-1.89]
 samples=[]
 for t in times:
  v.set(1,int(60*t));ok,a=v.read();assert ok
  samples.append(cv.resize(a,(198,352),interpolation=cv.INTER_AREA))
 v.set(1,int((seconds[n]-4.1)*60));panels.append(cv.resize(v.read()[1],(324,576),interpolation=cv.INTER_AREA))
 cv.imwrite(f'check{n}.jpg',np.hstack(samples))
 v.release()
 raw=sp.check_output([F,'-v','error','-xerror','-i',str(p),'-map','0:v','-f','null','-','-map','0:a','-ac','2','-ar','44100','-f','f32le','pipe:1'])
 original=next(Path('../..').glob(f'Noel-Lumi-{n}-*.mp4'))
 def audio_stream(path):
  return sp.check_output([F,'-v','error','-i',str(path),'-map','0:a','-c:a','copy','-f','adts','-'])
 assert audio_stream(original)==audio_stream(p)
 pcm=np.frombuffer(raw,'f')
 peak=float(np.max(abs(pcm)));rms=float(np.std(pcm));duration=len(pcm)/88200
 assert .01<rms<.5 and peak<1 and abs(duration-seconds[n])<.05
 info=dict(file=p.name,frames=count,width=w,height=h,fps=r,audio_seconds=duration,peak=peak,rms=rms)
 print(info,flush=True);records.append(info)
cv.imwrite('preview.jpg',np.hstack(panels),[cv.IMWRITE_JPEG_QUALITY,97])
Path('verified.json').write_text(json.dumps(records,indent=2))

