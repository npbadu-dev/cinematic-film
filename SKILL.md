---
name: cinematic-film
description: "Makes narrated cinematic films from code. Use for /cinematic-film or /cinematic-travel commands, documentaries and explainers: short 60-90s films in landscape or reels, 8-10 minute films in parts, or a user-supplied script of any length."
---

# Cinematic film

A film made this way is one camera move over one world. Every photo, card, clipping, map and number lives on one big board, and the camera travels between them along string, routes and arrows as the story moves. Every visual hit is timed to the word the narrator says. It is all code (Skia in Python), so it renders the same every time, any topic fits, and a new voice re-times the whole film by itself.

Built from a 5:22 documentary about Al Capone, then opened up to any subject. The rules here were written from what broke while making it.

## Commands (these decide how you work)

The request picks one of four commands. Its rules override the general workflow below. `/cinematic-travel` means the same as `/cinematic-film`.

### Command 1: short film

`/cinematic-film a [time] documentary about [topic] in [landscape/reels] form`

Run the whole job in one go without asking for any approval:

1. Research, write the script and approve it yourself, including a fact check.
2. Choose photos or drawn illustrations yourself. Review every still yourself and fix cut-off text, clipped pictures, wrong labels and bad framing. Do not show stills or a 30 second draft for approval.
3. Generate the voice (see Voice and delivery) and give the MP3.
4. Deliver the full-length MP4.

Reels means 1080x1920 (9:16), laid out for portrait rather than cropped from landscape. Landscape means 1920x1080. If no form is named, make reels.

### Command 2: long film in parts

`/cinematic-film a full-length long-form video, [8-10] minutes, on [topic]`

1. Write the script for the whole film.
2. Split it into equal parts of 90 seconds or less. Number of parts = total seconds / 90, rounded up (8 min is 6 parts of 80 s; 10 min is 7 parts of about 86 s). The parts must add up to the full length.
3. Send the split script as a file, and ask: "Should I start building part 1?" Wait.
4. On yes, build only that part, with no other approvals. Deliver its MP3 and MP4.
5. The user merges and reviews it. If something is wrong, fix that part. Build the next part only after they approve.
6. After the last part, the user reviews the whole film. Fix any problem. The job ends when they say everything is perfect.

The parts are joined with no further editing, so keep the same voice, look, resolution, frame rate and encoding. Each part's first frame matches the previous part's last camera position. No intro, outro or fade to black between parts. Deliver a project zip (script, scene and settings) with each part so a later session can continue it.

### Command 3: the user's script

`/cinematic-film a [time] documentary about [topic] in [landscape/portrait] mode, script below: [script]`

Same as command 1, but use the given script and do not write a new one. Keep its wording; only spell numbers as words for the voice. If a fact looks wrong or the script cannot fit the requested time, say so in the final message. Default to reels.

### Command 4: long film from the user's script

`/cinematic-film a full-length long-form video about [topic], [8-10] minutes, script below: [script]`

Command 2 with the user's script: do not research a new one or rewrite it.

1. Read the whole script first. If it is already split into parts, keep that split. If not, split it into continuous parts of 90 seconds or less, breaking at sentence or section ends.
2. Estimate each part's length at about 2.55 spoken words per second. If a part runs over 90 seconds, split it further and say so. If the total does not fit the requested time, say so and do not pad or cut the wording.
3. Show the part breakdown (as a file), note any facts that look wrong, and ask: "Should I start building part 1?" Wait.
4. From there, follow command 2 steps 4 to 6 and its joining rules.

## Voice and delivery (all commands)

**Default: the locked Kokoro voice. Use ElevenLabs only when the user specifically asks for it in that request.**

```bash
pip install -r requirements-voice.txt
python3 scripts/kokoro_voice.py --selftest              # once per session, before the first film
python3 scripts/kokoro_voice.py --project my-film       # add --tail 0 for each part of a long film
```

