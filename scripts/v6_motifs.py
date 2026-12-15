#!/usr/bin/env python3
"""Optically centered, source-specific UI artwork for the eleven AI Workflow packs.

Core constraint: center the *painted foreground*, not merely its outer panel.
The panel and foreground are separate layers so a background frame can no
longer hide an off-center cloud, icon, phone stack, graph, or data cylinder.
Only source-backed static illustrations are generated.
"""
from __future__ import annotations
from PIL import Image, ImageDraw
from math import atan2, cos, sin

SIZE=(320,240)
CANVAS_CENTER=(SIZE[0]/2,SIZE[1]/2)


def rgb(value):
    return tuple(bytes.fromhex(value.lstrip('#')))


def blend(a,b,t):
    return tuple(round(x*(1-t)+y*t) for x,y in zip(a,b))


def foreground(name,colors):
    """Render the visible category glyph to a fully transparent layer."""
    a,b,c,d=map(rgb,colors)
    ink=(33,45,65,255)
    white=(255,255,253,255)
    layer=Image.new('RGBA',SIZE,(0,0,0,0))
    g=ImageDraw.Draw(layer,'RGBA')

    if name=='cloud':
        # Match the user-approved geometry: three balanced overlapping discs,
        # plus a blue pill with equal left/right margins around the group.
        g.ellipse((65,69,164,168),fill=(*a,255))
        g.ellipse((126,35,262,171),fill=(*c,255))
        g.ellipse((60,131,135,206),fill=(*b,255))
        g.rounded_rectangle((67,161,253,207),radius=23,fill=(*a,255))

    elif name=='3d':
        # Correct isometric cube: centered vertices, equal left/right faces.
        top=[(159,43),(242,91),(159,139),(76,91)]
        left=[(76,91),(159,139),(159,217),(76,170)]
        right=[(159,139),(242,91),(242,170),(159,217)]
        g.polygon(left,fill=(*a,255))
        g.polygon(right,fill=(*b,255))
        g.polygon(top,fill=(*c,255))
        for part in (top,left,right):
            g.line(part+[part[0]],fill=(255,255,255,117),width=3,joint='curve')

    elif name=='game':
        # A physical 3D die over a controller. Distinct solid facets and
        # input buttons make this more specific than a generic app icon.
        top=[(160,29),(208,54),(160,78),(112,54)]
        left=[(112,54),(160,78),(160,123),(112,98)]
        right=[(160,78),(208,54),(208,98),(160,123)]
        g.polygon(left,fill=(*a,255))
        g.polygon(right,fill=(*c,255))
        g.polygon(top,fill=(*b,255))
        for face in (top,left,right):
            g.line(face+[face[0]],fill=(255,255,255,143),width=3,joint='curve')
        g.rounded_rectangle((56,120,264,197),radius=26,fill=(*a,255),outline=white,width=4)
        g.rounded_rectangle((88,148,138,160),radius=5,fill=white)
        g.rounded_rectangle((107,129,119,179),radius=5,fill=white)
        g.ellipse((196,140,215,159),fill=(*b,255),outline=white,width=2)
        g.ellipse((216,158,235,177),fill=(*c,255),outline=white,width=2)

    elif name in ('main','dev'):
        nodes=([(85,124),(160,67),(237,124),(160,184)] if name=='main' else
               [(91,88),(227,88),(91,169),(227,169)])
        links=([(0,1),(1,2),(2,3),(3,0),(1,3)] if name=='main' else
               [(0,2),(0,1),(1,3),(2,3)])
        for i,j in links:g.line((nodes[i],nodes[j]),fill=(*a,190),width=9,joint='curve')
        for i,(x,y) in enumerate(nodes):
            g.ellipse((x-18,y-18,x+18,y+18),fill=(*[a,b,c,d][i],255),outline=white,width=4)
        g.ellipse((151,114,169,132),fill=ink)

    elif name=='ai-research':
        g.rounded_rectangle((67,49,253,203),radius=14,fill=white,outline=(*a,255),width=5)
        for y in (84,116,148,180):g.line((80,y,241,y),fill=(202,212,222,170),width=2)
        for x in (113,153,193,233):g.line((x,62,x,190),fill=(217,223,228,170),width=2)
        pts=[(81,166),(119,148),(153,158),(192,103),(233,83)]
        g.line(pts,fill=(*a,255),width=8,joint='curve')
        for i,(x,y) in enumerate(pts):
            g.ellipse((x-8,y-8,x+8,y+8),fill=(*[a,b,c,d,a][i],255),outline=white,width=3)

    elif name=='backend-data':
        # One centralized relational store — avoids three discs drifting right.
        x0,x1=90,230
        g.rounded_rectangle((x0,78,x1,194),radius=20,fill=(*a,255))
        for y in (83,128,175):
            tone=c if y==83 else b if y==128 else a
            g.ellipse((x0,y-20,x1,y+20),fill=(*tone,255),outline=white,width=3)
        g.line((x0+12,128,x1-12,128),fill=(*a,150),width=3)

    elif name=='design-media':
        g.rounded_rectangle((79,97,241,203),radius=15,fill=(*a,255))
        g.polygon([(144,122),(144,180),(200,151)],fill=white)
        g.polygon([(72,80),(245,52),(252,85),(79,113)],fill=(*b,255))
        for k in range(4):
            x=94+k*37
            g.line((x,77,x+15,101),fill=ink,width=5)

    elif name=='mobile':
        # Equal weight in the overlapping pair, stack centroid optically centered.
        g.rounded_rectangle((76,66,166,202),radius=21,fill=ink)
        g.rounded_rectangle((84,76,158,190),radius=14,fill=white)
        g.rounded_rectangle((94,99,149,151),radius=10,fill=(*a,255))
        g.rounded_rectangle((157,48,249,187),radius=21,fill=ink)
        g.rounded_rectangle((165,58,241,175),radius=14,fill=white)
        g.rounded_rectangle((175,84,231,136),radius=10,fill=(*b,255))
        for x,y in [(121,181),(204,165)]:g.ellipse((x-4,y-4,x+4,y+4),fill=(145,152,172,255))

    elif name=='security':
        path=[(160,42),(239,79),(226,164),(160,211),(94,164),(81,79)]
        g.polygon(path,fill=(*a,255))
        g.line(path+[path[0]],fill=white,width=5,joint='curve')
        g.line([(123,132),(150,159),(200,104)],fill=white,width=15,joint='curve')

    elif name=='hackathon':
        # Centered timebox + podium, not a floating clock off-axis.
        g.ellipse((99,47,221,169),fill=(*b,255),outline=white,width=5)
        g.line((160,109,160,66),fill=(*a,255),width=8)
        g.line((160,109,198,126),fill=ink,width=8)
        g.rounded_rectangle((132,173,188,191),radius=6,fill=(*a,255))
        g.rounded_rectangle((113,193,207,205),radius=6,fill=(*c,255))

    elif name=='web':
        g.rounded_rectangle((62,58,258,201),radius=16,fill=white,outline=(*a,255),width=6)
        g.rounded_rectangle((71,67,249,90),radius=7,fill=(*a,255))
        for i in range(3):g.ellipse((80+i*15,74,88+i*15,82),fill=white)
        g.rounded_rectangle((82,109,180,162),radius=11,fill=(*c,255))
        g.rounded_rectangle((191,109,239,162),radius=11,fill=(*b,255))
        g.rounded_rectangle((82,175,238,184),radius=4,fill=(*a,150))

    else:raise KeyError('unsupported skill category: '+str(name))
    return layer


