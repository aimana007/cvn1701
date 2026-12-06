import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageChops, ImageFilter, ImageOps
S="/tmp/claude-1000/s/569994802049/scratchpad/"
W,H=1200,630
BR=float(sys.argv[2]) if len(sys.argv)>2 else 0.24
GA=float(__import__("os").environ.get("GA","0.17"))
def tint(im,b):
    im=ImageEnhance.Brightness(im).enhance(b)
    r,g,bl=im.split()
    im=Image.merge("RGB",(r.point(lambda v:int(v*.62)),g.point(lambda v:int(v*.82)),bl.point(lambda v:min(255,int(v*1.15)))))
    return ImageChops.add(im,Image.new("RGB",im.size,(4,9,20)))
grf=Image.open("/home/aimana/git/cvn1701/drafts/ussgrf.webp").convert("RGB")
grf=grf.resize((W,round(grf.height*W/grf.width)),Image.LANCZOS)
grf=grf.crop((0,0,W,H))
# hull number painted on the starboard side, warped to the hull's perspective
import numpy as np
def coeffs(dst,src):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-u*x,-u*y]); A.append([0,0,0,x,y,1,-v*x,-v*y]); B+= [u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float))
hf=ImageFont.truetype(S+"fonts/Poppins-SemiBold.ttf",200)
tb=hf.getbbox("CVN-1701")
txt=Image.new("L",(tb[2]-tb[0],tb[3]-tb[1]),0)
ImageDraw.Draw(txt).text((-tb[0],-tb[1]),"CVN-1701",font=hf,fill=255)
import json,os
QUAD=json.loads(os.environ.get("QUAD","[[492,484],[728,508],[725,574],[494,533]]"))  # TL,TR,BR,BL on the card
OUTPNG=os.environ.get("OUTPNG",S+"og-new.png")
SRC=[(0,0),(txt.width,0),(txt.width,txt.height),(0,txt.height)]
warp=txt.transform((W,H),Image.PERSPECTIVE,tuple(coeffs(QUAD,SRC)),Image.BICUBIC)
warp=warp.filter(ImageFilter.GaussianBlur(0.7)).point(lambda v:int(v*0.62))
if os.environ.get("HULL"): grf.paste(Image.new("RGB",(W,H),(214,219,224)),(0,0),warp)
grf.save(S+"hull-check.png")
card=tint(grf,BR)
# ghosts cut out of the earlier artwork with hand-traced outlines (zoom coords: x=660+zx/2, y=50+zy/2)
fleet=Image.open("/home/aimana/git/aimana007.github.io/navysfleet.jpg").convert("L")
Z=lambda pts:[(660+x/2,50+y/2) for x,y in pts]
STAR=[[(40,105),(215,85),(275,85),(283,100),(270,115),(215,112),(60,132),(40,125)],
      [(200,112),(225,112),(260,185),(235,190)],
      [(190,190),(330,165),(390,165),(405,185),(390,215),(330,222),(200,205)],
      [(222,120),(430,80),(445,65),(480,65),(495,80),(600,92),(608,105),(560,125),(470,140),(330,145),(240,140)],
      [(300,140),(390,140),(380,170),(310,170)]]
SHUT=[[(607,45),(640,45),(728,130),(700,150),(655,140),(620,80)],
      [(607,175),(640,150),(700,138),(930,80),(990,70),(1040,85),(1095,115),(1100,140),(1060,170),(960,190),(880,205),(700,215),(630,205),(607,192)],
      [(537,243),(700,205),(880,200),(890,232),(870,258),(700,275),(560,262)]]
def ghost(polys,box,scale,pos,alpha):
    m=Image.new("L",fleet.size,0); md=ImageDraw.Draw(m)
    for p in polys: md.polygon(Z(p),fill=255)
    m=m.filter(ImageFilter.GaussianBlur(1.6))
    obj=ImageOps.autocontrast(fleet.crop(box),cutoff=1)
    obj=obj.point(lambda v:int(90+v*0.65))
    a=m.crop(box).point(lambda v:int(v*alpha))
    size=(int(obj.width*scale),int(obj.height*scale))
    obj=obj.resize(size,Image.LANCZOS); a=a.resize(size,Image.LANCZOS)
    col=ImageOps.colorize(obj,(20,34,62),(214,228,246))
    card.paste(col,pos,a)
