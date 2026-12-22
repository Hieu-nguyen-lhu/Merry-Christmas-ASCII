import numpy as np,wave
from scipy.signal import butter,sosfilt
R=44100
for n in range(1,5):
 rng=np.random.default_rng(n)
 with wave.open(f'music{n}.wav') as w:music=np.frombuffer(w.readframes(w.getnframes()),'h').reshape(-1,2)/32768
 fx=music*0
 def put(t,y,p=0):
  if t<=4.8:t/=.6
  elif t<8:t=8+((.36+.2*(t-4.8))**.5-.6)*10
  else:t+=4
  i=round(t*R);l=min(len(y),len(fx)-i)
  if l>0:fx[i:i+l]+=y[:l,None]*[1-p,1+p]
 def tone(t,hz,d,v,p=0):
  x=np.arange(round(d*R))/R
  a=x*hz*2*np.pi
  put(t,(np.sin(a)+.29*np.sin(2.01*a)+.16*np.sin(3.98*a))*np.exp(-6*x/d)*np.minimum(1,x*285)*v,p)
 def whoosh(t,d,v,p=0,lo=320,hi=2360):
  x=np.arange(round(d*R))/R
  y=sosfilt(butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(x)))
  put(t,y/y.std()*np.sin(x*np.pi/d)**2*v,p)
 def knock(t,p):
  x=np.arange(12000)/R
  put(t,.16*np.sin(2*np.pi*(88*x+1.48*(1-np.exp(-36*x))))*np.exp(-23*x),p)
  whoosh(t,.065,.034,p,912,4576)
 notes=[523,659,784,1047,1319,1568,2093]
 if n==1:
  whoosh(.06,2.1,.026)
  for i in range(9):tone(4.5+.1*i,notes[i%7],.73,.039,-.45+.1*i)
  whoosh(4.12,.83,.041,.45,93,1050)
  for i in range(10):
   t=12.42+i*.395;knock(t,(i-5)*.095);tone(t+.09,notes[i%4],.49,.041)
 elif n in [2,4]:
  whoosh(.1,2.75,.029)
  for i in range(3 if n==2 else 4):knock(3.28+1.54*i if n==2 else 4.26+1.12*i,(i-1)*.24)
  for t in [13.8,14.98]:tone(t,392,3.6,.103);tone(t,784,2.05,.063)
  if n==2:
   for i in range(8):
    t=15.77+(i%3)*1.42+(i//3)*4.8
    whoosh(t-.5,.57,.021);knock(t,0);whoosh(t,.81,.045,0,50,360)
    for j in range(12):whoosh(t+.075*j,.036,.029,(j-6)*.08,1730,8500)
  else:
   for j in range(15):tone(17.53+j*.154,notes[j%7],1,.034,.43*np.sin(j))
   whoosh(20.91,1.83,.041);knock(21.18,.03)
 else:
  whoosh(.16,1.96,.044,-.25);tone(2.05,988,2.26,.076)
  for i in range(18):
   x=np.arange(10000)/R
   put(4.51+i*.334,.066*np.sin(6.283*(x*notes[i%4]+x*x*1645))*np.exp(-24*x),(i-9)*.048)
 for i in range(7):tone([0,11.46,11.16,9.86,11.86][n]+.054*i,notes[i],1.29,.048)
 for i in range(16):tone([0,15.98,16.53,17.78,21.08][n]+.215*i,notes[i%7],.71,.024,(i%8-4)*.101)
 for j in range(10):tone(len(music)/R-7.19+j*.19,notes[(j*2)%7]*1.5,.82,.018,.4*np.sin(j))
 mixed=music*.92+fx
 with wave.open(f'mix{n}.wav','wb') as w:
  w.setparams((2,2,R,0,'NONE',''));w.writeframes((np.tanh(mixed*1.11)*30200).astype('h').tobytes())
