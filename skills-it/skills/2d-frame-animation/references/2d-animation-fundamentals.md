# Verified 2D animation references and practical application

## Primary instructional sources reviewed on 12 December 2026

- Toon Boom, [About the 12 Principles of Animation](https://helpcentre.toonboom.com/hc/en-ca/articles/57087608774931-About-the-12-Principles-of-Animation) and [Animation Principles](https://learn.toonboom.com/modules/animation-principles). Squash and stretch, anticipation, arcs, follow-through/overlap, timing and spacing create legible acted motion.
- Toon Boom, [Marked Drawings](https://learn.toonboom.com/modules/rough-animation/topic/about-marked-drawings1). Use key poses, breakdowns and in-betweens with spacing appropriate to the action.
- Adobe, [Frame-by-frame animation](https://helpx.adobe.com/animate/desktop/animation/frame-by-frame-animation.html). Onion skinning shows neighboring drawings while posing each frame.
- Adobe, [Motion tween animation](https://helpx.adobe.com/animate/desktop/animation/motion-tween-animation.html). Interpolated 2D symbol positions and shapes may automate in-betweens but do not by themselves imply full character acting.
- Rive, [2D character animation](https://rive.app/use-cases/character-animation). Bones, meshes and constraints support independent articulated pieces; their existence cannot be inferred from flattened sprite images.
- Clip Studio Paint, [12 Principles of Animation](https://www.clipstudio.net/en/animation/12-principles/). Slow-in/out is the spacing of consecutive poses along meaningful arcs, not an added glow effect.

## Applied NOVA-07 failure

NOVA-07 V6 had 1,011 distinct frames and correct H.264/AAC timestamps, but most characters and hardware were static cards with particles and gentle camera movement. Character action was insufficient. The correction is animated, painted 2D cutouts: independently controlled head/arm, foot-anchored body compression/stretch, pose anticipation and delayed response; hardware gains actual tilt/squash, port/LED feedback and screen status.

## Scene acting contract

| Subject | Anticipation | Extreme | Follow-through |
| --- | --- | --- | --- |
| NOVA surprised at network failure | Head/body dip | Head lifts, face reacts | Hair and hand settle afterward |
| Smartphone connects to Wi-Fi | Device leans back | Tilts toward router | Screen icon progresses |
| Network switch sends packet | Chassis compresses | Active port changes | Server LED follows |
| NOVA checks connectivity | Hand prepares gesture | Points/acknowledges action | Body and accessory settle |

Each action must be present in actual rendered **consecutive frames**. Main actors and equipment must remain recognizable at phone-view size and avoid touching text. Keyframe and in-between checks precede publication QA.

## Distinguish drawing techniques

Frame-by-frame drawn means new drawings or in-betweens are intentionally rendered for the action. Cutout animation means 2D art has independently controlled pieces and interpolated poses. Motion graphics means diagrams, titles, cards or camera movement change. Do not claim a video was individually hand-painted when its frames were generated from cutout transforms.