- The sound is fixed to `assets/voice/reference.mp3`: `am_michael`, 1.0x, short pauses (at most 0.4 s), -16 LUFS. Never change the voice, speed, pauses or loudness, never stretch the audio, and never add long dramatic gaps to reach a length. To change the length, change the script.
- About 2.55 words make one second, so 90 seconds is about 230 words. When you write the script, write to that length. When the user gives the script, keep its wording and state the real length.
- The script makes `audio/timing.json` with real word times. Do not run `tts_say.py`, `split_takes.py` or `build_narration.py`, and do not transcribe.
- Deliver `audio/narration.mp3` as a file. No credits are used, so do not check or mention ElevenLabs credits, including at the part-1 question.
- If the self-test or a download fails, stop and tell the user. Never switch to another voice or to ElevenLabs on your own.
- The MP4 has sound effects and no voice. It starts at 0:00 of the MP3, so the user only layers the two. Make it at least as long as the MP3.
- Keep each delivered file under 30 MiB (two-pass encode, H.264, AAC, yuv420p).
- For photos, use archives or the user's files if reachable. If Wikimedia is blocked, draw illustrations, label them, and continue without asking. Recreated documents quote only real words.
- Fonts: if `get_fonts.py` is blocked, take Bebas Neue and Homemade Apple from the `@fontsource` npm packages. Map data comes from the `us-atlas` and `world-atlas` npm packages.

### Only when the user asks for ElevenLabs

Check remaining credits, pick a narrator voice from the voice list, and generate one take with `eleven_v4`. Never regenerate without saying that it costs credits and changes the timing. Transcribe the take with ElevenLabs (word start and end times), write those into `audio/timing.json`, and give the MP3 as the download link.

## Tools

| File | What it does |
| --- | --- |
| `scripts/check_setup.py` | Checks Python, skia-python, ffmpeg, fonts and memory; says what to install |
| `scripts/get_fonts.py` | Fetches open-licensed fonts (Bebas Neue, Homemade Apple) for any text role this machine lacks |
| `scripts/new_project.py` | Starts a project from `assets/template/` (a runnable explainer), or the documentary example with `--example` |
| `scripts/make_beats.py` | Writes `beats.md`, the table you approve; lints chronology, line length, digits in spoken text |
| `scripts/kokoro_voice.py` | The default narrator: MP3, narration track and word timings in one step |
| `scripts/tts_say.py` | Free scratch voice (macOS `say`, espeak-ng, or any TTS command) to time the film before the final voice |
| `scripts/split_takes.py` | Cuts whole-section takes into one clip per line and flags suspect cuts |
| `scripts/build_narration.py` | Joins the lines into `audio/narration.m4a` and `audio/timing.json`, which the film is built on |
| `scripts/fetch_commons.py` | Searches Wikimedia Commons, downloads with licence and credit, refuses non-free files, writes `credits.md` |
| `scripts/make_map.py` | Projects public-domain boundaries (any country or region) for the map |
| `scripts/prep_assets.py` | Grades every image into one look (black and white, sepia or natural colour); generates the board textures |
| `scripts/engine.py` | The film engine: camera, spotlight, items, maps, looks, film finish |
| `scripts/render.py` | Stills, contact strips, the cue list, and the parallel MP4 render |
| `scripts/build_sfx.py` | Synthesises every sound effect from the cue list (no samples, nothing to license) |
| `scripts/mix_soundtrack.py` | Voice, effects and optional music, ducked and loudness-normalised |
| `scripts/burn_captions.py` | Burns one of four caption styles into the finished film and writes an SRT |

Needs Python 3.9+, `pip install skia-python numpy pillow` (scipy optional) and ffmpeg. Run `scripts/check_setup.py` first; on Linux or Windows, also run `scripts/get_fonts.py` per project. All commands take `--project <folder>`.

## Pick the film

| Kind | Look | Images | Typical items |
| --- | --- | --- | --- |
| History, true crime, investigation | `wall`, `slate` | Archive photos and documents, graded `bw` | Prints, torn clippings, stamps, red string, map routes |
| Product launch, brand or founder story | `studio`, `charcoal` | Your product shots and team photos, graded `natural` | Cards, big numbers, counters, arrows |
| Science, engineering, how it works | `blueprint`, `paper` | Diagrams, archive or AI stills | Cards, counters, pen marks, maps |
| Tech, space, trailers | `night` | Screenshots, renders, AI stills | Big type, counters, routes, cards |

Mix freely: the looks are a board and a finish, and every item works on every look. `references/story.md` has a story shape for each kind.

## The rules

