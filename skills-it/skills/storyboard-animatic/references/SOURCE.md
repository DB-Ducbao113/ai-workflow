# Storyboard / animatic source and boundaries

- Source: https://github.com/ANVEAI/motion-pack/tree/main/storyboard
- Reviewed upstream commit: `33f36b3f1a3c69a12352cf2a55e29b446cfeb991`.
- Root repository code license: MIT, see `upstream-LICENSE.txt`.
- Original `storyboard/board.py` SHA-256: `7358a957aac90bb9927f0f18331a2c215f0edc86dbdce89422dc6ff148ddb99d`.
- Separate media terms: upstream `LICENSE-MEDIA`; do not redistribute third-party or separately licensed media without verification.
- `upstream-storyboard.md` and `upstream-manifest.json` are preserved technical references.

The actual ANVEAI runtime is intentionally not included in the skill pack because it depends on sibling `skills/story-script`, `skills/frame-design`, `type/`, fonts, Python audio packages and optionally `music/` and `sfx/`. An external project can use the pinned commit after dependency review. Running `--no-animatic` checks storyboard drawing only; it cannot establish MP4/audio readiness.
