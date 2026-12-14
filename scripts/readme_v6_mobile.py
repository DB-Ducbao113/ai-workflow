#!/usr/bin/env python3
"""Aligned 900x1920 portrait reflow, independent of the desktop raster.
All names and captions originate from shared core architecture templates.
"""
from __future__ import annotations
from pathlib import Path
import hashlib, importlib.util, json, math
from PIL import Image,ImageDraw
import v6_artwork as art

ROOT=Path(__file__).resolve().parents[1] / 'assets/readme'
SPEC=importlib.util.spec_from_file_location('v6_shared',Path(__file__).resolve().parent/'readme_v6_render.py')
m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
OUT=ROOT/'architecture-mobile';OUT.mkdir(parents=True,exist_ok=True)
W,H=900,1920
X=70;CARD_W=760;CARD_H=182
STAGE_YS=(325,578,831,1084)
SUP_YS=(1411,1544,1677)
SUP_H=118

def render(name):
    title,_,subtitle,stages,systems=m.REF.TEMPLATES[name];palette=m.THEMES[name]
    image=Image.new('RGBA',(W,H),(251,249,244,255));art.background(image,sum(name.encode())+53)
    d=ImageDraw.Draw(image,'RGBA')
    d.rounded_rectangle((70,46,368,94),radius=23,fill=(*art.rgb(palette[0]),247))
    art.text(d,(94,58),'AI WORKFLOW / MOBILE',19,True,art.badge_ink(palette[0]),True)
    status=f'{name.upper()} / SYSTEM MAP'
    art.text(d,(831-art.text_width(d,status,16,True,True),58),status,16,True,art.GREY,True)
    # One type baseline for every domain, shrink font only when heading genuinely long.
    heading=title.replace(' / ','  /  ')
    size=art.fit_size(d,heading,770,42,29,True)
    art.text(d,(72,134),heading,size,True)
    subsize=art.fit_size(d,subtitle,770,18,14,True)
    art.text(d,(75,214),subtitle,subsize,True,art.GREY,True)
    art.text(d,(74,281),'EXECUTION JOURNEY   /   01  →  02  →  03  →  04',16,True,(72,88,105),True)
    flows=[]
    for i in range(3):
        previous_bottom=STAGE_YS[i]+CARD_H
        next_top=STAGE_YS[i+1]
        cx=X+CARD_W//2
        p0=(cx,previous_bottom+14);p1=(cx,next_top-16)
        # Symmetric cubic tangents with small excursion in a reserved 74px lane.
        c1=(cx+12 if i%2==0 else cx-12,p0[1]+14)
        c2=(cx,p1[1]-14)
        flows.append(art.ribbon(image,p0,c1,c2,p1,palette[i],i+1,i+2,'down',9,17))
    cards=[]
    for i,((code,action,detail),y) in enumerate(zip(stages,STAGE_YS)):
        rect=(X,y,X+CARD_W,y+CARD_H)
        art.card_shadow(image,rect,11,31,3,8)
        d=ImageDraw.Draw(image,'RGBA');a=art.rgb(palette[i])
        d.rounded_rectangle((X+4,y+7,X+CARD_W+4,y+CARD_H+10),radius=22,fill=(*a,141))
        d.rounded_rectangle(rect,radius=23,fill=(255,255,254,253),outline=(*a,207),width=3)
        # Dedicated number tile aligned with heading/action block, not floating at random.
        tile=(X+20,y+32,X+114,y+126)
        d.rounded_rectangle(tile,radius=20,fill=(*art.pale(palette[i],.67),255))
        art.text(d,(X+43,y+58),f'{i+1:02}',31,True,art.accent_ink(palette[i]),True)
        icon_box=(X+CARD_W-78,y+25,X+CARD_W-24,y+79)
        ico=art.miniature_icon(image,icon_box,i,palette[i],m.node_icon)
        textx=X+141
        code_size=art.fit_size(d,code,CARD_W-260,31,20,True)
        art.text(d,(textx,y+27),code,code_size,True)
        d.line((textx,y+85,X+CARD_W-129,y+85),fill=(*a,181),width=3)
        action_size=art.fit_size(d,action,CARD_W-194,23,18)
        detail_size=art.fit_size(d,detail,CARD_W-194,19,16)
        art.text(d,(textx,y+97),action,action_size,color=(77,88,106))
        art.text(d,(textx,y+136),detail,detail_size,color=(110,122,136))
        cards.append({'rect':list(rect),'numberTile':list(tile),'icon':ico,'titleAnchor':[textx,y+27],
                      'actionAnchor':[textx,y+97],'detailAnchor':[textx,y+136]})
    d=ImageDraw.Draw(image,'RGBA')
    art.text(d,(72,1351),'CROSS-CUTTING TECHNICAL LAYERS',17,True,(72,88,105),True)
    support_geom=[]
    for i,((layer,desc,detail),y) in enumerate(zip(systems,SUP_YS)):
        rect=(X,y,X+CARD_W,y+SUP_H)
        art.card_shadow(image,rect,9,22,3,6)
        d=ImageDraw.Draw(image,'RGBA');a=art.rgb(palette[i])
        d.rounded_rectangle(rect,radius=19,fill=(255,255,254,252),outline=(217,222,227,250),width=2)
        d.rounded_rectangle((X+21,y+15,X+30,y+101),radius=5,fill=(*a,248))
        maxwidth=CARD_W-102
        fs=[art.fit_size(d,layer,maxwidth,19,15,True),
            art.fit_size(d,desc,maxwidth,24,17,True),
            art.fit_size(d,detail,maxwidth,18,14)]
        art.text(d,(X+53,y+15),layer,fs[0],True,art.accent_ink(palette[i]),True)
        art.text(d,(X+53,y+48),desc,fs[1],True)
        art.text(d,(X+53,y+86),detail,fs[2],color=(108,121,134))
        support_geom.append({'rect':list(rect),'anchors':[[X+53,y+15],[X+53,y+48],[X+53,y+86]],'sizes':fs})
    d=ImageDraw.Draw(image,'RGBA')
    d.line((70,1843,830,1843),fill=(106,119,136,108),width=2)
    art.text(d,(74,1862),'MOBILE DESIGN SCHEMATIC / NOT LIVE TEST EVIDENCE',13,mono=True,color=(109,124,141))
    output=OUT/(name+'.png');image.convert('RGB').save(output,optimize=True)
    return output,{'canvas':[W,H],'cards':cards,'layers':support_geom,'arrows':flows,'stageY':list(STAGE_YS),'controlY':list(SUP_YS)}

if __name__=='__main__':
    manifest=json.loads((ROOT/'v6-render-manifest.json').read_text())
    manifest['mobileArchitecture']={}
    for key in m.REF.TEMPLATES:
        path,geometry=render(key)
        manifest['mobileArchitecture'][key]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                                              'arrows':geometry['arrows'],'layout':geometry}
        print('PORTRAIT V6',key,path.stat().st_size,flush=True)
    m.contact([OUT/(k+'.png') for k in m.REF.TEMPLATES],ROOT/'mobile-contact.png',thumb=(360,768))
    (ROOT/'v6-render-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
