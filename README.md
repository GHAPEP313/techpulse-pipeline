# techpulse-pipeline
Automatic video pipeline for the Tech Pulse Lab channel. Free tools only. No secrets in this repo (keys live in GitHub Actions Secrets).

Steps: scan (RSS) -> draft script (free LLM, needs review) -> voice (supplied as a file, Charon) -> isometric scenes + word-highlight captions + synthesized SFX -> final.mp4 artifact + metadata.json.
YouTube upload is NOT part of this pipeline. It is a separate manual step that needs explicit approval.

Run: Actions -> daily -> Run workflow. Job folders live in jobs/<id>/script.json. Put the voice file at jobs/<id>/voice.wav to use it; without it a silent dry run is rendered.
