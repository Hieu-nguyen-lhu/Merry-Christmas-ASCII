from art import *
from music import seconds
from display import Display
import imageio_ffmpeg as ff,subprocess as sp
from PIL import Image
F=ff.get_ffmpeg_exe()
titles=['','Dai-Sanh-Co-Tich','Lang-Giang-Sinh','Dem-Cuc-Quang','Qua-Cau-Tuyet']
def smooth(x):
 k=max(0,min(1,x));return k*k*(3-2*k)
def ease(t,a,b):return smooth((t-a)/(b-a))
def pt(x,y):return round(x),round(y)
def stroke(b,x,y,X,Y,c,w=3):cv.line(b,pt(x,y),pt(X,Y),c,w,cv.LINE_AA)
def starburst(b,x,y,r,c):
 for dx,dy in [(r,0),(0,1.38*r),(.41*r,.41*r),(.41*r,-.41*r)]:stroke(b,x-dx,y-dy,x+dx,y+dy,c,3)
def flake(b,x,y,r,c):
 for i in range(6):
  u=i*pi/3
  stroke(b,x,y,x+r*cos(u),y+r*sin(u),c,3)
  for j in [-1,1]:
   a=x+.62*r*cos(u);d=y+.62*r*sin(u)
   stroke(b,a,d,a+.31*r*cos(u+j),d+.31*r*sin(u+j),c,2)
Y,X=np.mgrid[:256,:144].astype('f')*5
wy,wx=np.mgrid[:201,:720].astype('f')
def init(n):
 global N,stages,lights,stars,storm,rr,base
 N=n;stages,lights=design(n);rr=random.Random(349+n)
 stars=[(rr.randrange(720),rr.randrange(60,688),rr.random()*6.28) for i in range(150)]
 storm=[(rr.randrange(720),rr.randrange(1280),rr.uniform(26,102),rr.uniform(.4,1.4)) for i in range(225)]
 base=np.zeros((H,W,3),np.uint8)
 if n==1:
  for x in range(0,720,32):
   stroke(base,x,320,x,1030,(46,13,11),16)
 else:
  for y in range(1230):base[y]=[int(k*(.15+.78*exp(-((y-714)/310)**2))) for k in [(10,24,55),(23,13,68),(26,18,61)][n-2]]
def glow(b,x,y,r,c,k=1):
 if k<=0:return
 a=max(0,int(x-r));z=min(W,int(x+r)+1);d=max(0,int(y-r));f=min(H,int(y+r)+1)
 if z<=a or f<=d:return
 h=max(1,int(r/5));u=np.linspace(-1,1,2*h+1,dtype='f')
 m=np.exp(-4*(u[:,None]**2+u**2))
 patch=cv.resize((m[:,:,None]*np.array(c)*k).clip(0,255).astype('B'),(2*r+1,2*r+1))
 i=d-int(y)+r;j=a-int(x)+r
 b[d:f,a:z]=cv.add(b[d:f,a:z],patch[i:i+f-d,j:j+z-a])
def layer(t):
 # Individual formations are lit in a different sequence in each setting.
 ends={1:[.65,1.4,3.5,5.2,7.6,11.6]+[12.1+i*.54 for i in range(10)],2:[.44,1,3.65,5.2,6.6,8,11.3,12.3,13.3],3:[.3,1,2.4,4.5,10,12],4:[.3,.6,1.2,1.7,2.5,3.4,4.2,8.4,9.3,10.2]}[N]
 i=min(len(ends)-1,sum(t>=x for x in ends));t0=ends[i-1] if i else 0
 src=stages[i][2];before=stages[i-1][2] if i else base
 f=ease(t,t0,ends[i]);cnt=stages[i][3]
 if f>=1:b=src.copy()
 else:
  if (N,i) in [(1,5),(2,6),(3,4),(4,7)]:
   threshold=1044-717*f
   m=np.clip((Y-threshold+31*sin(3*t)+16*np.sin(X*.031+t*4))/62,0,1)
   if N==2 or N==4:m=np.clip((Y-1050+f*741+22*np.cos(X*.04))/84,0,1)
  elif (N,i)==(1,4):m=np.clip((f*367+284-Y)/94,0,1)
  else:m=np.full_like(Y,f)
  M=cv.resize(m,(W,H))
  b=cv.blendLinear(src,before,M,1-M)
 mask=cv.inRange(b,(0,0,0),(1,1,1))
 cv.copyTo(base,mask,b)
 prev=stages[i-1][3] if i else 0
 for j,(x,y,c) in enumerate(lights[:cnt]):
  if x>=W or (j>=prev and (f<.18 or b[y,x].max()<96)):continue
  q=(.5+.5*sin(t*3.18+j*6.12+x*.031))**2
  cv.circle(b,(x,y),round(4+4*q),c,-1,cv.LINE_AA)
  if q>.83 and j%3==0:starburst(b,x,y,11*q,cream)
 return b
