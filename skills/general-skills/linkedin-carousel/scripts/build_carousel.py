#!/usr/bin/env python3
"""
Fresh Editorial carousel builder — LinkedIn document post (4:5, exported 1080x1350).
Usage: python3 build_carousel.py slides.json output.pdf

Design system: AI-OS/Personal-Branding/DESIGN-SYSTEM.md (LOCKED 2026-07-07).
Warm paper, Fraunces display, Newsreader body/italic, fresh pastels,
4-corner pastel wash (static echo of the blog's morph background),
mono ONLY inside the terminal component.

slides.json schema is unchanged from the Evidence Noir version:
  hook_number   : kicker, number, headline, sub
  big_stat      : kicker, number, headline, body, mono_lines[], number_color("amber"|"red")
  bar_chart     : kicker, headline, bars[[label,value],...], footnote, highlight(label to color blush)
  statement     : kicker, line1(soft), line2(accent, big), italic
  terminal      : kicker, headline, term_title, term_keep, term_strike, body, italic
  tier_list     : kicker, headline, tiers[[NAME, tag, desc, "amber"|"ink"|"mute"],...], italic
  numbered_list : kicker, headline, items[]
  quote         : kicker, line1(soft italic), line2(accent italic big), body
  cta           : kicker, headline, italic, box_bold, box_sub
Global keys: author, site (footer).
Color keys keep their old names for schema compat: "amber" -> green accent, "red" -> deep blush.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 2160, 2700
M = 170
DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(DIR, "..", "assets")

# Fresh Meadow tokens (DESIGN-SYSTEM.md)
PAPER=(252,250,241); PANEL=(238,243,231); CARD=(255,255,255)
INK=(40,50,43); BODY=(67,72,64); SOFT=(97,103,91); MUTE=(144,149,133)
ACCENT=(78,154,81); ACCENT2=(58,122,62); BLUSH=(194,78,98)
RULE=(228,232,220)
# pastel data set (bars) + corner-wash mesh colors
P=[(127,191,127),(244,201,93),(242,160,174),(143,199,216),(196,165,226)]
MESH=[(168,220,168),(243,179,192),(247,213,132),(162,212,228)]
COL={"amber":ACCENT2,"ink":INK,"mute":MUTE,"red":BLUSH,"green":ACCENT2}

FR6="fraunces-v38-latin-600.ttf"; FR7="fraunces-v38-latin-700.ttf"
NR="newsreader-v26-latin-regular.ttf"; NR5="newsreader-v26-latin-500.ttf"
NRI="newsreader-v26-latin-italic.ttf"; NRI6="newsreader-v26-latin-600italic.ttf"
MONO="JetBrainsMono-Regular.ttf"; MONOB="JetBrainsMono-Bold.ttf"

def F(name,size): return ImageFont.truetype(os.path.join(ASSETS,name),size)
def tw(d,t,f): b=d.textbbox((0,0),t,font=f); return b[2]-b[0], b[3]-b[1]
def wrap(d,t,f,mw):
    ws,ls,cur=t.split(),[],""
    for w_ in ws:
        s=(cur+" "+w_).strip()
        if tw(d,s,f)[0]<=mw: cur=s
        else:
            if cur: ls.append(cur)
            cur=w_
    if cur: ls.append(cur)
    return ls
def dw(d,t,f,x,y,mw,fill,lh):
    for ln in wrap(d,t,f,mw): d.text((x,y),ln,font=f,fill=fill); y+=lh
    return y
def track_w(d,t,f,tr):
    return sum(tw(d,ch,f)[0]+tr for ch in t)-tr if t else 0
def track(d,t,f,x,y,fill,tr):
    """Letter-spaced small-caps-style label (uppercase Fraunces)."""
    for ch in t:
        d.text((x,y),ch,font=f,fill=fill); x+=tw(d,ch,f)[0]+tr
    return x

def base(idx,total,kicker,author,site):
    # Plain warm paper. No color wash: repeated per-slide it reads as noise
    # (rejected by Arijit 2026-07-07, "disco light"). Color lives in the panels and accents.
    img=Image.new("RGB",(W,H),PAPER)
    d=ImageDraw.Draw(img)
    d.line([(M,150),(W-M,150)],fill=RULE,width=3)
    if kicker:
        track(d,kicker.upper(),F(FR6,42),M,182,ACCENT2,10)
    s=f"{idx:02d} / {total:02d}"
    wpx,_=tw(d,s,F(NRI,46))
    d.text((W-M-wpx,180),s,font=F(NRI,46),fill=MUTE)
    d.line([(M,H-200),(W-M,H-200)],fill=RULE,width=3)
    track(d,author.upper(),F(FR6,40),M,H-158,INK,8)
    wpx=tw(d,site,F(NRI,46))[0]
    d.text((W-M-wpx,H-162),site,font=F(NRI,46),fill=ACCENT2)
    return img,d

def card(d,x0,y0,x1,y1,fill=CARD):
    d.rounded_rectangle([x0,y0,x1,y1],radius=28,fill=fill,outline=RULE,width=3)

def polaroid(img_path, target_w, caption, tilt_deg):
    """Pinned-photo panel: white matted card + image + italic serif caption,
    tilted, drop shadow, domed accent pushpin. The design system's signature."""
    photo=Image.open(img_path).convert("RGB")
    pad=34
    pw=target_w-2*pad
    ph=int(photo.height*pw/photo.width)
    photo=photo.resize((pw,ph),Image.LANCZOS)
    # caption area sized to actual wrapped line count (never truncate)
    scratch=ImageDraw.Draw(Image.new("RGB",(8,8)))
    cf=F(NRI,42)
    ls=wrap(scratch,caption,cf,target_w-2*pad) if caption else []
    cap_h=len(ls)*54+40 if ls else pad
    cw,ch=target_w,ph+pad+cap_h+(10 if ls else 0)
    cardim=Image.new("RGB",(cw,ch),(255,255,255))
    cardim.paste(photo,(pad,pad))
    cd=ImageDraw.Draw(cardim)
    cd.rectangle([0,0,cw-1,ch-1],outline=RULE,width=2)
    if ls:
        yy=ph+pad+18
        for ln in ls: cd.text((pad,yy),ln,font=cf,fill=SOFT); yy+=54
    # rotate with shadow
    rot=cardim.convert("RGBA").rotate(tilt_deg,expand=True,fillcolor=(0,0,0,0),resample=Image.BICUBIC)
    sh=Image.new("RGBA",rot.size,(0,0,0,0))
    alpha=rot.split()[3].point(lambda a:int(a*0.28))
    sh.paste((30,38,32,255),(0,0),alpha)
    sh=sh.filter(ImageFilter.GaussianBlur(22))
    out=Image.new("RGBA",(rot.width+40,rot.height+56),(0,0,0,0))
    out.alpha_composite(sh,(20,34))
    out.alpha_composite(rot,(20,20))
    return out

