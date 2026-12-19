# Kokoro voice (kokoro-js 1.2.1, browser build)

Used only by "Download as video" on a demo's private preview page, to put a
spoken voice into the downloaded MP4 (static/js/demo_story.js). Loaded on
click, never for restaurant owners viewing a demo.

- kokoro-js 1.2.1, Apache-2.0 (LICENSE in this folder), bundles
  @huggingface/transformers 3.x (Apache-2.0) and phonemizer (Apache-2.0).
- At runtime it downloads the ONNX runtime from cdn.jsdelivr.net and the
  Kokoro-82M model (Apache-2.0) and voice from huggingface.co (~90 MB, cached
  by the browser after the first time). The demo preview page's security
  policy allows exactly those hosts (startup_recovered.py, /demo/ preview).
