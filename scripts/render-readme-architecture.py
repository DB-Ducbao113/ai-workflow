#!/usr/bin/env python3
"""AI WORKFLOW architecture blueprint visual system — 11 source-backed panels.
Requires Pillow; single intentional design language; no invented runtime statuses.
"""
from __future__ import annotations
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import math,hashlib,json
from textwrap import wrap
W,H=1920,960
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/readme/architecture';OUT.mkdir(parents=True,exist_ok=True)
REG=next((p for p in ['/System/Library/Fonts/Supplemental/Arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'] if Path(p).is_file()),None)
BOLD=next((p for p in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if Path(p).is_file()),REG)
MONO=next((p for p in ['/System/Library/Fonts/Menlo.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'] if Path(p).is_file()),REG)
TEMPLATES={
 'main':('CORE OPERATING MODEL','#70DCFF','FROM A USER REQUEST TO VERIFIED DELIVERY',
  [('INTAKE & SPEC','Capture task scope','Constraints · acceptance'),('ORCHESTRATION','Assign gate owners','Dependencies · checkpoints'),('IMPLEMENTATION','Execute scoped work','Core roles + specialists'),('REVIEW & RELEASE','Validate actual evidence','User authority · rollback')],
  [('GOVERNANCE','10 canonical roles','Review · security · scope'),('PLUG-IN LAYER','10 pinned source packs','71 specialist capabilities'),('EVIDENCE LAYER','Real tests and visual proof','PASS / BLOCKED / NOT_RUN')]),
 '3d':('3D / SPATIAL PIPELINE','#BFA7FF','GEOMETRY TO CAMERA-READY DELIVERY',
  [('INPUT REFERENCES','Scale + source assets','Geometry · GIS · topology'),('MODEL & MATERIAL','Build editable scene','Mesh · UV · textures'),('RIG & CAMERA','Compose physical motion','Skeleton · lenses · timing'),('RENDER & QA','Review actual frames','Animation · export · scale')],
  [('SCENE GRAPH','Meshes · cameras · lights','Editable Blender/GLB assets'),('PRODUCTION LAYER','Character · terrain · previs','Frame and shot continuity'),('EVIDENCE GATE','Render settings + captures','Geometry and motion review')]),
 'ai-research':('AI / RESEARCH PIPELINE','#89E6B6','PRIMARY SOURCES TO REPEATABLE RESULTS',
  [('SOURCE REVIEW','Papers + baselines','Assumptions · provenance'),('METHOD DESIGN','Select the exact model','Units · dataset contracts'),('IMPLEMENTATION','Build bounded agents','Model APIs · controlled IO'),('EVALUATION','Check independent cases','Metrics · reproducibility')],
  [('RESEARCH ASSETS','Literature · methodology','Traceable origin and license'),('MODEL LAYER','Gemini · Claude · OpenAI','Tool calls and agent state'),('PROOF LAYER','Golden cases · diagnostics','Error bars and limitations')]),
 'backend-data':('BACKEND / DATA ARCHITECTURE','#70DEC9','CONTRACTS, STATE AND FAILURE RECOVERY',
  [('API CONTRACT','Schema + auth boundaries','Request / response types'),('DOMAIN SERVICE','Process business rules','Idempotency · validation'),('PERSISTENCE','Store durable state','Transactions · migrations'),('INTEGRATION QA','Exercise real failures','Retries · rollback · trace')],
  [('REQUEST SURFACE','REST · webhooks · identity','Trust and rate-limit layer'),('DATA PLANE','Relations · queues · jobs','Integrity and retention'),('OPERATIONS','Telemetry · replay','Migration and recovery proof')]),
 'cloud':('CLOUD / RELIABILITY TOPOLOGY','#81B9FF','DEPLOYABLE SYSTEMS WITH CLEAR SLOS',
  [('WORKLOAD DESIGN','Map requirements','Environment · IAM'),('PROVISION','Build cloud resources','AWS · Azure · GCP · CF'),('OBSERVE','Collect real signals','Logs · metrics · alerts'),('RECOVER','Test resilience','Rollout · rollback · SLO')],
  [('CONTROL PLANE','IAM · secrets · policies','Approved infrastructure changes'),('DATA PLANE','Managed compute + storage','Networks · queues · edge'),('RELIABILITY','Alerts · on-call · restore','Failure mode evidence')]),
 'design-media':('DESIGN / MEDIA PRODUCTION','#FFAFC2','STORY, PERFORMANCE AND FINISHED VIDEO',
  [('STORY & SCRIPT','Define timed narrative','Voice · character bible'),('STORYBOARD','Block each shot','Camera · action · frames'),('PRODUCTION','Create actual motion','2D/3D · edit · sound'),('PICTURE LOCK','Check complete export','Captions · rights · approval')],
  [('DIRECTOR DESK','Shots · performance · timing','Previs and owner decisions'),('MEDIA TOOLCHAIN','fframes · source assets','Voice casting and Foley'),('FINAL REVIEW','Decoded AV + captions','Human audition and release rights')]),
 'dev':('DEVELOPER / SYSTEM MAP','#A6B8FF','UNDERSTAND DEPENDENCIES BEFORE PATCHING',
  [('MAP CODEBASE','Read actual symbols','Graphify dependency graph'),('ARCHITECTURE','Review boundaries','Archify system diagrams'),('IMPLEMENT','Change minimally','Scoped diffs + coding'),('REGRESSION','Verify behavior','Tests · trace · rollback')],
  [('SOURCE MODEL','Symbols · imports · owners','Grounded on target revision'),('DEVELOPMENT LAYER','Integrations · refactors','No silent unrelated edits'),('QUALITY GATE','Tests · review · evidence','Objective completion criteria')]),
 'hackathon':('HACKATHON / DELIVERY','#FFC584','BOUNDED SPRINT TO A DEMO-READY MVP',
  [('CHALLENGE','Extract judging criteria','Problem · timebox'),('MVP SCOPE','Cut nonessential work','Ownership · fallback'),('BUILD & TEST','Ship one full user path','Integration · device QA'),('DEMO','Rehearse real outcome','Backup · submission')],
  [('DECISION TRACK','Feasibility + scoring','No feature creep'),('SPRINT OPERATIONS','Timeboxes · blockers','Checkpoints and handoffs'),('SUBMISSION GATE','Evidence · live demo','Working fallback and artifacts')]),
 'mobile':('MOBILE / PLATFORM FLOW','#FFBE97','DEVICE-NATIVE UX THROUGH TESTED BUILDS',
  [('USER JOURNEY','Define platform flow','Navigation · permissions'),('INTERFACE DESIGN','Respect OS conventions','Accessibility · responsive'),('APP BUILD','Implement stable state','Flutter · persistence'),('DEVICE QA','Test real interactions','Simulator · lifecycle')],
  [('UI SYSTEM','Components · typography','Large text and touch targets'),('APP RUNTIME','State · sync · lifecycle','Offline and network handling'),('DEVICE EVIDENCE','iOS and Android captures','Permission and performance QA')]),
 'security':('SECURITY / TRUST MODEL','#FF9DAF','DEFENSIVE CONTROLS GROUNDED IN THREATS',
  [('ASSET REVIEW','Identify sensitive paths','Source · tokens · users'),('THREAT MODEL','Map trust boundaries','Impact · entry points'),('CONTROLS','Apply scoped defenses','IAM · provenance · audit'),('VERIFICATION','Test failure paths','Residual risks · response')],
  [('SOURCE SECURITY','Secrets · CI · supply chain','Permission and dependency audit'),('WEB DEFENSE','Access · origin · assets','No fake anti-copy guarantee'),('ASSURANCE','Finding · fix · evidence','Reproduce and recheck')]),
 'web':('WEB / EXPERIENCE ARCHITECTURE','#82E1F3','DESIGN TOKENS TO REAL BROWSER EVIDENCE',
  [('REFERENCE UX','Map screens + motion','Content · user flow'),('COMPONENTS','Build responsive layout','React · design system'),('INTERACTION','Animate real states','Scroll · parallax · focus'),('BROWSER QA','Inspect actual runtime','Desktop · mobile · a11y')],
  [('DESIGN LAYER','Components · typography','Stitch · layouts · motion'),('RUNTIME LAYER','React / Next · routing','Real network and events'),('OBSERVABILITY','Screenshots · web vitals','Console · UX regression')])
}