def centroid_from_alpha(image):
    """Alpha-mass center (not the bounding-box center). Transparent ignored."""
    channel=image.getchannel('A')
    bbox=channel.getbbox()
    if bbox is None:raise AssertionError('no foreground pixels')
    crop=channel.crop(bbox)
    weight=0;sumx=0;sumy=0
    # Numeric alpha-mass: visible overlapping strokes influence visual balance.
    raw=crop.tobytes()
    w,h=crop.size
    for pos,alpha in enumerate(raw):
        if alpha<=3:continue
        x=pos%w;y=pos//w
        weight+=alpha;sumx+=alpha*(bbox[0]+x+.5);sumy+=alpha*(bbox[1]+y+.5)
    if weight<=0:raise AssertionError('empty mass')
    return (sumx/weight,sumy/weight),bbox


def center_subject(subject, safe=(39,30,281,210)):
    """Resize and translate until its *actual colored mass* is centered.

    A generous safe area prevents a correctly-centered centroid from touching
    the mint tile's borders. When needed, shrink; never just clamp one side.
    """
    mask=subject.getchannel('A');bbox=mask.getbbox()
    if not bbox:raise AssertionError('empty subject')
    subject=subject.crop(bbox)
    width=safe[2]-safe[0];height=safe[3]-safe[1]
    scale=min(width/subject.width,height/subject.height,1.18)
    subject=subject.resize((max(1,round(subject.width*scale)),max(1,round(subject.height*scale))),Image.Resampling.LANCZOS)
    # Use the *rescaled* foreground centroid to choose the actual placement.
    (cx,cy),_=centroid_from_alpha(subject)
    targetx,targety=CANVAS_CENTER
    dx=round(targetx-cx);dy=round(targety-cy)
    # If centering would violate safe margins, uniformly shrink further.
    for iteration in range(14):
        x0=dx;y0=dy
        if safe[0]<=x0 and safe[1]<=y0 and x0+subject.width<=safe[2] and y0+subject.height<=safe[3]:break
        factor=.96
        subject=subject.resize((max(1,round(subject.width*factor)),max(1,round(subject.height*factor))),Image.Resampling.LANCZOS)
        (cx,cy),_=centroid_from_alpha(subject)
        dx=round(targetx-cx);dy=round(targety-cy)
    else:raise AssertionError('could not center foreground with safe margins')
    output=Image.new('RGBA',SIZE,(0,0,0,0))
    output.alpha_composite(subject,(dx,dy))
    actual,visible=centroid_from_alpha(output)
    drift=(actual[0]-targetx,actual[1]-targety)
    if max(abs(drift[0]),abs(drift[1]))>1.5:raise AssertionError(('optical center drift',drift))
    margins=(visible[0],visible[1],SIZE[0]-visible[2],SIZE[1]-visible[3])
    if min(margins)<15:raise AssertionError(('unsafe visible margins',margins))
    return output,{'visual_center':list(actual),'desired_center':list(CANVAS_CENTER),
                   'error':list(drift),'foreground_bbox':list(visible),
                   'margins':list(margins),'scale':round(scale,4),'safe_box':list(safe)}


