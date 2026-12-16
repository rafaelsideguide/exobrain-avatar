import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops, ImageFont, ImageOps
random.seed(11)
SRC="source-rafa.png"
OUT="rafael-exobrain-hud-v2.png"
S=2; W=H=1024*S
# --- crop: 560px square centered on face, eyes in upper-middle
crop=(82,62,642,622)
src=Image.open(SRC).convert("RGB").crop(crop).resize((W,H),Image.LANCZOS)
def pt(x,y): return ((x-crop[0])/560*W, (y-crop[1])/560*H)
EYE_R=pt(415,366); EYE_L=pt(265,370); FACE=pt(362,400)

# --- grade: cool interior light. shadows -> blue, keep warm midtones, cyan rim from both sides
lum=src.convert("L")
cool=Image.blend(ImageEnhance.Color(src).enhance(0.35), Image.new("RGB",(W,H),(22,64,128)), 0.45)
shadow_mask=ImageOps.invert(lum).filter(ImageFilter.GaussianBlur(3*S)).point(lambda v: max(0,min(255,int((v-105)*2.6))))
warm=ImageEnhance.Brightness(ImageEnhance.Color(src).enhance(0.95)).enhance(1.22)
g=Image.composite(cool, warm, shadow_mask)
g=ImageEnhance.Contrast(g).enhance(1.08)
# rim light: additive cyan from left and right edges
rim=Image.new("RGB",(W,H),(0,0,0)); rd=ImageDraw.Draw(rim)
for cx,col in ((-120*S,(60,150,230)),(W+120*S,(235,105,40))):
    rd.ellipse((cx-520*S,FACE[1]-700*S,cx+520*S,FACE[1]+700*S),fill=col)
rim=rim.filter(ImageFilter.GaussianBlur(170*S))
# face only gets rim where it is bright (skin), modulate by luminance
rim=ImageChops.multiply(rim, Image.merge("RGB",[ImageEnhance.Brightness(lum).enhance(1.9)]*3))
g=ImageChops.screen(g, rim)
# vignette + deep navy background haze
vig=Image.new("L",(W,H),0); ImageDraw.Draw(vig).ellipse((40*S,0,W-40*S,H+80*S),fill=255)
vig=vig.filter(ImageFilter.GaussianBlur(230*S))
g=Image.composite(g, Image.new("RGB",(W,H),(3,8,20)), vig)
haze=Image.new("RGB",(W,H),(0,0,0)); ImageDraw.Draw(haze).ellipse((W-420*S,H-380*S,W+300*S,H+300*S),fill=(120,40,10))
haze2=Image.new("RGB",(W,H),(0,0,0)); ImageDraw.Draw(haze2).ellipse((-300*S,-200*S,380*S,500*S),fill=(10,45,110))
g=ImageChops.screen(g, haze.filter(ImageFilter.GaussianBlur(200*S))); g=ImageChops.screen(g, haze2.filter(ImageFilter.GaussianBlur(200*S)))
base=g.convert("RGBA")

# --- HUD helpers
font_path="/System/Library/Fonts/Menlo.ttc"
def font(sz): return ImageFont.truetype(font_path, int(sz*S))
CY=(110,225,255); CY_D=(70,170,230); AM=(250,93,25); GOLD=(242,178,52); GR=GOLD; WH=(225,245,255)
def layer(): return Image.new("RGBA",(W,H),(0,0,0,0))
def arc(d,c,r,a0,a1,w,col,alpha=255):
    r*=S; d.arc((c[0]-r,c[1]-r,c[0]+r,c[1]+r),a0,a1,fill=col+(alpha,),width=int(w*S))
def seg_ring(d,c,r,w,col,start,span,n,gap_frac=0.35,alpha=255):
    step=span/n
    for i in range(n):
        a0=start+i*step; arc(d,c,r,a0,a0+step*(1-gap_frac),w,col,alpha)
def ticks(d,c,r,n,l,w,col,start=0,span=360,every=1,alpha=255):
    for i in range(n):
        if i%every: continue
        a=math.radians(start+span*i/n); r1=r*S; r2=(r+l)*S
        d.line((c[0]+r1*math.cos(a),c[1]+r1*math.sin(a),c[0]+r2*math.cos(a),c[1]+r2*math.sin(a)),fill=col+(alpha,),width=int(w*S))
def ring_numbers(d,c,r,start,span,n,col,sz=9,alpha=200):
    f=font(sz)
    for i in range(n):
        a=math.radians(start+span*i/n); x=c[0]+r*S*math.cos(a); y=c[1]+r*S*math.sin(a)
        d.text((x,y),f"{random.randint(10,99)}",font=f,fill=col+(alpha,),anchor="mm")
