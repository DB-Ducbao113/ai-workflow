# Video editing: observed references, motivation and actual cut inspection

## Negative control that prompted this skill

The NOVA-07 Wi-Fi Shorts V5 passed full H.264 decoding (1,011 frames)
and AAC sample alignment, yet all five scene joins were badly executed.
A diagonal pastel streak had no connection to the story; the incoming
scene was nearly blank for several frames. Cause: ImageDraw filled the
RGB channels of an RGBA image using dark low-alpha paint, then RGB
export discarded alpha rather than compositing transparently.
The technical video QA never inspected consecutive frames at the cut.
The owner rejected the editing. This defect is distinct from
missing animation inside the scenes.

## Learn from real animation examples before selecting an effect

For an editorially significant revision, inspect at least two real
motion design films or tutorials and record the observed timing and
composition principles, not just tutorial titles.

- Ben Marriott, This Animation Technique Works Every Time
  (2022): https://www.youtube.com/watch?v=ythBGTLjot8
  Study match cut examples where a subject's shape or momentum
  continues across the edit.
- School of Motion / Jacob Richardson, Six Essential Motion Design
  Transitions: https://www.youtube.com/watch?v=YxQ7JqVmqgY
  Distinguish hard cut, dissolve, cut on action, match cut, zoom
  and element morph; these are not interchangeable decoration.
- School of Motion, Seamless Storytelling: The Power of Match Cuts
  in Animation: https://schoolofmotion.com/blog/match-cuts
  Consistent motion direction and screen position guide eye tracing.

Reference media is for private study. Do not copy or redistribute any
footage or project graphics as the finished user's video.

## Required editing decisions

For every scene boundary, specify: outgoing subject, matching incoming
subject or narrative action, precise frame of the cut, motion
anticipation, peak speed, post-cut settling, title/caption safe area,
and a frame-accurate Foley impact if needed.

A precise hard cut at an action peak can work better than a flashy
generic effect. If a match cut is chosen, the subject must be
recognizable or its action/shape coherent on both sides. If morphing
a warning to a check mark, the changed shape should communicate
a real change of concept. Avoid double-exposing full outgoing and
incoming chapter headings through careless opacity blends.

Keep camera movement within the mobile safe area so title typography,
faces and hardware features are not cropped. Existing scene-entry
sound effects must be reconciled; do not layer an additional whoosh
on the same impact without reason.

## Technical compositing guard

On RGBA Pillow images, drawing a rectangle directly with a low-alpha
fill may overwrite the underlying RGB pixels. Converting such an
image to RGB then drops its alpha and produces a solid-colored blank
region. For translucent overlays, render onto a separate transparent
layer and use alpha_composite, or explicitly blend RGB pixels. This
must be caught during actual frame review.

## Acceptance gate

- For every cut, inspect a contact sheet at -12, -8, -5, -2, -1, 0,
  +1, +3, +5, +8 and +12 frames.
- Play each complete cut loop with the final soundtrack at normal
  playback speed. Static frame screenshots alone are insufficient.
- Verify no near-empty plates, duplications, clipped headings,
  interrupted movement, hard visual discontinuities or delayed
  scene introduction.
- Check SFX at the actual cut frame, plus one continuous playback
  of the final clip with sound.
- Independently decode the compressed MP4 frame sequence and verify
  duration/PTS, soundtrack quality and AAC/PCM offset.
- The owner still retains artistic acceptance; technical gate PASS
  does not establish professional editing quality by itself.
