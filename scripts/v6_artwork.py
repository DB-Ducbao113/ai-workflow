#!/usr/bin/env python3
"""Unified V6 README image alignment system.

Every important position is derived from the layout grid rather than a one-off
absolute adjustment. Images are static architecture schematics, not live telemetry.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import hashlib, math, random

W,H=1920,960
BG=(250,248,244); INK=(28,40,60); GREY=(89,103,123)
def font_path(*paths):
    for path in paths:
        if Path(path).is_file():
            return path
    raise RuntimeError("No matching system fonts available for V6 rendering")


FONT_BOLD=font_path('/System/Library/Fonts/Supplemental/Arial Bold.ttf',
                    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
FONT_REG=font_path('/System/Library/Fonts/Supplemental/Arial.ttf',
                   '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
FONT_MONO=font_path('/System/Library/Fonts/Menlo.ttc',
                    '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
_FONT={}
def ft(size,bold=False,mono=False):
    key=(size,bold,mono)
    if key not in _FONT:_FONT[key]=ImageFont.truetype(FONT_MONO if mono else FONT_BOLD if bold else FONT_REG,size)
    return _FONT[key]
def rgb(s):return tuple(bytes.fromhex(s.removeprefix('#')))
def pale(h,amount=.83):return tuple(round(x*(1-amount)+255*amount) for x in rgb(h))
def accent_ink(h):return tuple(round(rgb(h)[i]*.27+INK[i]*.73) for i in range(3))
def _luminance(c):
    channels=[v/255 for v in c]
    linear=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in channels]
    return .2126*linear[0]+.7152*linear[1]+.0722*linear[2]
def contrast(a,b):
    aa,bb=sorted((_luminance(a),_luminance(b)),reverse=True)
    return (aa+.05)/(bb+.05)
def badge_ink(h):
    background=rgb(h)
    return ((255,255,255) if contrast((255,255,255),background)>=4.5 else
            (12,23,34) if contrast((12,23,34),background)>=4.5 else (4,6,12))

def text(d,xy,s,size=20,bold=False,color=INK,mono=False):
    d.text(xy,s,font=ft(size,bold,mono),fill=color)
def text_width(d,s,size,bold=False,mono=False):return d.textlength(s,font=ft(size,bold,mono))
def fit_size(d,s,area,maxsize=30,minsize=16,bold=False):
    for size in range(maxsize,minsize-1,-1):
        if text_width(d,s,size,bold)<=area:return size
    raise AssertionError(f'text does not fit: {s} ({area}px)')

def background(image,seed):
    d=ImageDraw.Draw(image,'RGBA');rng=random.Random(seed)
    w,h=image.size
    d.ellipse((w-225,-260,w+108,114) if w<=900 else (w-265,-168,w+97,180),
              fill=(214,212,248,60))
    d.ellipse((-120,h-170,178,h+168),fill=(255,196,154,41))
    # Grain only in empty background, never a denser grid across text.
    for _ in range(70):
        x=rng.randrange(14,w-14);y=rng.randrange(35,h-20)
        d.ellipse((x,y,x+1,y+1),fill=(59,64,79,20))

def card_shadow(image,rect,blur=15,alpha=43,dx=7,dy=11):
    shadow=Image.new('RGBA',image.size,(0,0,0,0));s=ImageDraw.Draw(shadow,'RGBA')
    x0,y0,x1,y1=rect
    s.rounded_rectangle((x0+dx,y0+dy,x1+dx,y1+dy),radius=25,fill=(37,43,65,alpha))
    image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(blur)))

def motif(image,box,name,palette,drawer):
    """Place a genuinely centered foreground, not a centered outer panel.

    IMPORTANT: in V5 the panel was centered but the visible circles/objects
    were drawn off-axis. V6 measures colored pixels independently of the tile.
    """
    from v6_motifs import render_tile
    icon,measure=render_tile(name,palette)
    x0,y0,x1,y1=box
    width=x1-x0;height=y1-y0
    # Preserving the tile aspect ratio protects circle shapes from distortion.
    icon.thumbnail((width,height),Image.Resampling.LANCZOS)
    x=x0+(width-icon.width)//2
    y=y0+(height-icon.height)//2
    if not (x0<=x and y0<=y and x+icon.width<=x1 and y+icon.height<=y1):
        raise AssertionError('icon tile clips its approved slot')
    image.alpha_composite(icon,(x,y))
    # Convert original tile and subject coordinates to host canvas coordinates.
    fx=icon.width/320;fy=icon.height/240
    cc=measure['visual_center']
    local_center=[x+fx*cc[0],y+fy*cc[1]]
    target_center=[(x0+x1)/2,(y0+y1)/2]
    if max(abs(local_center[i]-target_center[i]) for i in (0,1))>2.0:
        raise AssertionError(('foreground optical misalignment',name,local_center,target_center))
    subject_bbox=measure['foreground_bbox']
    subject_display=[x+fx*subject_bbox[0],y+fy*subject_bbox[1],
                     x+fx*subject_bbox[2],y+fy*subject_bbox[3]]
    return {'box':list(box),'painted_box':[x,y,x+icon.width,y+icon.height],
            'subject_bbox':list(subject_display),'subject_centroid':local_center,
            'target_center':target_center,'optical_error':[
                local_center[0]-target_center[0],local_center[1]-target_center[1]],
            'tile_relative_subject':measure,'center_method':'alpha_mass_foreground_only'}


def miniature_icon(im,box,index,palette,renderer):
    """Center both the stage glyph and its enclosing panel on their own axes."""
    from v6_motifs import render_stage_tile
    tile,metrics=render_stage_tile(index,palette)
    x0,y0,x1,y1=box
    tile.thumbnail((x1-x0,y1-y0),Image.Resampling.LANCZOS)
    x=x0+((x1-x0)-tile.width)//2
    y=y0+((y1-y0)-tile.height)//2
    if x<x0 or y<y0 or x+tile.width>x1 or y+tile.height>y1:
        raise AssertionError('stage badge tile clipped')
    im.alpha_composite(tile,(x,y))
    center=[x+(tile.width/72)*metrics['center'][0],y+(tile.height/72)*metrics['center'][1]]
    target=[(x0+x1)/2,(y0+y1)/2]
    if max(abs(center[i]-target[i]) for i in (0,1))>1.5:
        raise AssertionError('stage symbol visually off center')
    return {'slot':list(box),'painted_box':[x,y,x+tile.width,y+tile.height],
            'subject_centroid':center,'target_center':target,
            'optical_error':[center[0]-target[0],center[1]-target[1]],
            'glyph':metrics}


def bezier_pts(a,b,c,d,steps=90):
    for k in range(steps+1):
        t=k/steps;u=1-t
        yield (u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*d[0],
               u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*d[1])

def ribbon(im,source,c1,c2,tip,palette,src,dst,direction,width=13,head=21):
    points=list(bezier_pts(source,c1,c2,tip));path=[tuple(map(round,p)) for p in points]
    overlay=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(overlay,'RGBA')
    d.line([(x+3,y+6) for x,y in path],fill=(34,42,61,38),width=width+8,joint='curve')
    d.line(path,fill=(*rgb(palette),252),width=width+2,joint='curve')
    # Tiny specular highlight traces actual path; no detached line fragments.
    d.line([(x-1,y-2) for x,y in path],fill=(255,255,255,120),width=2,joint='curve')
    dx=points[-1][0]-points[-4][0];dy=points[-1][1]-points[-4][1];norm=math.hypot(dx,dy)
    assert norm>0
    ux,uy=dx/norm,dy/norm; bx,by=tip[0]-head*ux,tip[1]-head*uy
    d.polygon([tip,(bx-uy*head*.57,by+ux*head*.57),(bx+uy*head*.57,by-ux*head*.57)],fill=(*rgb(palette),255))
    im.alpha_composite(overlay)
    return {'from':src,'to':dst,'direction':direction,'start':list(source),'tip':list(tip),'c1':list(c1),'c2':list(c2),'stroke':width,'head':head}

# Source and visual semantics: 01 top left, 02 top right, 03 bottom right,
# 04 bottom left. Vertical/horizontal stage edges are intentional and aligned.
CARD_W=445;CARD_H=199;X_L=96;X_R=721;Y_T=321;Y_B=628
CARDS=((X_L,Y_T,X_L+CARD_W,Y_T+CARD_H),
       (X_R,Y_T,X_R+CARD_W,Y_T+CARD_H),
       (X_R,Y_B,X_R+CARD_W,Y_B+CARD_H),
       (X_L,Y_B,X_L+CARD_W,Y_B+CARD_H))
STAGE_CENTER_TOP=Y_T+CARD_H//2
STAGE_CENTER_BOTTOM=Y_B+CARD_H//2
ARROW_PATHS=(
 ((CARDS[0][2]+17,STAGE_CENTER_TOP),(623,STAGE_CENTER_TOP-23),
  (660,STAGE_CENTER_TOP+23),(CARDS[1][0]-18,STAGE_CENTER_TOP),'right'),
 ((X_R+CARD_W//2,Y_T+CARD_H+19),(X_R+CARD_W//2+18,Y_T+CARD_H+44),
  (X_R+CARD_W//2,Y_B-43),(X_R+CARD_W//2,Y_B-19),'down'),
 ((CARDS[2][0]-18,STAGE_CENTER_BOTTOM),(660,STAGE_CENTER_BOTTOM-23),
  (623,STAGE_CENTER_BOTTOM+23),(CARDS[3][2]+17,STAGE_CENTER_BOTTOM),'left'),
)
SUP_X=1248;SUP_W=588;SUP_H=148;SUP_YS=(321,511,701)


def stage(im,rect,stage,index,color,icon_drawer):
    x0,y0,x1,y1=rect;a=rgb(color)
    card_shadow(im,rect)
    d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((x0+4,y0+7,x1+4,y1+10),radius=25,fill=(*a,140))
    d.rounded_rectangle(rect,radius=24,fill=(255,255,254,255),outline=(*a,220),width=3)
    d.rounded_rectangle((x0+17,y0+16,x1-17,y0+65),radius=15,fill=(*pale(color,.73),255))
    text(d,(x0+31,y0+29),f'PHASE {index+1:02}',18,True,accent_ink(color),True)
    icon_box=(x1-77,y0+20,x1-29,y0+60)
    icon=miniature_icon(im,icon_box,index,color,icon_drawer)
    # All content uses exactly the same x=30 axis and shared baselines.
    desc=stage[0];size=fit_size(d,desc,CARD_W-61,29,21,True)
    text(d,(x0+30,y0+83),desc,size,True)
    d.line((x0+30,y0+123,x1-30,y0+123),fill=(*a,165),width=3)
    content=stage[1];sub=stage[2]
    font_action=fit_size(d,content,CARD_W-61,20,15)
    font_sub=fit_size(d,sub,CARD_W-61,17,14)
    text(d,(x0+30,y0+134),content,font_action,color=(75,87,105))
    text(d,(x0+30,y0+168),sub,font_sub,color=(108,119,134))
    return {'rect':list(rect),'header':[x0+17,y0+16,x1-17,y0+65],
            'icon':icon,'title_anchor':[x0+30,y0+83],
            'title_size':size,'action_anchor':[x0+30,y0+134],'detail_anchor':[x0+30,y0+168]}

def support(im,rect,layer,color):
    x0,y0,x1,y1=rect;a=rgb(color)
    card_shadow(im,rect,11,28,4,8)
    d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle(rect,radius=21,fill=(255,255,255,252),outline=(216,223,228,255),width=2)
    d.rounded_rectangle((x0+20,y0+20,x0+29,y1-20),radius=4,fill=(*a,242))
    title,desc,detail=layer;start=x0+49;maxw=SUP_W-84
    fs=[fit_size(d,title,maxw,20,16,True),fit_size(d,desc,maxw,23,17,True),fit_size(d,detail,maxw,17,14)]
    text(d,(start,y0+22),title,fs[0],True,accent_ink(color),True)
    text(d,(start,y0+61),desc,fs[1],True)
    text(d,(start,y0+104),detail,fs[2],color=(105,118,132))
    return {'rect':list(rect),'anchors':[[start,y0+22],[start,y0+61],[start,y0+104]],'sizes':fs}


def paint_architecture(name,content,palette,out,icon_drawer,motif_drawer):
    title,_,subtitle,stages,layers=content
    image=Image.new('RGBA',(W,H),(*BG,255));background(image,sum(name.encode()))
    d=ImageDraw.Draw(image,'RGBA')
    d.rounded_rectangle((81,46,388,88),radius=20,fill=(*rgb(palette[0]),246))
    text(d,(101,58),'AI WORKFLOW / SYSTEM MAP',17,True,badge_ink(palette[0]),True)
    text(d,(410,60),f'AI WORKFLOW  /  {name.upper()}',16,mono=True,color=GREY)
    # Header reserved until y=240, stage heading at y=267.
    heading=title.replace(' / ','  /  ')
    heading_size=fit_size(d,heading,1320,49,35,True)
    text(d,(81,114),heading,heading_size,True)
    text(d,(84,188),subtitle,fit_size(d,subtitle,1300,19,15,True),True,GREY,True)
    art=motif(image,(1521,34,1830,227),name,palette,motif_drawer)
    text(d,(85,270),'EXECUTION JOURNEY',18,True,(69,83,101),True)
    text(d,(1250,270),'SUPPORTING SYSTEMS',18,True,(69,83,101),True)
    d.line((1249,302,1834,302),fill=(103,115,132,73),width=2)
    flow=[]
    # Draw curves behind the stage cards, then exact cards on one common grid.
    for i,(p0,c1,c2,p1,direction) in enumerate(ARROW_PATHS):
        flow.append(ribbon(image,p0,c1,c2,p1,palette[i],i+1,i+2,direction))
    stage_geometry=[stage(image,CARDS[i],stages[i],i,palette[i],icon_drawer) for i in range(4)]
    support_geometry=[]
    for i,(ly,y) in enumerate(zip(layers,SUP_YS)):
        support_geometry.append(support(image,(SUP_X,y,SUP_X+SUP_W,y+SUP_H),ly,palette[i]))
    d=ImageDraw.Draw(image,'RGBA')
    d.line((82,899,1836,899),fill=(106,117,132,104),width=2)
    text(d,(83,919),'CONCEPT / NOT A LIVE RUNTIME SCREENSHOT',15,color=(115,125,140),mono=True)
    right=f'{name.upper()} / AI WORKFLOW'
    text(d,(1836-text_width(d,right,15,True,True),919),right,15,True,(115,125,140),True)
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
    image.convert('RGB').save(out,optimize=True)
    return str(out),{'canvas':[W,H],'cards':list(map(list,CARDS)),'stages':stage_geometry,'layers':support_geometry,'art':art,'arrows':flow}


def paint_banner(name,content,palette,out,motif_drawer):
    title,_,subtitle,stages,layers=content
    W0,H0=1600,540
    image=Image.new('RGBA',(W0,H0),(251,248,244,255));background(image,sum(name.encode())+17)
    d=ImageDraw.Draw(image,'RGBA')
    d.rounded_rectangle((76,46,288,89),radius=20,fill=(*rgb(palette[0]),247))
    text(d,(99,58),'AI WORKFLOW',21,True,badge_ink(palette[0]))
    text(d,(308,62),f'/  {name.upper()}',17,mono=True,color=GREY)
    short={'main':'CORE OPERATING MODEL','3d':'3D & SPATIAL PRODUCTION',
           'ai-research':'AI & RESEARCH','backend-data':'BACKEND & DATA',
           'cloud':'CLOUD & RELIABILITY','design-media':'DESIGN & MEDIA',
           'dev':'DEVELOPER TOOLS','game':'GAME DESIGN & 3D',
           'hackathon':'HACKATHON DELIVERY',
           'mobile':'MOBILE ENGINEERING','security':'SECURITY & TRUST',
           'web':'WEB EXPERIENCES'}[name]
    size=fit_size(d,short,855,61,43,True)
    text(d,(77,156),short,size,True)
    text(d,(79,271),subtitle,fit_size(d,subtitle,855,20,15,True),True,GREY,True)
    d.line((78,446,822,446),fill=(101,117,135,85),width=2)
    text(d,(80,467),'4 DELIVERY STAGES    /    3 SUPPORT LAYERS    /    VERIFIED HANDOFFS',
         16,True,(81,95,111),True)
    # Physical paper sculpture is centered by bounding box rather than by offsets.
    sculpture=(1036,103,1528,420)
    card_shadow(image,sculpture,20,45,9,13)
    d=ImageDraw.Draw(image,'RGBA')
    for i in range(2):
        inset=i*18
        rect=(sculpture[0]+inset,sculpture[1]+inset,
              sculpture[2]-inset,sculpture[3]-inset)
        d.rounded_rectangle(rect,radius=45-inset//2,
                            fill=(*pale(palette[i],.47),240),outline=(*rgb(palette[i]),199),width=3)
    art=motif(image,(1110,138,1450,393),name,palette,motif_drawer)
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
    image.convert('RGB').save(out,optimize=True)
    return str(out),{'canvas':[W0,H0],'sculpture':list(sculpture),'art':art,
                     'title_anchor':[77,156], 'subtitle_anchor':[79,271]}