def render_tile(name,colors):
    """Symmetric panel + separately optical-centered transparent foreground."""
    foreground_layer,info=center_subject(foreground(name,colors))
    tile=Image.new('RGBA',SIZE,(0,0,0,0))
    d=ImageDraw.Draw(tile,'RGBA')
    color=rgb(colors[3]);stroke=blend(color,(77,153,142),.45)
    fill=blend(color,(246,253,247),.77)
    d.rounded_rectangle((3,3,317,237),radius=42,fill=(*fill,255),outline=(*stroke,255),width=4)
    # Inner guide remains perfectly concentric with the outer panel.
    d.rounded_rectangle((17,17,303,223),radius=31,outline=(*blend(color,(255,255,255),.62),175),width=2)
    tile.alpha_composite(foreground_layer)
    info.update({'tile_bbox':[3,3,317,237],'tile_center':[160,120], 'category':name})
    return tile,info


def render_stage_tile(index,accent):
    """Stage badge with glyph centered independently of its rounded background."""
    if index not in (0,1,2,3):raise ValueError(index)
    background=Image.new('RGBA',(72,72),(0,0,0,0))
    d=ImageDraw.Draw(background,'RGBA')
    shade=blend(rgb(accent),(255,255,255),.69)
    d.rounded_rectangle((2,2,70,70),radius=18,fill=(*shade,255),outline=(*rgb(accent),255),width=3)
    foreground=Image.new('RGBA',(72,72),(0,0,0,0))
    g=ImageDraw.Draw(foreground,'RGBA')
    a=(*rgb(accent),255)
    if index==0:
        for k in range(3):
            y=19+k*15
            g.ellipse((17,y-3,24,y+4),fill=a)
            g.rounded_rectangle((29,y-2,56,y+3),radius=2,fill=a)
    elif index==1:
        points=[(36,17),(18,48),(54,48)]
        for i,j in ((0,1),(0,2),(1,2)):
            g.line((points[i],points[j]),fill=a,width=5)
        for x,y in points:
            g.ellipse((x-6,y-6,x+6,y+6),fill=a)
    elif index==2:
        for x,y in ((18,25),(30,19),(42,25)):
            g.rounded_rectangle((x,y,x+15,y+29),radius=5,fill=a)
    else:
        g.ellipse((14,14,58,58),outline=a,width=5)
        g.line(((23,36),(32,45),(50,25)),fill=a,width=6,joint='curve')
    (cx,cy),bbox=centroid_from_alpha(foreground)
    subject=foreground.crop(bbox)
    safe=(12,12,60,60)
    k=min((safe[2]-safe[0])/subject.width,(safe[3]-safe[1])/subject.height,1.25)
    subject=subject.resize((round(subject.width*k),round(subject.height*k)),Image.Resampling.LANCZOS)
    for _ in range(18):
        (cx,cy),_=centroid_from_alpha(subject)
        xx=round(36-cx);yy=round(36-cy)
        if xx>=safe[0] and yy>=safe[1] and xx+subject.width<=safe[2] and yy+subject.height<=safe[3]:
            break
        subject=subject.resize((max(1,round(subject.width*.95)),max(1,round(subject.height*.95))),Image.Resampling.LANCZOS)
    else:
        raise AssertionError('stage icon motif cannot be centered '+str(index))
    layer=Image.new('RGBA',(72,72),(0,0,0,0));layer.alpha_composite(subject,(xx,yy))
    (ox,oy),bbox=centroid_from_alpha(layer)
    if max(abs(ox-36),abs(oy-36))>1.2:raise AssertionError(('badge motif drift',index,ox,oy))
    background.alpha_composite(layer)
    return background,{'index':index,'center':[ox,oy],'target':[36,36],
                       'error':[ox-36,oy-36],'bbox':list(bbox)}