1. **One hero per line.** Each narration line has exactly one thing the camera is on. The spotlight dims everything else.
2. **Hits land on the spoken word.** A stamp slams on "charged", not on the line start. Time everything with `doc.W(line, "word")`.
3. **Show a phrase one way.** Either type it on screen or show it on a real document, never both. Body copy on documents is grey rows, never filler words.
4. **Time only moves forward after the opening.** A cold open may jump ahead. After one bridge line ("Four years earlier..."), story time only goes forward.
5. **Type you can read on a phone in one second.** Big condensed caps. A typed label on screen should be about 3% or more of frame height.
6. **Less is more.** Strings fade after their beat, and old items dim. The final pull-back should look composed, not cluttered.
7. **Nothing invented that looks real.** Real photos and documents get credits. A document drawn in code is labelled a recreation and quotes only words that were really written. AI images are fine for illustration, but never as evidence of a real event or a real person.

## Workflow

Under the commands above, approve each **Gate** yourself after checking it; the only stops are the ones commands 2 and 4 name. For a request that is not one of the commands, stop for the user's approval at the gates.

1. **Story.** Research, then write `script.json`: takes (sections) of lines, each with `text`, `spoken` (numbers as words), `hero` and `typed`. Keep fact notes alongside. 60 to 90 seconds is about 150 to 230 words. Details are in `references/story.md`.
2. **Beat table.** Run `scripts/make_beats.py` and fix every lint warning. **Gate:** the user approves `beats.md`, including the facts.
3. **Images.** List every image in `photos.json`: its id, kind and where it comes from.
   - Archive images: `fetch_commons.py search`, `category` and `get`.
   - The user's own files: drop them in `<project>/assets/photos/`.
   - AI stills: generate them in one style (the `motion-assets` skill plans and prices them).
   - `references/archive.md` covers other archives and the rights rules.
4. **Voice.** Run `kokoro_voice.py`. This is the final voice, and the timings are real.
5. **Assets.** Run `make_map.py` if the story travels, then `prep_assets.py`.
6. **Scene.** Write `scene.py`: lay out the board in clusters per section, add items on `doc.L`/`doc.W` times, then camera and spotlight keys (`film.shot`). Read `references/film.md`. Both shipped projects show the patterns: `assets/template/scene.py` (explainer, studio look) and `assets/wright-flyer/scene.py` (documentary, every item type).
7. **Look test.** Run `render.py --probe` on one still per line at 1280x720 and look at all of them, then `--strip` on every big camera move. **Gate:** show the user stills of the opening and the look.
8. **Draft.** Render the first 30 seconds at 1280x720. **Gate:** the user watches it.
9. **Voice check.** If the script changed, run `kokoro_voice.py` again, then the probes.
10. **Sound.** Run `render.py --cues`, then `build_sfx.py`, then `mix_soundtrack.py`, adding a score if wanted. Read `references/sound.md`.
11. **Finish.** Do the full render, then `burn_captions.py` and the SRT. Read `references/performance.md` before rendering at 1440p or 4K. Hand over `credits.md` with the film.

## Self-review, every time

Look at the stills before you claim anything works. These are the mistakes that showed up, every one in a real render:

- Dark ink on a dark board: invisible. Use light type on dark looks, or `bar_h=0.92` for a full label block behind dark type.
- The camera moved on but the spotlight stayed behind, leaving a dark frame. Use `film.shot()` unless they should part.
- Map scale too small: a whole coast smaller than one photo. Pick `K` so each place with prints gets its own room (`references/film.md`).
- Map labels colliding. Put the label on the side away from its neighbour.
- A cluster straddling the map's edge. Keep clusters either on the map or clearly off it.
- Highlights a few pixels off their words. Use `PaperDoc.phrase_spans`, and `doc.on(print, fx, fy)` with fractions read off a grid overlay of the image.

## Shipped projects

- `assets/template/`: "From Cherry to Cup", a 25 second explainer in the studio look, made of cards, arrows and a counter, with no images. `new_project.py my-film` copies it. Give it a voice and it renders.
- `assets/wright-flyer/`: "Twelve Seconds", a 90 second documentary about the first flight and the $50,000 rival who crashed twice. It uses seven public-domain photos, the US map, two typeset documents and every item type.

```bash
python3 scripts/new_project.py wright --example
python3 scripts/fetch_commons.py get --project wright
python3 scripts/make_map.py --project wright && python3 scripts/prep_assets.py --project wright
python3 scripts/kokoro_voice.py --project wright
python3 scripts/render.py --project wright --size 1280x720 --out out/draft.mp4 --audio audio/narration.m4a
```

## Related skills

From [Open 3D Skills](https://github.com/Moh4696/open-3d-skills): `motion-assets` plans and prices AI stills when a film needs illustration, and `frame-capture` records web pages instead of code-drawn films.