def text_block(lines,col,sz,mirror=True,alpha=230,lead=1.35,big_col=None):
    f=font(sz); wmax=0; hl=int(sz*S*lead)
    for t,_ in lines: wmax=max(wmax,int(f.getlength(t)))
    im=Image.new("RGBA",(wmax+10,hl*len(lines)+10),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,(t,big) in enumerate(lines):
        ff=font(sz*1.9) if big else f
        d.text((0,i*hl),t,font=ff,fill=((big_col or col) if big else col)+(alpha,))
    return ImageOps.mirror(im) if mirror else im
def bars(d,x,y,n,col,alpha=200):
    for i in range(n):
        w=random.randint(18,110)*S; d.rectangle((x,y+i*9*S,x+w,y+i*9*S+3*S),fill=col+(alpha,))
        d.rectangle((x+w+6*S,y+i*9*S,x+w+6*S+random.randint(6,30)*S,y+i*9*S+3*S),fill=col+(alpha//2,))

# --- Layer FAR (blurred, edges): big off-frame circles + mirrored readouts
far=layer(); d=ImageDraw.Draw(far)
cl=(-40*S,FACE[1]+40*S); cr=(W+60*S,FACE[1]-60*S)
seg_ring(d,cl,470,2.5,CY_D,-80,160,14,0.3,100); arc(d,cl,500,-60,60,2,CY_D,160); ticks(d,cl,505,60,10,1.5,CY_D,-70,140,2,170)
seg_ring(d,cl,430,10,CY_D,-30,60,5,0.4,120)
seg_ring(d,cr,440,2.5,CY_D,120,120,10,0.3,100); arc(d,cr,470,100,250,2,CY_D,160); ticks(d,cr,475,60,10,1.5,CY_D,110,140,2,170)
arc(d,cr,410,150,205,12,AM,170)
# left readouts (mirrored like inside-helmet)
tb=text_block([("669",True),("ARMOR INTEGRITY  97.2%",False),("POWER  3.8 GW",False),("",False),("MK42 WEIGHT ANALYSIS",False),("weight-to-flight ratio 86:32",False),("",False),("max weight limit",False),("900",True),("lbs",False),("",False),("projected load",False),("2340",True),("lbs",False)],WH,11,big_col=AM)
far.alpha_composite(tb,(int(26*S),int(250*S)))
bars(d,int(26*S),int(760*S),8,CY,190)
d.rectangle((int(18*S),int(242*S),int(262*S),int(845*S)),outline=CY_D+(110,),width=int(1.5*S))
# right green/amber panel
d.rounded_rectangle((int(850*S),int(300*S),int(1010*S),int(360*S)),radius=int(6*S),outline=GR+(200,),width=int(2*S))
tbg=text_block([("ACTIVATE",False),("STABILIZERS",False)],GR,9); far.alpha_composite(tbg,(int(862*S),int(310*S)))
d.rectangle((int(850*S),int(380*S),int(1010*S),int(400*S)),fill=GR+(70,)); d.rectangle((int(850*S),int(380*S),int(960*S),int(400*S)),fill=AM+(190,))
tb2=text_block([("2340",True),("lbs",False),("12 KN  ▲",False)],WH,10,big_col=AM); far.alpha_composite(tb2,(int(870*S),int(420*S)))
# small gauge bottom right
gc=(int(900*S),int(880*S)); arc(d,gc,70,180,360,6,CY,230); arc(d,gc,70,180,300,6,AM,230); ticks(d,gc,78,18,8,1.5,CY,180,180,1,200)
for i in range(7): h=random.randint(8,34)*S; d.rectangle((int(840*S)+i*14*S,int(960*S)-h,int(848*S)+i*14*S,int(960*S)),fill=(AM if i%3==1 else CY)+(200,))
far=far.filter(ImageFilter.GaussianBlur(1.3*S))

# --- Layer MID (slight blur): big ring around face
mid=layer(); d=ImageDraw.Draw(mid)
C=(FACE[0],FACE[1]-20*S)
seg_ring(d,C,415,3,CY,95,170,18,0.25,220); seg_ring(d,C,415,3,CY,-85,170,18,0.25,220)
arc(d,C,440,105,150,9,CY,200); arc(d,C,440,210,255,9,CY,200); arc(d,C,440,-70,-25,9,AM,220); arc(d,C,440,150,185,5,AM,200)
ticks(d,C,395,180,8,1.2,GOLD,0,360,3,170); ring_numbers(d,C,383,100,160,9,GOLD,8,190); ring_numbers(d,C,383,-80,160,9,GOLD,8,190)
arc(d,C,455,-5,40,2,CY,160); arc(d,C,455,160,200,2,CY,160)
mid=mid.filter(ImageFilter.GaussianBlur(0.8*S))

# --- Layer NEAR (crisp): eye reticle on viewer's right eye
near=layer(); d=ImageDraw.Draw(near)
e=EYE_R
arc(d,e,62,-50,240,3,CY,255); arc(d,e,62,250,320,3,CY,120)
seg_ring(d,e,78,2,CY,0,360,24,0.4,220); ticks(d,e,80,36,6,1.3,GOLD,0,360,1,190)
arc(d,e,96,-30,70,5,AM,240); arc(d,e,96,120,200,2,CY,200); arc(d,e,110,220,330,2,CY,180)
for a in (0,90,180,270):
    r=math.radians(a); d.line((e[0]+50*S*math.cos(r),e[1]+50*S*math.sin(r),e[0]+70*S*math.cos(r),e[1]+70*S*math.sin(r)),fill=CY+(255,),width=int(2*S))
d.ellipse((e[0]-4*S,e[1]-4*S,e[0]+4*S,e[1]+4*S),outline=CY+(255,),width=int(1.5*S))
ring_numbers(d,e,88,200,120,5,GOLD,7,210)
tbe=text_block([("TARGET LOCK",False),("Δ 0.02",False)],CY,7); near.alpha_composite(tbe,(int(e[0]+100*S),int(e[1]-20*S)))
# tiny floating particles / bokeh
for _ in range(40):
    x=random.randint(0,W); y=random.randint(0,H); r=random.randint(1,4)*S
    d.ellipse((x-r,y-r,x+r,y+r),fill=(AM if random.random()<0.3 else CY)+(random.randint(40,140),))

# --- composite with bloom (screen) and chromatic aberration
def rgb_of(l):  # premultiplied color for screen blending
    bg=Image.new("RGBA",(W,H),(0,0,0,255)); return Image.alpha_composite(bg,l).convert("RGB")
hud=layer(); hud.alpha_composite(far); hud.alpha_composite(mid); hud.alpha_composite(near)
hud_rgb=rgb_of(hud)
# chromatic aberration: split channels and shift
r,gg,b=hud_rgb.split()
r=ImageChops.offset(r,int(2.5*S),0); b=ImageChops.offset(b,-int(2.5*S),0)
hud_ca=Image.merge("RGB",(r,gg,b))
bloom1=hud_rgb.filter(ImageFilter.GaussianBlur(6*S)); bloom2=hud_rgb.filter(ImageFilter.GaussianBlur(22*S)); bloom3=hud_rgb.filter(ImageFilter.GaussianBlur(70*S))
out=base.convert("RGB")
out=ImageChops.screen(out, ImageEnhance.Brightness(bloom3).enhance(0.9))
out=ImageChops.screen(out, ImageEnhance.Brightness(bloom2).enhance(0.8))
out=ImageChops.screen(out, ImageEnhance.Brightness(bloom1).enhance(0.9))
out=ImageChops.screen(out, hud_ca)
# cyan light on the face near the reticle (helmet glow)
fl=Image.new("RGB",(W,H),(0,0,0)); ImageDraw.Draw(fl).ellipse((e[0]-220*S,e[1]-220*S,e[0]+220*S,e[1]+220*S),fill=(40,110,160))
out=ImageChops.screen(out, fl.filter(ImageFilter.GaussianBlur(120*S)))
# scanlines + grain
sl=Image.new("L",(W,H),255); sd=ImageDraw.Draw(sl)
for y in range(0,H,3*S): sd.line((0,y,W,y),fill=238)
out=ImageChops.multiply(out, Image.merge("RGB",[sl]*3))
import numpy as np
arr=np.asarray(out).astype(np.int16); noise=np.random.default_rng(3).integers(-6,7,arr.shape[:2],dtype=np.int16)[...,None]
out=Image.fromarray(np.clip(arr+noise,0,255).astype(np.uint8))
out=ImageEnhance.Contrast(out).enhance(1.06)
final=out.resize((1024,1024),Image.LANCZOS); final.save(OUT,optimize=True)
# circle previews
def circ(size):
    sm=final.convert("RGBA").resize((size,size),Image.LANCZOS); m=Image.new("L",(size,size),0); ImageDraw.Draw(m).ellipse((0,0,size-1,size-1),fill=255); sm.putalpha(m); return sm
sheet=Image.new("RGBA",(192+64+48+40,192),(34,37,41,255)); sheet.paste(circ(192),(0,0),circ(192)); sheet.paste(circ(64),(212,64),circ(64)); sheet.paste(circ(36),(296,78),circ(36)); sheet.save("preview.png")
print("ok")
