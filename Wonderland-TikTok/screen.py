from PIL import Image, ImageDraw, ImageFont
import moderngl as gl, numpy as np, cv2 as cv
from math import *
from pathlib import Path


def font(names, size):
    for name in names:
        for base in [Path("C:/Windows/Fonts"), Path(".")]:
            try:
                return ImageFont.truetype(str(base / name), size)
            except OSError:
                pass
    return ImageFont.load_default(size=size)


class Screen:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        c = self.ctx = gl.create_standalone_context(require=330)
        self.fb = c.simple_framebuffer((w * 2, h * 2))
        self.fb.use()
        p = self.prog = c.program(
            vertex_shader="""#version 330
  void main(){gl_Position=vec4(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1,0,1);}""",
            fragment_shader="""#version 330
  uniform sampler2D art,halo,marks;
  uniform float t,alpha;
  out vec4 result;
  void main(){
   vec2 px=gl_FragCoord.xy;
   vec2 size=vec2(textureSize(art,0));
   vec2 cell=vec2(5,8);
   // Offset alternating baselines and stagger rows. These phases never change in time.
   // Each 30 px strip uses a different stable phase to keep the grid from beating.
   float strip=floor(px.x/30.);
   float yphase=mod(5.*strip+floor(strip/8.)*3.,8.)-3.;
   float row=floor((px.y+yphase)/8.);
   float xphase=mod(floor(52.982*fract(.06711*row+.005837*strip)*5.),5.)-2.;
   vec2 coord=(px+vec2(xphase,yphase))/cell;
   vec2 id=clamp(floor(coord),vec2(0),size-1.);
   vec2 uv=px/(size*cell);
   vec3 a=texelFetch(art,ivec2(id),0).rgb;
   float l=max(max(a.r,a.g),a.b);
   float seed=fract(dot(id,vec2(.618,.75488)));
   float level=clamp(pow(l,.74)*14.7+1.2*seed-.5,0.,15.);
   float ch=floor(level);
   vec2 sub=fract(coord);
   float phase=fract(52.982*fract(dot(id,vec2(.06711056,.00583715))));
   sub.y+= (phase-.5)*.28;
   float inside=step(0.,sub.y)*(1.-step(1.,sub.y));
   sub.y=clamp(sub.y,.021,.979);
   float mark=texture(marks,vec2((ch+sub.x)/16.,sub.y)).r;
   float nextMark=texture(marks,vec2((min(ch+1.,15.)+sub.x)/16.,sub.y)).r;
   mark=inside*mix(mark,nextMark,smoothstep(.16,.84,fract(level)));
   vec3 b=texture(halo,uv).rgb;
   vec3 light=texture(art,uv).rgb;
   vec3 col=a*(mark*1.44+.082)+.127*light+b*(.32+.25*b);
   vec2 q=uv*2.-1.;
   result=vec4(col*alpha*(1.-.145*dot(q,q)),1.);
  }""",
        )
        self.va = c.vertex_array(p, [])
        m = Image.new("L", (16 * 18, 24))
        d = ImageDraw.Draw(m)
        for i, ch in enumerate(" .:;-+ix=*o%X#@M"):
            d.text(
                (i * 18 + 9, 11),
                ch,
                font=font(["consolab.ttf", "DejaVuSansMono-Bold.ttf"], 23),
                fill=255,
                anchor="mm",
            )
        # Low-pass the glyphs before sampling them into five by eight output cells.
        m = Image.fromarray(cv.GaussianBlur(np.asarray(m), (9, 9), 1.22))
        self.tex = []
        for i, (name, size, n, data) in enumerate(
            [
                ("art", (w * 2 // 5, h // 4), 3, None),
                ("halo", (w * 2 // 5, h // 4), 3, None),
                ("marks", m.size, 1, m.tobytes()),
            ]
        ):
            tex = c.texture(size, n, data)
            tex.repeat_x = tex.repeat_y = False
            tex.use(i)
            p[name].value = i
            self.tex.append(tex)

    def draw(self, b, a):
        pic = cv.resize(b, self.tex[0].size, interpolation=cv.INTER_AREA)
        self.tex[0].write(pic)
        self.tex[1].write(cv.GaussianBlur(pic, (11, 9), 2.3))
        self.prog["alpha"].value = a
        self.va.render(vertices=3)
        return self.fb.read(components=3)


class Message:
    def __init__(self, w, h, n):
        self.w = w
        self.h = h
        self.n = n
        wide = w > h
        self.cx = int(w * (0.182 if wide else 0.485))
        self.cy = int(h * (0.35 if wide else 0.131))
        if n == 1 and wide:
            self.cy = 89
        self.masks = []
        for j, word in enumerate(["Merry", "Christmas"]):
            s = 200
            f = font(["SCRIPTBL.ttf", "DejaVuSerif-Bold.ttf"], s)
            f = font(
                ["SCRIPTBL.ttf", "DejaVuSerif-Bold.ttf"],
                int(
                    s
                    * (w * (0.312 if wide else 0.785))
                    * (0.67 if j == 0 else 1)
                    / f.getlength(word)
                ),
            )
            m = Image.new("L", (700, 300))
            d = ImageDraw.Draw(m)
            d.text((350, 150), word, font=f, anchor="mm", fill=255, stroke_width=1)
            m = m.crop(m.getbbox())
            self.masks.append(np.array(m))
        a, b = np.mgrid[:h, :w]
        self.shade = np.uint8(
            255
            - 200
            * np.exp(
                -(((a - self.cy) / (90 if wide else 124)) ** 4)
                - ((b - self.cx) / (171 if wide else 235)) ** 6
            )
        )
        self.color = np.array(
            [(255, 197, 99), (152, 226, 255), (255, 184, 97), (255, 190, 126)][n - 1]
        )

    def paint(self, b, t, spark):
        if t < 11:
            return
        if t < 13:
            shade = cv.addWeighted(
                self.shade, (t - 11) / 2, self.shade, 0, 255 * (13 - t) / 2
            )
        else:
            shade = self.shade
        cv.multiply(b, cv.cvtColor(shade, cv.COLOR_GRAY2RGB), b, scale=1 / 255)
        for j, m in enumerate(self.masks):
            h, w = m.shape
            y0 = self.cy + (6 if j else -h - 9)
            position = y0 + 4 * sin(t * 1.7 - j)
            y = floor(position)
            m = cv.warpAffine(
                m, np.float32([[1, 0, 0], [0, 1, position - y]]), (w, h + 1)
            )
            h += 1
            x = self.cx - w // 2
            u = np.arange(w)
            front = (t - 11.5 - 1.75 * j) * w / (1.88 + j * 0.65)
            z = np.clip((front - u + 18) / 35, 0, 1)
            glint = np.maximum(0, np.cos(u * 0.014 - t * 2.7 + j)) ** 14
            ink = self.color + (255 - self.color) * (0.18 + 0.82 * glint[:, None])
            ink *= z[:, None]
            v = np.uint8((m * 0.00392) * z)
            sub = b[y : y + h, x : x + w]
            aura = cv.GaussianBlur(v, (21, 21), 5)
            sub[:] = cv.add(
                cv.multiply(
                    sub, cv.cvtColor(255 - aura, cv.COLOR_GRAY2RGB), scale=1 / 255
                ),
                np.uint8(m[:, :, None] * (ink / 255)),
            )
            if -20 < front < w + 60:
                for k in range(38):
                    a = (k * 0.618 + t * 1.3) % 1
                    spark(
                        b,
                        x + front - a * 55,
                        y + h * 0.52 + sin(k * 3.41 + t * 6) * h * (0.19 + 0.6 * a),
                        2 + 3 * (1 - a),
                        (255, 247, 185),
                    )
            for k in range(5):
                q = (k * 0.217 + 0.09 * j) * w
                if q < front:
                    spark(
                        b,
                        x + q,
                        y + (h * 0.35 if k % 2 else 0.69 * h),
                        15 * max(0, sin(k * 4.2 + t * 3.4 + j)) ** 12,
                        (255, 255, 245),
                    )