def rgb(s):return tuple(bytes.fromhex(s[1:]))
def mix(a,b,t):return tuple(round(i*(1-t)+j*t) for i,j in zip(a,b))
def font(sz,bold=False,mono=False):return ImageFont.truetype(MONO if mono else BOLD if bold else REG,sz)
def text_box(g,xy,text,max_width,size=25,bold=False,color=(231,239,251),lines=2):
 ft=font(size,bold)
 words=text.split(); arr=[];cur=''
 for word in words:
  trial=(cur+' '+word).strip()
  if g.textlength(trial,font=ft)>max_width and cur:
   arr.append(cur);cur=word
  else:cur=trial
 if cur:arr.append(cur)
 assert len(arr)<=lines,(text,arr,max_width)
 for i,line in enumerate(arr):g.text((xy[0],xy[1]+i*size*1.4),line,font=ft,fill=color)
 return len(arr)

def arrow(g,x0,y0,x1,y1,a,w=4,tip=15):
 # Strictly horizontal rightward arrow with 9px clearance from next node.
 assert x1-x0>=tip+5
 g.line((x0,y0,x1-tip,y1),fill=(*a,225),width=w)
 g.polygon([(x1,y1),(x1-tip,y1-tip*.56),(x1-tip,y1+tip*.56)],fill=(*a,235))

