import numpy as np, cv2 as cv,moderngl as gl
from PIL import Image,ImageDraw,ImageFont
def font(name,size):return ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttf',size)
def lettering():
 im=Image.new('L',(1440,2560));d=ImageDraw.Draw(im)
 for y,label,size in [(346,'Giáng Sinh',233),(558,'Vui Ve nha',185)]:
  f=font('SCRIPTBL',size)
  x=int(667-d.textlength(label,font=f)/2)
  d.text((x,y),label,anchor='lm',font=f,fill=255,stroke_width=3)
  if y==558:
   X=int(x+d.textlength('Vui V',font=f)+41)
   d.text((X,y-67),'?',anchor='mm',font=font('timesbi',84),fill=255,stroke_width=1)
   d.rectangle((X-23,y-47,X+26,y-33),fill=0)
 for x,direction in [(199,1),(1187,-1)]:
  d.line([(x+direction*i,739-14*np.sin(i/73)) for i in range(425)],fill=230,width=6)
  for j in range(3):
   u=x+direction*34*j;d.ellipse((u-8,728,u+8,744),fill=255)
 d.polygon([(692,680),(702,715),(749,730),(705,742),(692,781),(678,742),(638,730),(678,718)],fill=255)
 im.save('type.png')
 return np.asarray(im.resize((180,192),Image.Resampling.LANCZOS)).copy()
class Display:
 def __init__(self):
  c=gl.create_standalone_context();self.c=c
  self.fb=c.simple_framebuffer((1080,1920));self.fb.use()
  self.p=c.program(vertex_shader="""#version 330
  void main(){gl_Position=vec4(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1,0,1);}""",fragment_shader="""#version 330
  uniform sampler2D picture,halo,atlas,greeting,shine;
  uniform float time,alpha,reveal;
  uniform vec3 tint;
  out vec4 result;
  float mark(vec2 p,vec2 stepSize,float k){
   vec2 q=fract(p/stepSize);
   return texture(atlas,vec2((floor(clamp(k,0.,.999)*16.)+q.x)/16.,q.y)).r;
  }
  void main(){
   vec2 p=gl_FragCoord.xy,uv=p/vec2(1080,1920);
   vec2 cell=floor(p/vec2(8,12));
   vec3 col=texelFetch(picture,ivec2(cell),0).rgb;
   float lum=max(col.r,max(col.g,col.b));
   float k=pow(lum,.65);
   float glyph=mark(p,vec2(8,12),k);
   vec3 aura=texture(halo,uv).rgb;
   vec3 color=col*(glyph*1.89+.045)+aura*.31;
   if(uv.y<.324){
    vec2 ij=floor(p/vec2(6,10));
    float v=texelFetch(greeting,ivec2(ij),0).r;
    float g=texture(shine,uv).r;
    float progress=uv.x+.027*sin(ij.y*.52)+.81*smoothstep(.174,.191,uv.y);
    float w=1.-smoothstep(reveal-.046,reveal,progress);
    float glint=pow(max(0.,cos(uv.x*7.-time*2.16+uv.y*2.)),16.);
    float shimmer=.92+.08*sin(ij.x*5.+time*4.+ij.y*9.);
    float a=mark(p,vec2(6,10),v*.81+.14*fract(ij.x*.876+ij.y*.148));
    vec3 ink=mix(tint,vec3(1,.99,.88),glint*.72+uv.y*.38);
    color=color*(1.-w*.72*g)+w*ink*(a*v*1.81*shimmer+.19*v+g*(.46+.35*glint));
   }
   result=vec4(color*alpha,1);
  }""")
  self.va=c.vertex_array(self.p,[])
  self.tex=[]
  atlas=Image.new('L',(16*12,18));d=ImageDraw.Draw(atlas)
  for j,ch in enumerate(" .,:;-+=ix*%8#@M"):
   d.text((j*12+6,8),ch,anchor='mm',font=font('consolab',18),fill=255)
  typ=lettering()
  for i,(name,sz,n,data) in enumerate([('picture',(135,160),3,None),('halo',(135,160),3,None),('atlas',atlas.size,1,atlas.tobytes()),('greeting',(180,192),1,typ),('shine',(180,192),1,cv.GaussianBlur(typ,(11,9),2))]):
   b=c.texture(sz,n,data);b.repeat_x=b.repeat_y=False;b.use(i);self.p[name].value=i;self.tex.append(b)
 def draw(self,raw,t,rev,alpha,tint):
  rgb=cv.resize(raw,(135,160),interpolation=cv.INTER_AREA)
  self.tex[0].write(rgb);self.tex[1].write(cv.GaussianBlur(rgb,(7,7),1.62))
  for n,val in [('time',t),('reveal',rev),('alpha',alpha),('tint',tint)]:self.p[n].value=val
  self.va.render(vertices=3)
  return self.fb.read(components=3)


