# Evaluate motion in actual character and device frame regions

## Required checks

1. List scene actions and named independently moving subject controls (head, arm, torso, eye, antennae, LEDs, ports, screen).
2. Inspect start pose, anticipation, extreme, recovery and rest per scene.
3. Use onion skin and at least twelve consecutive rendered frames in each major action or cut. Watch for detached limbs, torn neck seams and implausible distortions.
4. Compare consecutive frames in a **fixed subject region**, not only across the full frame. Report pixel-change area and mean absolute RGB delta; note if camera movement could be confounding the measurement.
5. Check per-frame control logs for actual ranges of torso x/y, angle, scale, head_angle and hand_angle; reject a claim of independent articulation when only the root transform varies.
6. Run a negative control containing a frozen actor/device with background motion retained. It should fail the subject-region motion test.
7. Check the final sound cues, voice intelligibility, subtitle coverage and exact frame/sample timing.
8. Decode every compressed frame and compare representative final MP4 frames with the source PNGs.

## Do not reward perpetual vibration

NOVA-07 V7 passed a motion check by having more pixel changes than V6,
but the actor continuously rocked and never seemed to rest. V8 deliberately
reduced idle motion; the original release-over-release pixel-count gate
failed. This historical failure must be preserved as diagnostic evidence,
not deleted or reported as a technical PASS.

For purposeful animation with explicit keyframes, use beat-aware checking:
compare actual successive actor-area frames near authored action indices
with frames in rest intervals. Require meaningful action magnitude and
action/rest contrast, a frozen-actor negative control, and independent
head/arm channel movement confirmed on transparent actor layers.
Do not use comparative raw pixel increase as the only success criterion.

Run the beat-aware mode with:
`python3 skills-it/skills/2d-frame-animation/scripts/check_motion.py
--frames <absolute-frames-dir> --timeline <absolute-timeline.json>
--action-keys <absolute-action-keys.json> --out <absolute-report.json>`

This is an additional acceptance method, not a replacement for frame
seam, limb, face, alpha, soundtrack, subtitle and human quality review.

## Failure conditions

- A character remains still while only background particles move.
- A full-sprite zoom is presented as moving limbs or expressive posing.
- A moving head or hand leaves a torn neck/cuff or passes through the face.
- A networking device loses identifiable ports/antennas or becomes an arbitrary shape.
- A scene transition covers text, creates two duplicate characters or interrupts action.
- Foley fires at a different frame than the displayed impact.
- Technical frame count and audio sync pass but actual acting has no recognizable action.

## Validation code

Use the animation checker at skills-it/skills/2d-frame-animation/scripts/check_motion.py against the final rendered frame directory and original timeline. It measures subject-region motion and checks the frozen-subject negative control, while reporting results by scene. Human visual review remains necessary.