def snowfall(b,t,indoor=False):
 for i,(x,y,v,s) in enumerate(storm):
  xx=int((x+sin(t*.8+y)*22+v*t*.18)%720);yy=int((y+t*v)%1280)
  if indoor and (yy>677 or yy<350 or b[yy,xx,2]!=86):continue
  if not indoor and (yy<360 or yy>1152):continue
  if i%28==0 and not indoor:flake(b,xx,yy,10*s,ice)
  else:cv.circle(b,(xx,yy),round(1.7*s+v*.016),ice,-1,cv.LINE_AA)
def interior(b,t):
 snowfall(b,t,True)
 # Velvet drapes part, uncovering the hall.
 k=1-ease(t,0,3.8)
 for side in [-1,1]:
  for j in range(22):
   x=(720 if side==1 else 0)-side*(j/21)*(38+346*k)
   stroke(b,x,316,x*.96+15,1008,(int(81+58*cos(j*1.87)),9,27),max(3,int(25*k)))
  for h in range(3):
   x=360+side*(314-342*k)
   stroke(b,x+h*side*6,317,x+h*side*6,998,gold if h==0 else (132,66,14),4)
 if t>4.2:
  f=ease(t,4.2,6)
  for j in range(52):
   u=(t*(.7+j%8*.048)+j*.61)%1
   x=586+45*sin(j*7)*(1-.53*u)+9*sin(6*t+u*5)
   y=967-f*u*(96+27*sin(j*3+t*5))
   cv.circle(b,pt(x,y),int((17-14*u)*f),(255,round(123+111*(1-u)),28),-1)
  glow(b,588,941,142,cream,f*(.64+.14*sin(8*t)))
  for j in range(17):
   u=(j*.42+t*.45)%1
   cv.circle(b,pt(578+65*sin(20*j+u*4),942-u*f*170),3,gold,-1)
 if t>7.4:
  for j in range(17):
   x=228+16*j;y=399+49*sin(pi*j/16)+7*sin(2*t+j)
   stroke(b,x,y-18,x,y,cream,2);cv.circle(b,pt(x,y),5,ice,-1)
  glow(b,352,406,162,gold,.22+.12*sin(2*t))
 if t>12:
  for j in range(5):
   x=53+j*26;y=1003-j%3*29
   cv.rectangle(b,(x-9,y),(x+10,1037),cream,-1)
   cv.ellipse(b,pt(x+3*sin(t*4+j),y-13),(5,12),0,0,360,gold,-1)
  glow(b,109,991,99,gold,.39+.13*sin(7*t))
 for j in range(78):
  x=50+j*8;y=1086+(j*37)%113
  stroke(b,x,y,x+9,y,(int(78+38*sin(j+t*2)),29,13),3)
def village(b,t):
 snowfall(b,t)
 if N==2:
  for j,(x,y,c) in enumerate([(130,476,gold),(491,379,pink),(607,520,ice)]):
   if t<12+1.44*j:continue
   u=((t-12-1.44*j)/4.8)%1
   if u<.16:
    yy=y+315*(1-u/.16)
    stroke(b,x,yy,x,yy+40,cream,4)
   elif u<.86:
    k=(u-.16)/.7
    for m in range(34):
     p=pi*m/17
     def spark(h):
      r=(1-(1-h)**4)*(103+34*sin(m*41))
      return pt(x+r*sin(p),y+r*cos(p)+124*h*h)
     cv.line(b,spark(max(0,k-.17)),spark(k),tuple(int(q*(1-k)**.66) for q in c),4)
     if k<.68:cv.circle(b,spark(k),3,white,-1)
    glow(b,x,y,101,c,.56*(1-k)**4)
  if 14<t<24:
   x=951-105*(t-14);y=349+26*sin(1.2*t)
   for j in range(3):
    u=x-194+j*58;v=y-10+9*sin(5*t+j)
    cv.ellipse(b,pt(u,v),(22,10),0,0,360,gold,-1)
    cv.circle(b,pt(u-23,v-15),9,cream,-1)
    for h in [-1,1]:
     stroke(b,u-21,v-16,u-21+h*9,v-36,gold,4)
     stroke(b,u+h*11,v,u+h*18+10*sin(7*t+h),v+20,cream,5)
    stroke(b,u,v-1,u-21,v-12,gold,7)
   stroke(b,x-182,y,x,y,gold,2)
   cv.ellipse(b,pt(x,y),(39,19),0,0,180,ruby,-1);cv.circle(b,pt(x,y-13),15,ruby,-1);cv.circle(b,pt(x-9,y-14),9,white,-1)
   stroke(b,x-39,y+21,x+42,y+21,gold,5)
   for j in range(28):cv.circle(b,pt(x+46+j*7,y+15*sin(j+t*4)),3,gold,-1)
 for j,(x,y) in enumerate([(115,762),(405,796),(673,732)] if N==2 else [(129,759),(243,798),(584,731)]):
  if t<4.9+j*1.41:continue
  for i in range(8):
   u=(t*.34+i/8)%1
   cv.circle(b,pt(x+15*sin(u*5+t),y-u*108),int(4+8*u),tuple(int(q*(1-u)) for q in (93,114,141)),-1)
 if t>13.4 or (N==4 and t>10):
  for x in [238,649]:glow(b,x,913,79,gold,.46+.07*sin(3*t+x))