def render(name):
 line,accent,lead,stages,modules=TEMPLATES[name]
 a=rgb(accent);base=Image.new('RGB',(480,240));pix=base.load()
 for y in range(240):
  for x in range(480):
   u=x/480;v=y/240
   col=mix((8,14,27),(13,29,49),min(1,max(0,.1+u*.9)))
   glow=max(0,1-math.sqrt(((x-325)/275)**2+((y-82)/162.5)**2))
   col=mix(col,a,glow*.08)
   pix[x,y]=col
 base=base.resize((W,H),Image.Resampling.BICUBIC)
 layer=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(layer,'RGBA')
 for x in range(0,W,52):d.line((x,0,x,H),fill=(119,162,194,11))
 for y in range(0,H,52):d.line((0,y,W,y),fill=(119,162,194,11))
 d.rounded_rectangle((52,36,W-52,H-36),radius=24,outline=(*a,81),width=2)
 d.rectangle((53,37,W-53,42),fill=(*a,245))
 d.text((95,86),'AI WORKFLOW  /  ARCHITECTURE',font=font(22,True,True),fill=(*a,252))
 d.text((95,136),line,font=font(55,True),fill=(241,246,254,255))
 d.text((99,204),lead,font=font(23),fill=(167,195,221,255))
 d.rounded_rectangle((1512,84,1809,141),radius=13,fill=(*a,29),outline=(*a,98))
 d.text((1533,101),'SOURCE PACK  /  2026' if name!='main' else 'CANONICAL CORE  /  2026',font=font(18,True,True),fill=(*a,245))
 d.line((96,264,W-95,264),fill=(122,155,187,65),width=2)
 d.text((99,289),'EXECUTION PIPELINE',font=font(19,True,True),fill=(166,193,225,240))
 x0=100;gap=32;cw=399;top=339;bottom=574
 for i,(code,title,desc) in enumerate(stages):
  x=x0+i*(cw+gap);y=top
  d.rounded_rectangle((x+3,y+9,x+cw+3,bottom+9),radius=19,fill=(0,0,0,75))
  d.rounded_rectangle((x,y,x+cw,bottom),radius=19,fill=(22,37,56,245),outline=(*a,128 if i in (0,3) else 78),width=2)
  d.rounded_rectangle((x+20,y+20,x+83,y+61),radius=8,fill=(*a,48),outline=(*a,100))
  d.text((x+34,y+27),f'{i+1:02}',font=font(21,True,True),fill=(*a,255))
  d.text((x+101,y+32),f'STAGE {i+1:02}',font=font(16,True,True),fill=(161,180,201,255))
  d.line((x+20,y+80,x+cw-20,y+80),fill=(105,137,168,82),width=2)
  text_box(d,(x+21,y+102),code,cw-45,30,True,(241,248,255),2)
  text_box(d,(x+21,y+155),title,cw-45,23,False,(195,214,234),2)
  text_box(d,(x+21,y+194),desc,cw-45,20,False,(148,182,211),2)
  # Architectural accent stroke; never a fake progress indicator.
  d.rectangle((x+21,bottom-10,x+cw-21,bottom-7),fill=(*a,176))
  if i<3:arrow(d,x+cw+7,(y+bottom)//2,x+cw+gap-9,(y+bottom)//2,a,w=2,tip=9)
 d.text((99,629),'CONTROL SURFACES  /  CROSS-CUTTING SYSTEMS',font=font(19,True,True),fill=(167,198,226))
 mw=541;mg=36;my=681;mh=180
 for j,(title,first,second) in enumerate(modules):
  mx=100+j*(mw+mg)
  d.rounded_rectangle((mx,my,mx+mw,my+mh),radius=17,fill=(15,28,43,245),outline=(90,123,159,95),width=2)
  d.rectangle((mx+19,my+25,mx+24,my+142),fill=(*a,215))
  d.text((mx+42,my+21),title,font=font(21,True,True),fill=(*a,246))
  d.text((mx+42,my+64),first,font=font(24,True),fill=(232,241,254,253))
  d.text((mx+42,my+112),second,font=font(20),fill=(160,189,214,248))
  # short neutral registration marks, not arrows: these are cross-cutting inputs.
  d.line((mx+mw//2,my-12,mx+mw//2,my-2),fill=(111,153,194,99),width=2)
 d.text((99,893),'ARCHITECTURE SCHEMATIC   ·   NOT A LIVE RUNTIME SCREENSHOT',font=font(16,mono=True),fill=(125,154,183,255))
 d.text((1640,893),f'{name.upper()} / V1',font=font(16,True,True),fill=(*a,196))
 base=Image.alpha_composite(base.convert('RGBA'),layer).convert('RGB')
 p=OUT/(name+'.png');base.save(p,optimize=True)
 print('ARCH',name,p.stat().st_size)
 return p

if __name__=='__main__':
 for n in TEMPLATES:render(n)
 print('ARCHITECTURE IMAGES',len(TEMPLATES),'rendered')
