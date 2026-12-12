# Reference video project contract (aco-video/v1)

The bundled example is intentionally bounded: original procedural 2D visuals,
fixed frame-accurate editing, original synthetic music, SRT sidecar and an
H.264/AAC distribution copy. Production toolchains can extend the same shot
IDs and edit timing to real footage or Blender/fframes outputs, but the sample
CLI is **not** a general NLE or multi-track audio mastering engine.

Required project fields:

    {
      "schema": "aco-video/v1",
      "project_id": "signal-lab",
      "brief": {
        "purpose": "Show a 3-beat original signal story",
        "audience": "Internal filmmaking workflow demo",
        "approval": "demo-only-no-client-approval"
      },
      "delivery": {
        "width": 768, "height": 432, "fps": 24,
        "audio_sample_rate": 48000, "target": "web-sdr-reference"
      },
      "assets": [
        {"id": "drawn", "origin": "original procedural", "rights": "owned for demo"},
        {"id": "score", "origin": "original synthetic", "rights": "owned for demo"}
      ],
      "shots": [
        {
          "id": "SH010", "beat": "A signal appears",
          "start_frame": 0, "frames": 48, "style": "orbit",
          "camera": "Dolly toward the signal then hold",
          "subject_action": "Small light moves into the orbit",
          "title": "THE SIGNAL", "sound_cue": "start score"
        }
      ]
    }

- Every shot must have stable ID, explicit beat, movement direction/action,
  intended camera action, title, sound cue, and integer frame duration.
- Starts are cumulative and contiguous; there are no unspecified overlaps.
- Source color, raster/FPS and audio target are locked before production.
- Assets require origin and rights; no unlicensed downloaded material.
- Exactly these procedural styles are executable in the reference renderer:
  orbit, path, reveal. Other footage/3D/AI shots must use separate verified
  production engines while respecting stable shot IDs.
- Captions must be timed to the final edit and reviewed for accuracy. The
  demo has original music and text titles but no voice performance, so its SRT
  describes the synthesized score; it is not a test of speech-to-text quality.

The CLI creates an original demo project, validates it, renders a video to a
new directory, and verifies it with ffprobe. Verify exports and capture a
contact sheet and two actually decoded frames per shot. A final user review
is a separate creative approval, not a process return code.
