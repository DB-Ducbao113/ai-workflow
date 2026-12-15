#!/usr/bin/env python3
"""Render the unified AI Workflow V6 banners and architecture diagrams."""
from __future__ import annotations
import importlib.util, json, math, random, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

BASE = Path(__file__).resolve().parents[1] / 'assets/readme'
SOURCE = Path(__file__).resolve().parent / 'render-readme-architecture.py'
SPEC = importlib.util.spec_from_file_location('aiv3_reference_source', SOURCE)
REF = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(REF)
ARCH = BASE / 'architecture'; HERO = BASE; ARCH.mkdir(parents=True, exist_ok=True); HERO.mkdir(exist_ok=True)
def font_path(*paths):
 for path in paths:
  if Path(path).is_file():return path
 raise RuntimeError('No matching system fonts available for V6 rendering')

BOLD=font_path('/System/Library/Fonts/Supplemental/Arial Bold.ttf',
               '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
REG=font_path('/System/Library/Fonts/Supplemental/Arial.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
MONO=font_path('/System/Library/Fonts/Menlo.ttc',
               '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')

THEMES={
 'main':('#4C62F6','#FF8564','#9B82F0','#4FC8AE'),
 '3d':('#F08055','#61BCAF','#9E8AEE','#F4C568'),
 'ai-research':('#259E87','#F5B958','#8B7CE6','#5379E3'),
 'backend-data':('#4D6BE6','#F08874','#67BBA9','#DFB86D'),
 'cloud':('#4B81D5','#F5BE74','#70C9C0','#A48BE4'),
 'design-media':('#EC6F8E','#F0BD65','#8F84E9','#59B7B1'),
 'dev':('#4860DC','#F68E6C','#8D7EE9','#91C681'),
 'game':('#6157B9','#88BBA5','#E3B567','#879ED5'),
 'hackathon':('#F08552','#D9E47B','#638CE6','#D68CD8'),
 'mobile':('#EE856A','#F6C667','#A68AE4','#53BCAE'),
 'security':('#D96576','#F0B76C','#667EE1','#7EBEAD'),
 'web':('#526DEE','#AECD6B','#EF8B71','#9B8CED')
}
FONTCACHE={}
def font(sz, bold=False, mono=False):
 key=(sz,bold,mono)
 if key not in FONTCACHE:FONTCACHE[key]=ImageFont.truetype(MONO if mono else BOLD if bold else REG,sz)
 return FONTCACHE[key]

def hexrgb(x):return tuple(bytes.fromhex(x.lstrip('#')))
def mix(a,b,t):return tuple(int(x*(1-t)+y*t) for x,y in zip(a,b))
def pale(x,amount=.86):return mix(hexrgb(x),(255,255,255),amount)
def dark(x,amount=.16):return mix(hexrgb(x),(24,31,48),amount)

def label(g,x,y,s,size=20,color=(29,40,58),bold=False,mono=False):
 g.text((round(x),round(y)),str(s),font=font(size,bold,mono),fill=color)

def multiline(g,text,maxw,size,bold=False,maxrows=3):
 words=text.split(); lines=[];v=''
 for word in words:
  next_text=(v+' '+word).strip()
  if v and g.textlength(next_text,font=font(size,bold))>maxw:
   lines.append(v);v=word
  else:v=next_text
 if v:lines.append(v)
 if len(lines)>maxrows: raise ValueError(f'too-long label {text!r} -> {lines}')
 return lines

def curve_points(p0,c1,c2,p1,steps=50):
 output=[]
 for i in range(steps+1):
  t=i/steps;u=1-t
  output.append((u**3*p0[0]+3*u*u*t*c1[0]+3*u*t*t*c2[0]+t*t*t*p1[0],u**3*p0[1]+3*u*u*t*c1[1]+3*u*t*t*c2[1]+t*t*t*p1[1]))
 return output

def shadow_rect(im,rect,radius=22,blur=18,opacity=70,offset=(7,14)):
 m=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(m)
 x0,y0,x1,y1=rect
 d.rounded_rectangle((x0+offset[0],y0+offset[1],x1+offset[0],y1+offset[1]),radius,fill=(34,44,69,opacity))
 im.alpha_composite(m.filter(ImageFilter.GaussianBlur(blur)))

def bezier_ribbon(im,p0,c1,c2,p1,color,src,dst,width=13,head=23):
    """Curved connector with visible filled head, clear endpoints and 3D lift."""
    pts=curve_points(p0,c1,c2,p1,90)
    dlayer=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(dlayer,'RGBA')
    path=[(round(x),round(y)) for x,y in pts]
    # Wider, offset ambient layer creates a physical raised ribbon.
    d.line([(x+3,y+8) for x,y in path],fill=(33,44,71,42),width=width+10,joint='curve')
    d.line(path,fill=(*hexrgb(color),245),width=width+2,joint='curve')
    d.line([(x-1,y-2) for x,y in path],fill=(255,255,255,135),width=3,joint='curve')
    dx=pts[-1][0]-pts[-4][0];dy=pts[-1][1]-pts[-4][1]
    length=math.hypot(dx,dy)
    assert length>0.1
    ux,uy=dx/length,dy/length
    endx,endy=p1;bx,by=endx-head*ux,endy-head*uy
    d.polygon([(endx,endy),(bx-uy*head*.59,by+ux*head*.59),(bx+uy*head*.59,by-ux*head*.59)],fill=(*hexrgb(color),255))
    im.alpha_composite(dlayer)
    return {'from':src,'to':dst,'start':[round(p0[0]),round(p0[1])],'tip':[round(p1[0]),round(p1[1])],
            'control1':[round(c1[0]),round(c1[1])], 'control2':[round(c2[0]),round(c2[1])],
            'stroke':width,'head':head,'direction':('right' if dst==2 else 'down' if dst==3 else 'left')}

def paper_waves(im,seed=0):
    """Quiet printed-paper grain + corner warmth; do not obscure diagrams."""
    rng=random.Random(seed)
    d=ImageDraw.Draw(im,'RGBA');W,H=im.size
    d.ellipse((W-380,-300,W+150,235),fill=(217,213,246,55))
    d.ellipse((-190,H-170,180,H+195),fill=(255,198,157,48))
    for i in range(65):
        x=rng.randrange(24,W-24);y=rng.randrange(40,H-26)
        if 330<y<H-100 and x<1850:continue
        d.ellipse((x,y,x+1,y+1),fill=(62,65,79,19))

def node_icon(d,at,accent,index,kind):
 """Paper-scene medallion, stage semantic glyph for scoping, orchestration, build, QA."""
 x,y=at; a=hexrgb(accent)
 d.rounded_rectangle((x-2,y-2,x+64,y+64),radius=19,fill=pale(accent,.63),outline=a,width=3)
 if index==0: # checklist
  for i in range(3):
   yy=y+13+i*16
   d.ellipse((x+11,yy,x+18,yy+7),fill=a)
   d.line((x+25,yy+4,x+50,yy+4),fill=a,width=3)
 elif index==1: # routing nodes
  d.line((x+15,y+33,x+47,y+15),fill=a,width=4)
  d.line((x+15,y+33,x+45,y+49),fill=a,width=4)
  for xx,yy in [(15,33),(47,15),(45,49)]:d.ellipse((x+xx-6,y+yy-6,x+xx+6,y+yy+6),fill=a)
 elif index==2: # build blocks
  for j in range(3):
   d.rounded_rectangle((x+12+j*14,y+16+(2-j)*7,x+30+j*14,y+45+(2-j)*4),radius=5,fill=a)
 else: # check mark emblem
  d.ellipse((x+9,y+8,x+55,y+56),outline=a,width=4)
  d.line([(x+18,y+32),(x+28,y+42),(x+46,y+22)],fill=a,width=6,joint='curve')

def shape_theme(d,box,key,theme):
 """Detailed domain-specific visual anchor in empty header region; not a fake screenshot."""
 x,y,w,h=box; cols=[hexrgb(t) for t in theme]
 center=(x+w/2,y+h/2)
 # Three nested rotated paper layers give dimensional shape; no gradients/neon.
 for i,c in enumerate(cols[:3]):
  dx=16*i; yy=12*i
  d.rounded_rectangle((x+dx+26,y+yy+24,x+w-dx-25,y+h-yy-23),radius=38,fill=(*pale(theme[i],.49),180),outline=(*c,180),width=3)
 if key in ('main','dev','ai-research'):
  coords=[(x+75,y+84),(x+154,y+58),(x+240,y+102),(x+175,y+170),(x+104,y+172)]
  for i,j in [(0,1),(1,2),(0,4),(2,3),(3,4),(1,3)]:d.line([coords[i],coords[j]],fill=(*cols[(i+j)%4],230),width=7)
  for k,(cx,cy) in enumerate(coords):d.ellipse((cx-13,cy-13,cx+13,cy+13),fill=(*cols[k%4],255),outline=(255,255,255,255),width=4)
 elif key=='3d':
  poly=[(x+82,y+120),(x+156,y+73),(x+234,y+115),(x+157,y+157)]
  d.polygon(poly,fill=(*cols[2],245));d.polygon([(x+82,y+120),(x+157,y+157),(x+157,y+217),(x+82,y+180)],fill=(*cols[0],235))
  d.polygon([(x+157,y+157),(x+234,y+115),(x+234,y+176),(x+157,y+217)],fill=(*cols[1],245))
 elif key=='web':
  d.rounded_rectangle((x+70,y+74,x+255,y+196),radius=12,fill=(255,255,255,255),outline=(*cols[0],250),width=7)
  d.rounded_rectangle((x+80,y+85,x+247,y+107),radius=5,fill=(*cols[1],220))
  d.rounded_rectangle((x+91,y+119,x+191,y+167),radius=7,fill=(*cols[2],220))
  d.rounded_rectangle((x+201,y+119,x+235,y+167),radius=7,fill=(*cols[0],160))
 elif key=='mobile':
  for j,c in enumerate(cols[:2]):
   xx=x+79+j*84; yy=y+56-j*10
   d.rounded_rectangle((xx,yy,xx+96,yy+171),radius=19,fill=(33,41,61,255))
   d.rounded_rectangle((xx+8,yy+10,xx+88,yy+159),radius=13,fill=(252,251,249,255))
   d.rounded_rectangle((xx+21,yy+38,xx+77,yy+104),radius=10,fill=(*c,200))
 elif key=='design-media':
  d.rounded_rectangle((x+59,y+98,x+256,y+211),radius=12,fill=(*cols[0],230))
  d.polygon([(x+135,y+118),(x+135,y+191),(x+203,y+155)],fill=(255,255,255,250))
  d.polygon([(x+59,y+75),(x+252,y+54),(x+264,y+91),(x+63,y+111)],fill=(*cols[1],230))
  for j in range(5):d.line((x+85+j*35,y+81,x+100+j*35,y+103),fill=(40,43,60,240),width=4)
 elif key=='backend-data':
  for i,c in enumerate(cols[:3]):
   xx=x+75+i*55;yy=y+89-i*19
   d.rounded_rectangle((xx,yy,xx+98,yy+92),radius=17,fill=(*c,205),outline=(250,250,250,200),width=3)
   d.ellipse((xx,yy-12,xx+98,yy+27),fill=(*c,255),outline=(255,255,255,240),width=3)
 elif key=='cloud':
  for cx,cy,r,c in [(x+132,y+124,50,cols[0]),(x+196,y+117,65,cols[2]),(x+95,y+156,44,cols[1])]:
   d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(*c,230))
  d.rounded_rectangle((x+77,y+146,x+248,y+199),radius=22,fill=(*cols[0],245))
 elif key=='security':
  pts=[(x+155,y+58),(x+239,y+89),(x+227,y+177),(x+155,y+214),(x+87,y+177),(x+73,y+89)]
  d.polygon(pts,fill=(*cols[0],215),outline=(255,255,255,235),width=5)
  d.line([(x+122,y+143),(x+148,y+166),(x+191,y+117)],fill=(255,255,255,255),width=12,joint='curve')
 elif key=='hackathon':
  d.ellipse((x+99,y+79,x+227,y+206),fill=(*cols[1],232),outline=(255,255,255,255),width=5)
  d.line((x+160,y+146,x+160,y+93),fill=(*cols[0],255),width=9)
  d.line((x+160,y+146,x+201,y+165),fill=(*cols[2],255),width=9)


def curved_bg(im,color,from_xy,to_xy,phase=0):
 d=ImageDraw.Draw(im,'RGBA'); x0,y0=from_xy;x1,y1=to_xy
 pts=curve_points((x0,y0),(x0+300,y0-220),(x1-300,y1+220),(x1,y1),80)
 d.line(pts,fill=(*hexrgb(color),17),width=115,joint='curve')


def arch(name):
    """Source-backed, grid-aligned desktop architecture preview."""
    from v6_artwork import paint_architecture
    path, geometry = paint_architecture(name, REF.TEMPLATES[name], THEMES[name],
                                       ARCH/(name+'.png'), node_icon, shape_theme)
    return Path(path), geometry


def hero(name):
    """Source-backed and internally centered README banner preview."""
    from v6_artwork import paint_banner
    path, geometry = paint_banner(name, REF.TEMPLATES[name], THEMES[name],
                                  HERO/(name+'.png'), shape_theme)
    return Path(path), geometry

def contact(paths,out,thumb=(690,346),cols=2):
 rows=math.ceil(len(paths)/cols)
 sheet=Image.new('RGB',(thumb[0]*cols,(thumb[1]+36)*rows),(238,239,237))
 g=ImageDraw.Draw(sheet)
 for i,p in enumerate(paths):
  with Image.open(p) as im:
   img=im.copy();img.thumbnail(thumb,Image.Resampling.LANCZOS)
  x=(i%cols)*thumb[0];y=(i//cols)*(thumb[1]+36)
  sheet.paste(img,(x,y))
  label(g,x+12,y+thumb[1]+7,p.stem.upper(),17,(33,42,57),True,True)
 sheet.save(out,optimize=True)


def run(names):
 manifest={'version':'ai-workflow-readme-v6','architecture':{},'banners':{}}
 for name in names:
  p,arch_geom=arch(name);h,hero_geom=hero(name)
  manifest['architecture'][name]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'arrows':arch_geom['arrows'],'layout':arch_geom}
  manifest['banners'][name]={'path':str(h),'sha256':hashlib.sha256(h.read_bytes()).hexdigest(),'layout':hero_geom}
  print('RENDERED',name, p.stat().st_size,h.stat().st_size, 'bezier arrows',len(arch_geom['arrows']),flush=True)
 (BASE/'v6-render-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__=='__main__':
 import sys
 names=['main'] if '--pilot' in sys.argv else list(REF.TEMPLATES)
 run(names)
