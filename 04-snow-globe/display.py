import numpy as np, cv2 as cv, moderngl as gl
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import os


def font(name, size):
    title = name == "SCRIPTBL"
    options = [
        os.getenv("TITLE_FONT" if title else "ASCII_FONT"),
        Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts" / (name + ".ttf"),
        name + ".ttf",
    ]
    options += (
        [
            "DejaVuSerif-Bold.ttf",
            "Georgia Bold.ttf",
            "arialbd.ttf",
            "Times New Roman Bold.ttf",
        ]
        if title
        else ["DejaVuSansMono-Bold.ttf", "Menlo.ttc", "courbd.ttf"]
    )
    for option in options:
        if option:
            try:
                return ImageFont.truetype(str(option), size)
            except OSError:
                pass
    return ImageFont.load_default(size=size)


from math import sin, cos, exp, pi


def smooth(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


class Letters:
    def __init__(self):
        self.chars = []
        self.dust = []
        rng = np.random.default_rng(48)
        for j, (y, label, size) in enumerate(
            [(138, "Merry", 136), (288, "Christmas", 128)]
        ):
            f = font("SCRIPTBL", size)
            while f.getlength(label) > 610 and size > 12:
                size -= 1
                f = font("SCRIPTBL", size)
            width = f.getlength(label)
            for i, ch in enumerate(label):
                if ch == " ":
                    continue
                pad = 22
                w = int(f.getlength(ch)) + pad * 2
                im = Image.new("L", (w, 212))
                d = ImageDraw.Draw(im)
                d.text((pad, 107), ch, font=f, anchor="lm", fill=255, stroke_width=2)
                x = 332 - width / 2 + f.getlength(label[:i]) - pad
                glyph = np.array(im)
                delay = 0.26 * i if not j else 1.54 + 0.21 * i
                self.chars.append((glyph, x, y - 107, delay, i, j))
                coords = np.argwhere(glyph[::5, ::4] > 100)
                for yy, xx in coords:
                    self.dust.append(
                        (
                            x + 4 * xx,
                            y - 107 + 5 * yy,
                            rng.uniform(-1, 1),
                            rng.random(),
                            rng.random(),
                            delay,
                        )
                    )
        self.dust = np.array(self.dust).T

    def paint(self, b, t, age, remaining, beat, cold):
        im = np.zeros((436, 720), "B")
        if age < -0.95:
            return im
        for glyph, x, y, delay, i, j in self.chars:
            u = age - delay
            if u < 0:
                continue
            q = 1 - smooth(u / 0.57)
            v = 2.58 * t - i * 0.68 + j * 1.39
            dy = (
                10.6 * sin(v)
                + 4.5 * sin(1.83 * t + j)
                + q * 52
                - 13 * exp(-3.85 * u) * sin(11 * u)
            )
            dx = 3.2 * cos(v * 0.78) + q * (10 if j else -10)
            glint = sin(beat * 2 * pi - i * 0.51)
            scale = 1 + 0.019 * glint - 0.56 * q + 0.17 * exp(-3.8 * u) * sin(12 * u)
            r = cv.getRotationMatrix2D(
                (glyph.shape[1] * 0.5, 107), 3.4 * cos(v) + q * 16 * (-1) ** i, scale
            )
            r[:, 2] += [dx, dy - q * 34]
            tmp = cv.warpAffine(glyph, r, (glyph.shape[1], 212))
            left, top = round(x), round(y)
            target = im[top : top + 212, left : left + glyph.shape[1]]
            cv.max(
                target,
                (
                    tmp * (1 - q) * (smooth((remaining - 1.61 + delay * 0.25) / 1.02))
                ).astype("B"),
                target,
            )
        x, y, wind, r, z, delay = self.dust
        age1 = age - delay
        depart = 2.56 - remaining - 0.25 * delay + 0.28 * r
        if remaining < 2.9:
            active = (depart > 0) & (depart < 1.22)
            h = depart[active]
            px = (
                x[active]
                + wind[active] * (60 * h + 96 * h * h)
                + h * 28 * np.sin(6 * t + z[active] * 6)
            )
            py = y[active] - h * (147 + 156 * r[active])
            intensity = (1 - h / 1.22) ** 0.7
        else:
            active = (age1 > -0.69) & (age1 < 0.33) & (r < 0.29)
            h = 0.33 - age1[active]
            px = x[active] + h * (
                126 * wind[active] + 31 * np.sin(t * 3 + z[active] * 6)
            )
            py = y[active] + h * (130 + wind[active] * 60)
            intensity = np.sin(pi * h / 1.02) ** 0.5
        for xx, yy, g in zip(px, py, intensity):
            if 0 < xx < 720 and 0 < yy < 430:
                cv.circle(
                    b,
                    (round(xx), round(yy)),
                    int(1 + 3 * g),
                    tuple(
                        int(c * g)
                        for c in ((127, 255, 242) if cold else (255, 194, 71))
                    ),
                    -1,
                )
        return im


class Display:
    def __init__(self):
        try:
            c = gl.create_standalone_context(require=330)
        except Exception:
            import sys

            if not sys.platform.startswith("linux"):
                raise
            c = gl.create_standalone_context(require=330, backend="egl")
        self.c = c
        self.fb = c.simple_framebuffer((1080, 1920))
        self.fb.use()
        self.p = c.program(
            vertex_shader="""#version 330
  void main(){gl_Position=vec4(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1,0,1);}""",
            fragment_shader="""#version 330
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
   vec3 sat=max(vec3(0.),col*1.16-.16*dot(col,vec3(.28,.54,.18)));
   float flare=pow(max(0.,cos(uv.x*16.+uv.y*11.-time*2.1)),12.);
   vec3 color=sat*(glyph*1.93+.04)+aura*(.31+.16*flare);
   if(uv.y<.324){
    vec2 ij=floor(p/vec2(6,10));
    float v=texelFetch(greeting,ivec2(ij),0).r;
    float g=texture(shine,uv).r;
    float progress=uv.x+.027*sin(ij.y*.52)+.81*smoothstep(.174,.191,uv.y);
    float w=.93+.07*sin(reveal*6.283);
    float glint=pow(max(0.,cos(uv.x*7.-time*2.16+uv.y*2.)),16.);
    float shimmer=.92+.08*sin(ij.x*5.+time*4.+ij.y*9.);
    float a=mark(p,vec2(6,10),v*.81+.14*fract(ij.x*.876+ij.y*.148));
    vec3 ink=mix(tint,vec3(1,.99,.88),glint*.88+uv.y*.38);
    color=color*(1.-w*.72*g)+w*ink*(a*v*1.81*shimmer+.19*v+g*(.57+.43*glint));
   }
   result=vec4(color*alpha,1);
  }""",
        )
        self.va = c.vertex_array(self.p, [])
        self.tex = []
        atlas = Image.new("L", (16 * 12, 18))
        d = ImageDraw.Draw(atlas)
        for j, ch in enumerate(" .,:;-+=ix*%8#@M"):
            d.text(
                (j * 12 + 6, 8), ch, anchor="mm", font=font("consolab", 18), fill=255
            )
        self.words = Letters()
        typ = np.zeros((192, 180), "B")
        for i, (name, sz, n, data) in enumerate(
            [
                ("picture", (135, 160), 3, None),
                ("halo", (135, 160), 3, None),
                ("atlas", atlas.size, 1, atlas.tobytes()),
                ("greeting", (180, 192), 1, typ),
                ("shine", (180, 192), 1, cv.GaussianBlur(typ, (11, 9), 2)),
            ]
        ):
            b = c.texture(sz, n, data)
            b.repeat_x = b.repeat_y = False
            b.use(i)
            self.p[name].value = i
            self.tex.append(b)

    def draw(self, raw, t, rev, alpha, tint, remaining, beat, cold):
        m = self.words.paint(raw, t, rev, remaining, beat, cold)
        typ = np.zeros((192, 180), "B")
        typ[:66] = cv.resize(m, (180, 66), interpolation=cv.INTER_AREA)
        self.tex[3].write(typ)
        self.tex[4].write(cv.GaussianBlur(typ, (9, 9), 1.75))
        rev = beat
        rgb = cv.resize(raw, (135, 160), interpolation=cv.INTER_AREA)
        self.tex[0].write(rgb)
        self.tex[1].write(cv.GaussianBlur(rgb, (7, 7), 1.62))
        for n, val in [("time", t), ("reveal", rev), ("alpha", alpha), ("tint", tint)]:
            self.p[n].value = val
        self.va.render(vertices=3)
        return self.fb.read(components=3)
