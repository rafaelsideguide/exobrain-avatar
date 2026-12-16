import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
random.seed(7)
src = Image.open("/Users/rafaelmiller/work/firecrawl-web/public/rafa.jpeg").convert("RGB").resize((1024,1024), Image.LANCZOS)
# cool blue grade: desaturate a bit, push toward cyan-navy, keep warm face midtones
g = ImageEnhance.Color(src).enhance(0.45)
tint = Image.new("RGB", g.size, (10, 55, 130))
g = Image.blend(g, tint, 0.38)
g = ImageEnhance.Contrast(g).enhance(1.25)
# vignette
vig = Image.new("L", g.size, 0); d = ImageDraw.Draw(vig)
d.ellipse((-60,-60,1084,1084), fill=255); vig = vig.filter(ImageFilter.GaussianBlur(180))
g = Image.composite(g, Image.new("RGB", g.size, (2,6,18)), vig)
W=H=1024
ov = Image.new("RGBA", (W,H), (0,0,0,0)); d = ImageDraw.Draw(ov)
CY=(90,220,255,255); CY2=(140,235,255,200); AM=(255,170,70,230)
def arc(c, r, a0, a1, w, col):
    d.arc((c[0]-r,c[1]-r,c[0]+r,c[1]+r), a0, a1, fill=col, width=w)
def ticks(c, r, n, l, w, col, start=0, span=360, every=1):
    for i in range(n):
        if i%every: continue
        a=math.radians(start+span*i/n)
        d.line((c[0]+r*math.cos(a), c[1]+r*math.sin(a), c[0]+(r+l)*math.cos(a), c[1]+(r+l)*math.sin(a)), fill=col, width=w)
# right eye (viewer's right) in 800px source at ~(560,452) -> scale 1.28
eye=(716,578)
arc(eye,70,-60,250,5,CY); arc(eye,86,120,330,3,CY2); arc(eye,100,-20,80,5,AM); arc(eye,112,200,300,3,CY)
ticks(eye,86,48,8,2,CY2,every=2); d.ellipse((eye[0]-6,eye[1]-6,eye[0]+6,eye[1]+6), outline=CY, width=2)
for a in (0,90,180,270):
    r=math.radians(a); d.line((eye[0]+72*math.cos(r),eye[1]+72*math.sin(r),eye[0]+96*math.cos(r),eye[1]+96*math.sin(r)), fill=CY, width=2)
# big helmet-interior rings
ctr=(512,560)
arc(ctr,430,110,250,5,CY2); arc(ctr,445,100,140,8,CY); arc(ctr,445,220,262,8,CY)
arc(ctr,470,-70,70,5,CY2); arc(ctr,490,-40,-5,10,AM); arc(ctr,490,10,45,10,CY)
ticks(ctr,430,120,10,2,CY2,start=110,span=140,every=3); ticks(ctr,470,90,10,2,CY2,start=-70,span=140,every=3)
# left side data blocks (abstract bars, no letters)
x0=60
for i in range(9):
    y=300+i*34; w=random.randint(40,150)
    d.rectangle((x0,y,x0+w,y+6), fill=CY2 if i%3 else AM); d.rectangle((x0+w+10,y,x0+w+10+random.randint(10,40),y+6), fill=(90,220,255,120))
d.rectangle((x0-12,285,x0+230,615), outline=(90,220,255,120), width=2)
# right-bottom mini gauge
gc=(880,860); arc(gc,60,180,360,6,CY); arc(gc,60,180,290,6,AM); ticks(gc,66,18,8,2,CY2,start=180,span=180)
for i in range(6): d.rectangle((820+i*18, 940, 830+i*18, 940+random.randint(8,30)), fill=CY2)
# top-left bracket corners
for (x,y,sx,sy) in ((40,40,1,1),(984,40,-1,1),(40,984,1,-1),(984,984,-1,-1)):
    d.line((x,y,x+sx*70,y), fill=CY, width=4); d.line((x,y,x,y+sy*70), fill=CY, width=4)
# glow: blurred copy under crisp lines
glow = ov.filter(ImageFilter.GaussianBlur(10)); glow2 = ov.filter(ImageFilter.GaussianBlur(28))
base = g.convert("RGBA")
for layer,alpha in ((glow2,0.9),(glow,0.9),(ov,1.0)):
    l = layer.copy(); l.putalpha(ImageEnhance.Brightness(l.split()[3]).enhance(alpha)); base = Image.alpha_composite(base, l)
# subtle scanlines
sl = Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sl)
for y in range(0,H,4): sd.line((0,y,W,y), fill=(0,0,0,22))
base = Image.alpha_composite(base, sl)
# cool light bloom on face from HUD
bloom = Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(bloom); bd.ellipse((eye[0]-160,eye[1]-160,eye[0]+160,eye[1]+160), fill=(90,200,255,110))
base = Image.alpha_composite(base, bloom.filter(ImageFilter.GaussianBlur(90)))
base.convert("RGB").save("/tmp/hud/local_hud_v2.png"); print("wrote /tmp/hud/local_hud_v2.png")

im=Image.open("/tmp/hud/local_hud_v2.png").convert("RGBA")
def circ(size):
    sm=im.resize((size,size),Image.LANCZOS); m=Image.new("L",(size,size),0); ImageDraw.Draw(m).ellipse((0,0,size-1,size-1),fill=255); sm.putalpha(m); return sm
sheet=Image.new("RGBA",(192+64+40,192),(30,30,30,255)); sheet.paste(circ(192),(0,0),circ(192)); sheet.paste(circ(64),(212,64),circ(64)); sheet.save("/tmp/hud/preview_v2.png"); print("preview ok")