def draw_pin(d,cx,cy):
    r=26
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=ACCENT2)
    d.ellipse([cx-r+6,cy-r+6,cx+r-8,cy+r-8],fill=ACCENT)
    d.ellipse([cx-10,cy-12,cx+2,cy-2],fill=(235,245,235))

def render(spec):
    slides=spec["slides"]; TOT=len(slides)
    author=spec.get("author","Arijit Chowdhury"); site=spec.get("site",os.environ.get("CAROUSEL_SITE",""))
    imgdir=spec.get("image_dir",".")
    pages=[]
    for i,s in enumerate(slides,1):
        img,d=base(i,TOT,s.get("kicker",""),author,site); t=s["type"]
        if t=="panel":
            # story slide: headline -> pinned comic panel -> body/takeaway
            hsize=132 if s.get("hook") else 118
            if len(s["headline"])>72: hsize=100  # long question hooks render smaller, panel keeps room
            hf=F(FR6, hsize)
            y=350; y=dw(d,s["headline"],hf,M,y,W-2*M,INK,int(hf.size*1.12))+40
            # measure text block below the panel
            bf=F(NR,58); itf=F(NRI6,70)
            body_h=(len(wrap(d,s["body"],bf,W-2*M-40))*82+34) if s.get("body") else 0
            it_h=(len(wrap(d,s["italic"],itf,W-2*M-40))*94) if s.get("italic") else 0
            floor=H-260-(110 if s.get("hook") else 0)  # footer + LinkedIn UI zone; hooks also reserve the swipe cue row
            avail=floor-y-body_h-it_h-44
            # auto-fit: shrink panel until it clears the floor
            pw=s.get("panel_width",1240)
            pol=polaroid(os.path.join(imgdir,s["image"]),pw,s.get("caption",""),s.get("tilt",-2.2))
            while pol.height>avail and pw>640:
                pw-=60
                pol=polaroid(os.path.join(imgdir,s["image"]),pw,s.get("caption",""),s.get("tilt",-2.2))
            px=(W-pol.width)//2
            img.paste(pol.convert("RGB"),(px,y),pol)
            draw_pin(d,px+pol.width//2,y+34)
            y+=pol.height+44
            if s.get("body"): y=dw(d,s["body"],bf,M,y,W-2*M-40,BODY,82)+34
            if s.get("italic"): dw(d,s["italic"],itf,M,y,W-2*M-40,ACCENT2,94)
            if s.get("hook"):
                lbl="swipe"; lf=F(NRI,52); lw_,_=tw(d,lbl,lf)
                ax=W-M-150; ay=H-292
                d.text((ax-lw_-28,ay-34),lbl,font=lf,fill=MUTE)
                d.line([(ax,ay),(ax+110,ay)],fill=MUTE,width=6)
                d.polygon([(ax+110,ay-16),(ax+148,ay),(ax+110,ay+16)],fill=MUTE)
            pages.append(img); continue
        if t=="hook_number":
            y=430; d.text((M-20,y),s["number"],font=F(FR7,860),fill=ACCENT2); y+=1010
            y=dw(d,s["headline"],F(FR6,168),M,y,W-2*M,INK,182)+56
            dw(d,s["sub"],F(NRI,66),M,y,W-2*M-80,SOFT,90)
            # swipe cue (reduces slide-1 drop-off; arrow drawn, no glyph deps)
            lbl="swipe"; lf=F(NRI,52); lw_,_=tw(d,lbl,lf)
            ax=W-M-150; ay=H-292
            d.text((ax-lw_-28,ay-34),lbl,font=lf,fill=MUTE)
            d.line([(ax,ay),(ax+110,ay)],fill=MUTE,width=6)
            d.polygon([(ax+110,ay-16),(ax+148,ay),(ax+110,ay+16)],fill=MUTE)
        elif t=="big_stat":
            nc=COL.get(s.get("number_color","amber"))
            y=380; d.text((M-14,y),s["number"],font=F(FR7,700),fill=nc); y+=850
            y=dw(d,s["headline"],F(FR6,150),M,y,W-2*M,INK,164)+64
            y=dw(d,s.get("body",""),F(NR,62),M,y,W-2*M-60,BODY,86)+56
            ml=s.get("mono_lines",[])
            if ml:
                bh=len(ml)*76+96
                card(d,M,y,W-M,y+bh)
                yy=y+52
                for ln in ml: d.text((M+66,yy),ln,font=F(MONO,50),fill=ACCENT2); yy+=76
        elif t=="bar_chart":
            y=400; y=dw(d,s["headline"],F(FR6,146),M,y,W-2*M,INK,160)+100
            bars=s["bars"]; maxv=max(v for _,v in bars); bmw=W-2*M-280
            for bi,(name,v) in enumerate(bars):
                d.text((M,y),name,font=F(NR5,58),fill=INK); y+=84
                bw=int(bmw*v/maxv)
                colr=BLUSH if name==s.get("highlight") else P[bi%len(P)]
                d.rounded_rectangle([M,y,M+bw,y+62],radius=18,fill=colr)
                d.text((M+bw+40,y-26),str(v),font=F(FR7,92),fill=INK); y+=142
            if s.get("footnote"): y=dw(d,s["footnote"],F(NRI,52),M,y+26,W-2*M-40,MUTE,70)+30
            if s.get("italic"): dw(d,s["italic"],F(NRI6,68),M,y,W-2*M-40,ACCENT2,92)
        elif t=="statement":
            y=500 if s.get("body") else 600
            y=dw(d,s["line1"],F(FR6,150),M,y,W-2*M,SOFT,164)+84
            y=dw(d,s["line2"],F(FR6,190),M,y,W-2*M,ACCENT2,204)+100
            if s.get("body"): y=dw(d,s["body"],F(NR,60),M,y,W-2*M-40,BODY,84)+50
            dw(d,s.get("italic",""),F(NRI6,80),M,y,W-2*M-40,ACCENT2,104)
        elif t=="terminal":
            y=420; y=dw(d,s["headline"],F(FR6,142),M,y,W-2*M,INK,156)+84
            if s.get("term_lines"):
                # multi-line prompt: wrapped mono text, dynamic box height
                mf=F(MONO,46)
                ls=wrap(d,s["term_lines"],mf,W-2*M-132)
                bh=len(ls)*66+150
                card(d,M,y,W-M,y+bh)
                ty=y+56; d.text((M+66,ty),s.get("term_title","›"),font=F(MONO,44),fill=MUTE); ty+=76
                for ln in ls: d.text((M+66,ty),ln,font=mf,fill=ACCENT2); ty+=66
            else:
                bh=420; card(d,M,y,W-M,y+bh)
                ty=y+66; d.text((M+66,ty),s.get("term_title","#"),font=F(MONO,48),fill=MUTE); ty+=98
                d.text((M+66,ty),s["term_keep"],font=F(MONOB,60),fill=INK); ty+=98
                st=s["term_strike"]; d.text((M+66,ty),st,font=F(MONOB,60),fill=BLUSH)
                sw,_=tw(d,st,F(MONOB,60)); d.line([(M+66,ty+38),(M+66+sw,ty+38)],fill=BLUSH,width=8)
            y+=bh+80
            y=dw(d,s.get("body",""),F(NR,58),M,y,W-2*M-40,BODY,82)+44
            dw(d,s.get("italic",""),F(NRI6,72),M,y,W-2*M-40,ACCENT2,96)
        elif t=="tier_list":
            y=400; y=dw(d,s["headline"],F(FR6,142),M,y,W-2*M,INK,156)+92
            for name,tag,desc,cname in s["tiers"]:
                colr=COL.get(cname,INK)
                d.rounded_rectangle([M,y+12,M+16,y+186],radius=8,fill=colr)
                d.text((M+64,y),name,font=F(FR7,104),fill=colr)
                nw,_=tw(d,name,F(FR7,104))
                d.text((M+88+nw,y+44),tag,font=F(NRI,52),fill=MUTE)
                yy=dw(d,desc,F(NR,56),M+64,y+134,W-2*M-128,SOFT,76); y=yy+72
            dw(d,s.get("italic",""),F(NRI6,82),M,y+16,W-2*M,ACCENT2,106)
        elif t=="numbered_list":
            y=380; y=dw(d,s["headline"],F(FR6,170),M,y,W-2*M,INK,184)+70
            for i2,it in enumerate(s["items"],1):
                d.text((M,y),str(i2),font=F(FR7,88),fill=ACCENT)
                dw(d,it,F(NR,58),M+120,y+16,W-2*M-150,INK,76); y+=188
            if s.get("italic"): dw(d,s["italic"],F(NRI6,64),M,y+30,W-2*M-40,ACCENT2,86)
        elif t=="quote":
            y=620; y=dw(d,s["line1"],F(NRI,124),M,y,W-2*M,SOFT,158)+80
            y=dw(d,s["line2"],F(NRI6,158),M,y,W-2*M,ACCENT2,196)+128
            dw(d,s.get("body",""),F(NR,64),M,y,W-2*M-80,INK,90)
        elif t=="cta":
            y=480; y=dw(d,s["headline"],F(FR6,184),M,y,W-2*M,INK,198)+96
            y=dw(d,s.get("italic",""),F(NRI6,84),M,y,W-2*M-40,ACCENT2,108)+120
            card(d,M,y,W-M,y+300,fill=PANEL)
            d.text((M+66,y+58),s.get("box_bold",""),font=F(NR5,62),fill=INK)
            d.text((M+66,y+162),s.get("box_sub",""),font=F(NR,56),fill=SOFT)
        else:
            raise ValueError(f"unknown slide type {t}")
        pages.append(img)
    return pages

def main():
    spec=json.load(open(sys.argv[1])); out=sys.argv[2]
    pages=render(spec)
    scaled=[p.resize((1080,1350),Image.LANCZOS) for p in pages]
    scaled[0].save(out,save_all=True,append_images=scaled[1:],resolution=96)
    print("wrote",out,f"({len(pages)} slides)")

if __name__=="__main__": main()