def aurora(b,t):
 k=ease(t,1.35,7.25)
 if k:
  curtains=np.zeros((*Y.shape,3),'f')
  for j,c in enumerate([(14,222,160),(113,42,243),(14,159,255)]):
   axis=402+j*38+81*np.sin(X*.009+t*.59+j*.8)+29*np.cos(X*.021+t*.91)
   power=np.exp(-abs(Y-axis)/np.where(Y<axis,73,14))*(.62+.24*np.cos(X*.046+t)+.14*np.cos(X*.36+t*1.4))
   curtains+=power[:,:,None]*np.array(c)
  curtains*=np.clip((Y-280)/107,0,1)[:,:,None]*k
  sky=cv.resize(curtains[:155].clip(0,255).astype('B'),(W,775))
  mask=cv.inRange(b[:775],(0,0,0),(24,16,70))
  cv.add(b[:775],sky,b[:775],mask)
 for j in range(97):
  u=(t*.21+j*.62)%1
  if t>10+j*.083:
   x=383+(100+211*u)*sin(j*75+u*2)
   cv.circle(b,pt(x,934-590*u),int(4*sin(pi*u)),cream,-1)
 reflect=cv.resize(b[381:942][::-1],(W,201),interpolation=cv.INTER_AREA)
 r=cv.remap(reflect,wx+5*np.sin(wy*.33+t*3)+3*np.cos(wy*.8+t*4),wy+2*np.sin(wx*.06+t*2+wy*.1),cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
 b[991:1192]=cv.addWeighted(b[991:1192],.34,r,.72,0)
 for j in range(63):
  x=354+255*sin(j*22.31)+11*sin(t*1.85+j);y=1000+(j*37)%176
  stroke(b,x,y,x+17+11*sin(j+t*3),y,(41,103,140),2)
 snowfall(b,t)
def sphere(b,t):
 k=ease(t,11,21.2)
 if not k:return b
 r=round(716-408*k);cx=347;cy=698
 side=cv.copyMakeBorder(b,0,0,200,200,cv.BORDER_REFLECT)
 m=cv.getRotationMatrix2D((560,751),0,1.21-.56*k)
 m[:,2]+=np.array([cx-560,cy-751])
 g=cv.warpAffine(side,m,(720,1280))
 outer=np.zeros_like(g)
 for j in range(37):
  x=(j*83+24)%720;y=(j*321)%1178
  cv.circle(outer,(x,y),int(4+2*sin(t+j)),(78,53,36),-1)
 mask=np.zeros((1280,720),'B');cv.circle(mask,(cx,cy),r,255,-1)
 cv.copyTo(g,mask,outer)
 for d,c,w in [(0,ice,6),(-10,(38,91,158),5),(-23,(20,45,82),5)]:
  cv.circle(outer,(cx,cy),r+d,c,w,cv.LINE_AA)
 for a,h in [(192,242),(295,337),(12,43)]:
  cv.ellipse(outer,(cx,cy),(r-38,r-38),0,a,h,ice,6)
 for j in range(25):
  u=j*pi/12.5+t*.104
  starburst(outer,cx+r*cos(u),cy+r*sin(u),4+16*max(0,sin(t*2.8+j))**10,cream)
 y=cy+r-60
 for i in range(12):
  cv.ellipse(outer,(cx,y+i*10),(224+i*4,44),0,0,360,[gold,(118,36,30),(135,46,23),(70,13,28)][i%4],-1)
 cv.ellipse(outer,(cx,y),(221,40),0,0,360,cream,7)
 for j in range(13):cv.circle(outer,(cx-204+j*34,y+98),7,cream,-1)
 for j in [-1,0,1]:flake(outer,cx+j*57,y+53,22,cream)
 return outer
def image(t):
 b=layer(t)
 if N!=1:
  for x,y,u in stars:
   if b[y,x,2]<71 and y>318:cv.circle(b,(x,y),round(2+1.7*sin(t*1.54+u)),ice,-1)
 if N==1:interior(b,t)
 elif N==3:aurora(b,t)
 else:village(b,t)
 for i,(x,y,start) in enumerate([(332,510,11.6),(473,548,11.3),(389,551,10),(433,649,8.4)]):
  if i==N-1 and t>start:
   k=ease(t,start,start+.6)*(.65+.33*sin(t*3))
   glow(b,x,y,84,cream,k*.74)
   starburst(b,x,y,31+22*k,white)
 if N==4:b=sphere(b,t)
 else:
  scale=[0,1.096-.075*ease(t,1,19),1.04+.026*cos(t*.24),1.035+.025*sin(.16*t),0][N]
  m=cv.getRotationMatrix2D((348,719),0,scale)
  m[:,2]+=[8*sin(.29*t),5*cos(t*.42)]
  b=cv.warpAffine(b,m,(W,H),borderMode=cv.BORDER_REFLECT)
 # Dark falloff keeps the greeting and app overlays legible.
 b[:436]=cv.multiply(b[:436],fadeTop,dtype=cv.CV_8U)
 b[1010:]=cv.multiply(b[1010:],fadeBottom,dtype=cv.CV_8U)
 off=[0,15.8,16.35,17.6,20.9][N]
 # A changing canopy above the horizon gives way to the calligraphy
 release=ease(t,off-2,off+.25)
 for i in range(76):
  x=int(12+(i*251+12*sin(t+i))%694);y=int(36+(i*183+14*cos(t*.5+i))%280)
  if release<.95 or x<60 or x>636:
   starburst(b,x,y,(2+9*max(0,cos(i*22+t*1.76))**9)*(1-.78*release),cream if N==1 else ice)
 if N==1:
  for i in range(11):
   x=36+64*i;y=int((132+101*sin(i*2.6)**2)*(1-release)+37)
   u=x+11*sin(t*1.41+i)
   stroke(b,x,0,u,y,(142,100,43),2)
   if i%2:flake(b,u,y,24+4*sin(t+i),gold)
   else:
    cv.circle(b,pt(u,y),17,ruby,-1)
    stroke(b,u-15,y,u+15,y,cream,4)
 elif release<1:
  if N==2:
   for i in range(3):
    f=((t*.26+i*.32)%1)
    x=int(739-824*f);y=100+i*41+112*f
    if .08<f<.94:
     stroke(b,x,y,x+69,y-12,(122,143,181),3);starburst(b,x,y,10,cream)
  elif N==3:
   for j in range(8):
    x=j*91+34;y=185+54*sin(t*.65+j)
    starburst(b,x,y,14+4*sin(.72*t+j),ice)
  else:
   for j in range(5):
    x=83+j*138+17*sin(t+j);y=98+120*sin(.4*t+j)**2
    flake(b,x,y,(1-release)*(21+9*sin(.7*t+j)),ice)
 if t>off:
  for j in range(27):
   u=(t*.36+j*.618)%1
   x=67+(j*193)%562;y=113+(j*127)%269-45*u
   if (t-off)>.005*x:starburst(b,x,y,11*max(0,sin(u*pi))**8,cream)
 return b
def grad(v):return np.broadcast_to(v.astype('f')[:,None,None],(len(v),720,3)).copy()
fadeTop=grad(np.interp(np.arange(436),[0,257,319,404,436],[0,.04,.22,.95,1]))
fadeBottom=grad(np.interp(np.arange(270),[0,108,210,269],[1,.58,.08,0]))
def render(d,t):
 off=[0,15.8,16.35,17.6,20.9][N];alpha=ease(t,0,.74)*(1-ease(t,seconds[N]-1.41,seconds[N]))
 return d.draw(image(t),t,(t-off)*.47,alpha,[(1,.8,.36),(1,.77,.33),(1,.79,.44),(.58,1,.91),(1,.82,.49)][N])
if __name__=='__main__':
 d=Display()
 if len(sys.argv)==1:
  rows=[]
  for n in range(1,5):
   init(n);row=[]
   for t in [6.3,14.8,seconds[n]-3.55]:
    f=Image.frombytes('RGB',(1080,1920),render(d,t))
    if t>21:f.save(f'end{n}.png')
    row.append(np.asarray(f.resize((226,402))))
   rows.append(np.vstack(row))
  Image.fromarray(np.hstack(rows)).save('board.jpg',quality=96)
 else:
  for n in map(int,sys.argv[1:]):
   init(n)
   p=sp.Popen([F,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','60','-i','-','-i',f'music{n}.wav','-c:v','libx264','-threads','5','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','224k','-movflags','+faststart',f'../../Noel-ASCII-{n}-{titles[n]}.mp4'],stdin=sp.PIPE)
   for i in range(60*seconds[n]):
    p.stdin.write(render(d,i/60))
    if i%300==0:print(n,i,flush=True)
   p.stdin.close();assert not p.wait();print(n,'done',flush=True)
