# Hunchyuan Mashup Pipeline

Ozempic x Mesothelioma x Reactor 4 x Twerk, sentence-mixed by HY4
(Hunyuan-4-Preview, "Hunchyuan") locked in a Linux sandbox.

## Why not an audio generation model?

End-to-end audio models try too hard to sound smooth and coherent, which
kills the cursed, jarring hard-cut energy that makes sentence-mixing funny.
An LLM agent in a container does not generate audio from scratch; it runs a
Python pipeline that splices real clips with surgical precision.

## Architecture: Gemini conducts, Hunchyuan shovels coal

- **Gemini (native audio):** audio enters his latent space as audio tokens,
  not a transcript. He hears timbre, timing, melody and cadence as geometry,
  so he can judge where a word lands, what pitch it needs, and whether the
  layers sit right in the mix. Ears and judge.
- **HY4 in the sandbox (ffmpeg):** cannot hear anything, so he works from
  millisecond timestamps in `config.json` and does the actual cuts.
  Hands and shovel.

## Pipeline

ffmpeg-only by design: demucs and whisperx are too heavy for a 1 CPU / 1 GB
sandbox, and manual timestamps beat a transcript for comedy timing anyway.

1. Cut the donor word (`entitled_to_compensation.wav`), time-stretch and
   pitch-shift it to fit the gap in the base jingle.
2. Mute the gap in `ozempic_jingle.mp3` where "Ozempic" sits.
3. Overlay the donor word, plus `chernobyl_alarm.mp3` (Geiger / RBMK hum)
   and `twerk_loop.mp3` layers at configured gains, limiter on top.
4. Optionally mux onto `bus_pulling_up.mp4`, stripping its original audio.

## Usage

Drop clips in `clips/` with the names in `config.json`, set `gap_ms`
(where "Ozempic" sits in the jingle) and `donor_word_ms` (where
"mesothelioma" sits in the ad), then:

    python3 mashup.py

Output: `out/mashup.wav` (plus `out/mashup_bus.mp4` if a video is set).

Clips are not committed; bring your own. Tested end-to-end with synthetic
tones: splice, mute, overlay and mix verified.