def ghost_file(path,width,pos,alpha):
    src=Image.open(path).convert("RGB")
    lum=src.convert("L")
    m=lum.point(lambda v:255 if v>34 else 0)
    m=m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(9))   # drop the stars, keep the ship
    m=m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2))
    bb=m.point(lambda v:255 if v>40 else 0).getbbox()
    lum=lum.crop(bb); m=m.crop(bb)
    size=(width,round(lum.height*width/lum.width))
    obj=ImageOps.autocontrast(lum,cutoff=1).point(lambda v:int(90+v*0.65)).resize(size,Image.LANCZOS)
    a=m.point(lambda v:int(v*alpha)).resize(size,Image.LANCZOS)
    card.paste(ImageOps.colorize(obj,(20,34,62),(214,228,246)),pos,a)
    Image.merge("RGBA",(*ImageOps.colorize(obj,(20,34,62),(214,228,246)).split(),m.resize(size,Image.LANCZOS))).save(S+"ghost-cut.png")
ghost_file("/home/aimana/git/cvn1701/drafts/enterprise-a.webp",250,(802,12),GA)
def ghost_sky(path,width,pos,alpha):
    src=Image.open(path).convert("RGB")
    a=np.asarray(src).astype(int)
    lumA=a[:,:,0]*0.3+a[:,:,1]*0.59+a[:,:,2]*0.11
    notsky=(((a[:,:,2]-a[:,:,0])<60)|(lumA<78)).astype("uint8")*255      # the sky is saturated blue; the orbiter is black and white
    m=Image.fromarray(notsky.copy()).copy()
    for c in ((0,0),(m.width-1,0),(0,m.height-1),(m.width-1,m.height-1)): ImageDraw.floodfill(m,c,128)   # sky reachable from the edges
    m=m.point(lambda v:0 if v==128 else 255)                                                               # everything else is orbiter, windows included
    m=ImageOps.expand(m,40,0).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.MinFilter(31)).crop((40,40,40+m.width,40+m.height))   # close the cockpit-window notch
    m=m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2))
    bb=m.point(lambda v:255 if v>40 else 0).getbbox()
    lum=src.convert("L").crop(bb); m=m.crop(bb)
    size=(width,round(lum.height*width/lum.width))
    obj=ImageOps.autocontrast(lum,cutoff=1).point(lambda v:int(90+v*0.65)).resize(size,Image.LANCZOS)
    card.paste(ImageOps.colorize(obj,(20,34,62),(214,228,246)),pos,m.point(lambda v:int(v*alpha)).resize(size,Image.LANCZOS))
    Image.merge("RGBA",(*ImageOps.colorize(obj,(20,34,62),(214,228,246)).split(),m.resize(size,Image.LANCZOS))).save(S+"ghost-cut2.png")
ghost_sky("/home/aimana/git/cvn1701/drafts/orbiter-sts31.webp",232,(958,104),GA)
d=ImageDraw.Draw(card)
F=lambda w,s: ImageFont.truetype(S+"fonts/Poppins-%s.ttf"%w,s)
X=262
d.text((X,34),"AMERICA'S 250TH  ·  STAR TREK'S 60TH  ·  THE SHUTTLE'S 50TH",font=F("SemiBold",16),fill="#7fb8e6")
d.text((X-2,60),"Number her 1701",font=F("Medium",64),fill="#ffffff")
d.text((X,144),"The Navy is building its next USS Enterprise.",font=F("Regular",23),fill="#d5dbe6")
d.text((X,178),"One request: designate her CVN-1701.",font=F("Medium",23),fill="#f2b233")
d.text((64,566),"cvn1701.com",font=F("Medium",25),fill="#ffffff")
w=d.textlength("cvn1701.com",font=F("Medium",25))
d.text((64+w+24,566),"#CVN1701",font=F("Medium",25),fill="#ffffff")
card.save(OUTPNG)
if len(sys.argv)>1 and sys.argv[1]!="-": card.save(sys.argv[1],quality=90,optimize=True)
