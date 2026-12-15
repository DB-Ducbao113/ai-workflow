#!/usr/bin/env python3
"""Canonical content templates and reproducible V6 README artwork entrypoint."""
from __future__ import annotations

TEMPLATES={
 'main':('CORE OPERATING MODEL','#70DCFF','FROM A USER REQUEST TO VERIFIED DELIVERY',
  [('INTAKE & SPEC','Capture task scope','Constraints · acceptance'),('ORCHESTRATION','Assign gate owners','Dependencies · checkpoints'),('IMPLEMENTATION','Execute scoped work','Core roles + specialists'),('REVIEW & RELEASE','Validate actual evidence','User authority · rollback')],
  [('GOVERNANCE','10 canonical roles','Review · security · scope'),('PLUG-IN LAYER','11 pinned source packs','114 specialist capabilities'),('EVIDENCE LAYER','Real tests and visual proof','PASS / BLOCKED / NOT_RUN')]),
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
 'game':('GAME / 3D DEVELOPMENT','#B3B2F4','FROM PLAYABLE RULES TO REAL 3D GAMEPLAY',
  [('DESIGN LOOP','Define player decisions','GDD · mechanics · balance'),('RULES & 3D','Build real playable systems','State · GLB · camera'),('FEEDBACK','Show every consequence','HUD · animation · VFX'),('PLAYTEST','Prove real input-to-result','Desktop · touch · replay')],
  [('AUTHORITATIVE GAME','State · turns · events','Rules never owned by VFX'),('REAL 3D RUNTIME','Cards · worlds · material','Physics · input · camera'),('EVIDENCE & QUALITY','Complete match and device QA','Motion · clarity · GPU budget')]),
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


def main():
    from readme_v6_render import run
    from readme_v6_audit import export_audits

    run(list(TEMPLATES))
    export_audits()


if __name__ == "__main__":
    main()
