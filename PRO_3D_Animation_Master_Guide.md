# PRO 3D EXPLAINER SHORTS — MASTER ANALYSIS + BUILD GUIDE

Version 1.0 · 15 Dec 2026 · Written by Claude (analyst + planner) for Kimi (builder) and the channel owner.
Language of this file: English (so any coding model can follow it exactly). Owner chats in Hinglish.

> **Owner note (Hinglish):** Bhai, ye poori file Kimi ko do. Kimi ko bolo: "Pehle Section 14 (setup) chalao, smoke tests pass karo, phir Section 16 ka pipeline banao, aur har decision is file ke numbers se lo." Jab tum apna script doge, mai (Claude) `shot_plan.json` banaunga (Section 16.3 ka format) aur Kimi sirf usko render karega. Isse credit kam lagega, kyunki Kimi ko har video par dobara soch-vichar nahi karna padega.

---

## 0. ROLES AND RULES FOR KIMI

**Division of labour**

| Who | Does what |
|---|---|
| Claude | Analyses references, writes style rules, writes `shot_plan.json` (shots, camera, lighting, overlays, captions, timing) from the owner's script + voice-over |
| Kimi (in the cloud box) | Installs tools, builds the reusable kit (Section 16), renders shots from `shot_plan.json`, runs QA, fixes bugs |
| Owner | Supplies script, Hindi voice-over (VO), face-cam A-roll footage (if wanted), approves tests |

**Non-negotiable rules for Kimi**

1. **Credit-efficiency first.** Build the reusable kit ONCE (camera moves, overlays, characters, scene templates, caption burner, QA). After that, one video = one `shot_plan.json` + one command. Do not re-ask the LLM to rewrite code for every video. Cache every asset. Render drafts at 540x960, finals at 1080x1920.
2. **Never skip the smoke tests** (Section 14.4). If GPU, EEVEE or fonts fail, fix that before any creative work.
3. **Test before full render.** For every new scene template render a 3–5 s silent test and a contact sheet (Section 17), look at it, fix, only then render the full shot.
4. **Match the numbers.** Section 6 and Appendix F give target bands (cuts/min, brightness, saturation, motion, loudness). After each render run the analyzer (`tools/analyze_video.py`, included in the zip) and compare.
5. **Be honest about gaps.** Say what was not verified. Do not claim "95% match" without running the comparison.
6. **No AI-generated video.** Everything is rendered from 3D scenes by code. AI is allowed only for image-to-3D asset creation if the owner approves (Section 15).
7. **Respect licences.** Keep `ATTRIBUTION.md` listing every downloaded asset + licence.
8. **Code blocks** in this file start with a marker line `# FILE: name`. Save the block under that file name *without* the marker line. The zip already contains all of them under `kit_starter/` (extractor: `tools/extract_blocks.py`). Blender snippets are compile-checked only, not run; fix property names for the installed Blender version.
9. **Order of work:** (a) report the environment (Section 14.1); (b) run `setup_env.sh`; (c) pass the smoke tests (14.4); (d) build the kit in this order: render setup → camera moves → overlay kit (arrow, labels) → scene templates T1, T2, T3 → character families F1/F2 → captions + compositing + audio; (e) render one 10 s silent test of a PoH scene and send the contact sheet; (f) wait for the owner's `shot_plan.json`.

**Contents:** 1 Scope · 2 Ten laws · 3 Format · 4 Style bibles (PoH, NR) · 5 Beat sheets of all 7 videos · 6 Target numbers · 7 Camera cookbook · 8 Lighting · 9 Characters · 10 Scene templates · 11 Overlays · 12 Captions · 13 Audio/sync · 14 Tools + setup · 15 Assets/licences · 16 Pipeline · 17 QA · 18 Compliance · 19 Diagnosis + what the owner should send · Appendices A–G (setup script, shot plan schema, Blender code, caption generator, FFmpeg recipes, data pack, missing refs).

---

## 1. WHAT WAS ANALYSED, HOW, AND HOW SURE WE ARE

**Videos received: 7 of the 11 the owner mentioned.** 5 × Professor of How (PoH), 2 × Nitish Rajput (NR). All 7 are vertical 720×1280, 30 fps, 63–87 s. The "2 long videos" did **not** arrive, nor 2 other shorts. They are not analysed (see Appendix G for how to add them cheaply).

| ID | File (short) | Duration | Style family |
|---|---|---|---|
| V1 | Udaipur Rahul Gayari Case (PoH) | 71.0 s | PoH |
| V2 | Khan Sir Accident (PoH) | 63.0 s | PoH |
| V3 | New Indian Army Headquarters (PoH) | 82.7 s | PoH |
| V4 | Sheikh Hasina going back to Bangladesh (PoH) | 87.4 s | PoH |
| V5 | Ambulances vs VIP Movements (PoH) | 69.3 s | PoH |
| V6 | Why Britishers Changed Capital (NR) | 78.2 s | NR |
| V7 | How to Survive Brake Fail (NR) | 69.4 s | NR |

**Method**

- **[M] Measured on ALL 15,633 frames:** brightness (mean, 5th/95th percentile), contrast, saturation, colour-histogram jump, optical-flow camera motion (pan, tilt, zoom, roll), residual (parallax/object) motion, cut detection, dip-to-black detection, whip/impact detection, dominant colours per shot. Raw per-frame data is in the zip (`frames.csv`, `shots.json`).
- **[O] Observed visually:** one frame every second (about 530 frames) in labelled contact sheets (`timeline_*.jpg` in the zip), plus 14 full-resolution frames for character, light, caption and overlay detail.
- **[M] Audio:** integrated loudness (LUFS), loudness range, true peak, spectral band shares, transient counts, silence %.
- **[I] Inference** is marked as such.

**What was NOT done (be aware)**

- Not every frame was looked at by a human-style eye; only 1 frame/second plus numbers for the rest. Quick events shorter than ~1 s (flashes, pops) are known from numbers (whip/dip detectors) and some thumbnails, not from frame-by-frame viewing.
- Audio was **not listened to**. Music genre, SFX types and the exact SFX placement are unknown. Only loudness/spectrum/transient numbers exist.
- Hindi speech was not transcribed; caption text was read from thumbnails (some words may be misread).
- No project files: the real engine (Unreal vs Blender vs other) is **inferred**, not known. The look (grid floor with "+" markers, soft GI, bloom, vignette) is achievable in Blender EEVEE.
- Camera numbers come from an affine fit of optical flow. Reliable for shots ≥1.5 s; unreliable on shots <0.5 s (cut frames pollute them). "Zoom" = apparent scale change rate, which mixes true zoom and dolly.
- Hard-cut counts are **lower bounds**: dip-to-black and fast-whip transitions are only partly caught.

**Honest expectation on "95–100% match"**: the *grammar* (structure, camera, light, overlays, captions, rhythm, audio loudness) can be matched very closely with this guide. The last 10–15% is **asset quality** (hand-sculpted hair, faces, clothing folds, hero props) and **real face-cam A-roll footage** of the host. Plan for that in Section 9 and 15.

---

## 2. THE TEN LAWS (the formula in one page)

1. **One idea per shot; a visual event at least every 1.5 s.** Event = camera move change, overlay pop, caption phrase change, object appearing.
2. **Diorama, not film.** Almost everything is a miniature set on a dark void, a grid floor, or an extruded map. Characters are mostly *posed* with small loops; camera, overlays and timing carry the energy. [O]
3. **Semantic colour code (PoH).** Green = focus/victim/protagonist group. Red = threat/crowd/blocker. Red arrow = "look here". Orange landmass = India (map context). Blue = vehicles/auto/police light accents. [O]
4. **The camera never rests.** Default slow push/pull of 1–3.5 %/s; punch-ins 5–30 %/s; whips ≥60 %/s for ≤0.3 s. [M]
5. **Two looks.** PoH = dark low-key (mean luma 46–72/255, saturation 46–77). NR = bright high-key saturated (luma 86–120, saturation 93–130). Pick one per video, never mix. [M]
6. **Every number, name and place gets a big label with a pop-in** (red text, white outline, 3D-tilted, or cream plate with red text). [O]
7. **Captions (PoH):** phrase-by-phrase Hinglish in Latin script, bottom third (y ≈ 0.70–0.77 H), max 2 lines, white with dark outline. NR clips had **no captions** at 1 fps sampling; they use labels only. [M/O]
8. **PoH rhythm:** 3D beats of 3–11 s alternate with host cutaways of 3.6–11 s. Entry/exit through a very short dip-to-black. [M/O]
9. **Audio is dense and loud:** −13.5 to −14.3 LUFS (NR capital −15.6), loudness range 1.1–3.1 LU, silence <1 %. [M]
10. **Hook in the first 1.2–6 s:** split screen (3D teaser on top, host below) with a red title bar, emoji reaction and round avatar. [O]

---

## 3. FORMAT SPECIFICATION

| Item | Reference value [M] | Build target |
|---|---|---|
| Canvas | 720×1280, 9:16 | Render 1080×1920 (draft 540×960) |
| Frame rate | 30 fps | 30 fps |
| Length | 63–87 s | 45–90 s |
| Final codec | H.264 | H.264 High, yuv420p, CRF 17–19, AAC 192k/48 kHz |
| Loudness | −13.5…−14.3 LUFS (NR cap −15.6), LRA 1.1–3.1, true peak −2.8…+0.2 dBFS | −14 LUFS, true peak ≤ −1.0 dBTP |

**Layout zones (fractions of frame height H, 0 = top)** — [M]/[O] unless marked

| Zone | y range | Notes |
|---|---|---|
| Platform-UI safe margin | 0.00–0.08 | keep titles out of it (except NR title card) |
| Hook split divider | y = 0.50 | white line ~10 px at 720w (≈15 px at 1080w) |
| Hook title bar | centre y ≈ 0.45 | red rectangle, directly above the divider |
| Host cutaway box | y ≈ 0.27–0.77 | ≈ 720×640 (9:8) video centred on black, soft black fade on its top/bottom edges [O] |
| **Caption block** | **y 0.70–0.77, centre ≈ 0.733** [M] | 2 lines max |
| Caption width | x 0.17–0.83 W (≈ 66 % W) [M] | |
| Avatar circle | right edge, straddling the divider | ≈ 160 px at 720w, white ring |

---

## 4. STYLE BIBLES

### 4.1 PROFESSOR OF HOW (PoH) — "dark diorama explainer"

**4.1.1 Video skeleton (60–90 s)**

1. **Hook (1.2–6 s).** Split screen. Top half 720×640 = 3D teaser of the scene's most dramatic moment. Bottom half = host face-cam. Red title bar (pure red, white text, sharp corners, thin white border) just above the divider; emoji reaction (😱 / 😡) centred on the divider; round avatar of the host at the right. Host caption (Hinglish) over the bottom half at y ≈ 0.82. Hook lengths seen: V1 1.77 s, V2 1.17 s, V3 ≈ 4 s, V4 ≈ 3.0 s, V5 1.77 s.
2. **Body.** Narrative beats as full-bleed 3D shots, 3–11 s each, with the caption running. Inserted evidence: a real photo or real footage clip in a white border (V1 49–51 s), or split-screen "real footage on top + host below" (V5 10–15 s and 61–69 s).
3. **Host cutaways.** 2–5 per video, 3.6–11 s each. Share of runtime as full-screen host: V1 33 %, V2 28 %, V3 17 %, V4 18 %, V5 ≈ 9 % (plus split-screen footage). Used for opinion/emphasis lines, never for facts that need a visual.
4. **Outro.** 4 of 5 videos end on a host cutaway (3.5–10 s); V5 ends on split-screen footage + host.

**4.1.2 Visual language**

- Dark void or dark fogged city; objects lit softly, edges falling off to black. Heavy vignette.
- *Dioramas*: buildings/sets as miniature models on a charcoal floor with fine white grid lines and small white "+" markers at intersections (V3, V4 court, V5 chair). Soft light pool under the subject, floor fades to black at distance. [O]
- *Maps*: extruded landmass with white rim line (V4 orange India on dark slate with faint grid and radial lines; V2 orange Bihar with red state fill; V3 clay-brown Delhi; V5 olive-tan India with yellow outline). Camera dives from whole-country to the exact spot. [O]
- *Night streets/highways*: fog, sodium lamp glow, wet-looking asphalt, car headlights with bloom (V1, V2, V5). Mean luma 46–72.
- *Interiors*: jail with bars, hospital room with monitors, police desk, courtroom. Warm-cool contrast, practical lights visible.
- *Fire/VFX*: billboard fire sprites at shop fronts (V1 60–61 s), money notes raining (V3 44–46 s), smoke puffs under a cage (V4 73–75 s), blood decal on forehead (V2 45–47 s), red neon "?" glow (V3 11–12 s).
- *Semantic colour*: see Law 3. In V1 the main cast is **clay mannequins** (single flat colour: crowd red ≈ #E32814, hero green ≈ #2CA432 in shadow, lit highlights ≈ #4FD04A).

**4.1.3 Characters**

| Type | Where | Look |
|---|---|---|
| Clay mannequin | V1 (brawl, jail, crowd swarm) | One matte colour for skin+clothes, fully sculpted: curly hair clumps, hoodie wrinkles, hands with fingers, sneakers. Subtle soft shading, no textures. |
| Realistic-stylised person | V2 (Khan Sir plaid shirt, blood decal), V3 (officers in dark uniform with aiguillettes, medal ribbons), V5 (politician in white kurta and black vest) | PBR skin, cloth texture, expressive faces, slight "game cinematic" look. Rim light on shoulders. |
| Miniature figurine | V4 (gallows, tribunal, map), V3 (guards at the building) | ~1/50 scale on the map/diorama, simple faces, strong tilt-shift DoF. |
| Green crowd | V4 (students), V1 (swarm) | 30–100 identical figures, colour-coded, top-down. |

Animation is **simple**: idle sway, arms raised, pointing, phone to ear, kneeling, sitting on chair, thumbs-up, hand-over of a box, noose adjusting. Walk cycles are rare. [O at 1 fps; I]

**4.1.4 Camera [M/O]**

- Lens look: 28–40 mm equivalent for dioramas; 35–50 mm for people. High-angle (35–60° down) for dioramas; low-angle for hero people.
- DoF: shallow on miniatures and close-ups; background soft. Rack focus is rare.
- Typical speeds (apparent scale change per second): hero push/pull 1.5–3.5 %/s; medium 5–10 %/s; map dive/punch 15–30 %/s; whip ≥60 %/s for ≤0.3 s.
- Camera usually *tracks along a path* rather than panning on a tripod: parallax residual is 0.26–0.57 px/frame (at 180 px width) median.
- Shot types used repeatedly: (a) over-the-shoulder-free wide diorama with slow push, (b) chase/top-follow of a car, (c) macro of the arrow target, (d) fast aerial sweep (V1 ~8 s), (e) 360° look-around is rare.

**4.1.5 Light and grade [M/O]**

- Mean luma 46–72 /255; 5th percentile ≈ 2–13 (true blacks); 95th ≈ 137–175.
- Saturation mean: V1 77, V2 46 (foggy desaturated), V3 57, V4 67, V5 55.
- Key = large soft top/side light; rim from behind on characters; practical lights glow (bloom/fog glow). Colour temperature: warm interior lamps vs cool night ambient.
- Vignette strong (about 25–35 % corner darkening), mild film grain, no obvious chromatic aberration.

**4.1.6 Overlay graphics (see Section 11 for build specs)**

Red block arrow with thick white outline and drop shadow; red 3D-tilted label text with white outline ("40 acres", "South Block", "HINDU", "MUSLIMS", "12 DECEMBER", "79 YEARS"); cream plate with red text for building names; round portrait with white ring + red name text for people; red "X"; floating red "?"; yellow dotted path with arrowhead (flight/escape routes); green highlight "zone" on a road; football-field mini model "x22" for scale comparisons; photo with white border for real evidence; tiny source credit text at the top of real footage.

**4.1.7 Captions** — Section 12.

**4.1.8 Transitions [M]**

- Hard cuts on phrase boundaries (most common).
- Dip-to-black (≈0.2–0.4 s) when entering/leaving a host cutaway: V1 at 19.8, 37.0, 51.3, 61.6 s; V3 at 33.6, 61.1 s; V4 at 47.4, 82.6 s; V2 at 12.5, 20.9, 56.0 s.
- Fast whip/zoom impact moments: V1 59.6–59.9 s (into the burning shops), V2 44.9–45.1 (impact), V4 58.3/65.8/75.9, V5 52.5/54.7.
- Scene-to-scene "match" moves: zoom into a map point → cut to the diorama at that place.

**4.1.9 Audio [M]**

Integrated −13.5…−14.1 LUFS, LRA 1.1–2.1 LU (heavily compressed), true peak −2.8…+0.2 dBFS, silence 0.2–0.6 %. Continuous VO with a bed underneath. Only about 20–40 % of cuts have a transient within ±150 ms, so SFX are **not** on every cut (inference: SFX sit on emphasis moments such as arrow pops and number reveals).

### 4.2 NITISH RAJPUT (NR) — "bright tabletop miniature explainer"

**4.2.1 Skeleton**

1. **Title card in the first 3 s:** two stacked yellow rectangles (≈ #FFEB00) with bold black condensed caps ("WHY BRITISHERS / CHANGED CAPITAL"; "HOW TO SURVIVE BREAK FAIL"), placed at the top (y ≈ 0.03–0.20) over a macro 3D shot. Note: the reference spelled "BREAK"; **write "BRAKE"** in your own videos.
2. **Host cutaway** very short or absent: V6 3.0–6.3 s full-frame portrait on black with no captions; V7 one 1.6 s cut.
3. **Body:** tabletop/POV 3D with **hands** touching the set (finger pressing pins on a map, hand placing buildings, hand on gear lever). Camera is macro, close, fast, with strong motion blur and shallow DoF.
4. **Evidence cards:** newspaper clipping with torn edge and yellow highlight (V6 63–70 s).
5. **Ending:** a payoff object (treasure chest with flag and gold; garage checklist with ticks).

**4.2.2 Look**

- High-key, saturated, flat colour blocks: ground orange-red ≈ #E03A05 and green ≈ #148600 (both sampled), yellow ≈ #F4C020 and blue ≈ #2A8FD0…#4769C7 (read from palette clusters; pills/arrows vary, not precisely sampled). Parchment map #FBC295 with Greek-key border on a leather desk (V6).
- Mean luma 86–120, saturation 93–130 (PoH is 46–77).
- **White inverted-hull outline** around characters and some props (visible on the driver and the pedals in V7) → cartoon-cut-out feel. Slight RGB edge fringing on fast moves.
- Real depth of field, strong motion blur, very fast zooms (up to >100 %/s) into map regions.

**4.2.3 Characters (NR)**

Semi-realistic stylised, smooth skin, simple eyes, clothing with soft folds. V6: suited British officials at a desk, protester figures holding "VANDE MATARAM!" boards. V7: driver in blue shirt / teal jacket, hands in macro. Over-the-shoulder shot with a second character's back head in the foreground (V6 15–22 s).

**4.2.4 Labels (NR)**

- Red speech-tag labels with a tail pointer ("Edwin Lutyens", "Herbert Baker", "Capital Shift to Delhi", "PMO Office", "Home Ministry Office", "Kingsway grand ceremonial road").
- Glossy blue pill "RAISINA HILL"; red pill "1911", "15 crore"; "BRAKE PRESSURE" red tag + vertical green→red gauge; "NHAI HELPLINE 1033" tag; green ✓ checklist rows "BRAKE FLUID: ✓".
- Blue arrows radiating to a point (centrality diagram), orange arrows on the road (V7 54–57 s), red/green direction arrows ("Engine Braking").
- Circular inset badges (engine cutaway, gear icon) at the corner of a shot.

**4.2.5 Motion/Camera (NR) [M]**

Median frame motion 0.93–1.08 px/frame vs PoH 0.26–0.55; 90th percentile 5.1–5.6 vs 1.05–3.0. Roughly 2× busier. Camera is macro and hand-tracked, with fast whips (V7 at 9.4, 14.6, 37.2, 62.5–62.9 s; V6 at 44.4, 45.9, 58.4–59.2, 74.7–75.6 s).

**4.2.6 Audio (NR) [M]**

V6 −15.6 LUFS, LRA 3.1; V7 −14.3 LUFS, LRA 1.5; silence <1 %.

### 4.3 PoH vs NR in one table

| Aspect | PoH | NR |
|---|---|---|
| Mood | dark, low-key, fog, vignette | bright, saturated, toy/tabletop |
| Mean luma / sat (0–255) | 46–72 / 46–77 | 86–120 / 93–130 |
| Hard cuts/min | 10.9–14.7 | 11.5 (V6) / 19.0 (V7) |
| Avg shot | 3.9–5.2 s | 4.9 s / 3.0 s |
| Captions | yes, phrase-by-phrase | none seen |
| Host | split-screen hook + full cutaways (17–33 %) | short or absent |
| Overlays | red arrows, red 3D text, name plates | red tags with tails, pills, icons, newspaper card |
| Character | clay mannequins / stylised realistic / figurines | semi-realistic with white outline, hands in frame |
| Camera | slow push, occasional whip | macro, fast, motion blur |

---

## 5. PER-VIDEO FORENSIC BEAT SHEETS

Format: `time · shot type · what is on screen · camera · overlay/caption`. Times are seconds. [O] unless stated. Caption text is quoted from thumbnails (Hinglish, may contain misreads).

### V1 — Udaipur Rahul Gayari Case (PoH, 71.0 s, 17 detected shots)

Palette: black 84 % on host shots; city shots #262A22 / #4E5944 / #8A866D; crowd red #E32814; hero green #2CA432.

- 0.0–1.8 · **HOOK split** · top: 5 red mannequins with iron rods around a green mannequin, blue auto-rickshaw with sacks behind; bottom: host, right hand raised with a pen · red bar "Udaipur Rahul Gayari Case", 😱, avatar · caption "Udaipur mein Rahul Gayari case ke baad..."
- 1.8–4.1 · dark foggy rooftop-level city, green cell tower; red X appears at 3 s · caption "poore shehar ka mobile internet band karna pada..."
- 4.1–15.0 (10.9 s) · high-angle street, blue auto, red group, arrow · green glowing road patch at 8–9 s "Dekho, yeh hai Udaipur ki Bekni Puliya." · red 3D text "12 DECEMBER" at 10–11 s · push-in to the auto cab, arrow on the green driver at 11–14 s.
- 15.0–19.8 · bike with two red riders meets the auto ("cut lagta hai"); green hero steps out, arguing at 18–19.7 s.
- 19.8–24.0 · **HOST cutaway** (dip-to-black in) · "Ab ajeeb baat suno… reports ke mutabik yeh behes…"
- 24.0–34.2 · low-angle close-ups of the argument; crowd with rods 27–28 s; attack 30–31 s; dip-to-black at 32.2 → hospital: green patient on a bed 33 s "Rahul Gayari ki maut ho jaati hai."
- 34.2–37.0 · jail: row of red figures behind bars, khaki police back view · "Police sirf 12 ghante mein, paanchon ladkon ko pakad leti hai."
- 37.0–41.6 · **HOST** "Ab socho agar baat sirf ek cut ki thhi… toh Udaipur mein itne bade protest ho kyun rahe hain?"
- 41.6–49.3 · jail interior, single green figure; red titles "HINDU" (43 s) and "MUSLIMS" (44 s) above groups; police-reporter interview at a desk (45–49 s).
- 49.3–51.3 · **real photo insert** with white border (burning barrel on a street) over the interview set · "Hindu-Muslim ban chuki hai."
- 51.3–56.5 · **HOST** "Aur yeh wahi Udaipur hai… jo 2022 mein tailor Kanhaiya Lal ke murder ke baad kai din band raha thha."
- 56.5–59.8 · top-down swarm of red and green figures · "Phir Sunday ko protest ke beech do groups aapas mein bhidh jaate hain…"
- 59.8–61.6 · whip + fast zoom into shop fronts on fire, red arrow, fire sprites · "aur Delhi Gate par do dukaanein jala di jaati hain."
- 61.6–70.9 · **HOST outro** (3 sub-beats) · "Islie hi mobile internet band karna pada kyunki… afwaah… toh woh poore shehar ko jala degi."

### V2 — Khan Sir Accident (PoH, 63.0 s, 14 shots)

Palette: fog greys #2F2F31 / #4E4E4F, black 86–88 % on host shots, map orange #BD6D2B. Mean saturation 46 (most muted).

- 0.0–1.2 · **HOOK split** · top: white Fortuner in fog, avatar; red bar "Khan Sir Accident"; 😱; host caption "Khan Sir ka accident..."
- 1.2–5.2 · night highway fog, Fortuner heading toward camera, impact audio line "ki takkar ki awaaz se…"; at 4 s a roadside house, a person wakes "paas mein rahe log tak jaag gaye".
- 5.2–9.8 · **HOST** "Lekin aadhi raat ko highway par aisa hua kya ki Fortuner jaisi mazboot gaadi aadhi pichak gayi?"
- 9.8–12.5 · map of Bihar (orange, red fill, blue "BIHAR") → red-filled Patna with blue pin text · fast dive (~18–27 %/s) · "Dekho, yeh hai Bihar, yeh hai Patna." · 12 s black → "aur yahan hai Ara."
- 12.5–23.2 (10.8 s) · Fortuner side view with driver at wheel; Hindi wedding banner "शादी में आपका स्वागत है" (13–15 s); front 3/4 view with red arrow (16–20 s); toll gate with red arrow (21–22 s) · slow pull-back (≈ −5.7 %/s).
- 23.2–29.1 · **HOST** "Ab takkar kaise hui, yeh samajhne se pehle… tumhein yeh samajhna padega… us raat is highway par dikh kitna raha thha?"
- 29.1–35.5 · high chase view of the white car in fog; a blue car emerges (33–34 s, arrow) "jab woh bilkul saamne aa jaaye."
- 35.5–39.8 · orange sand truck parked at left; red arrow 36–38 s · "ret se bhara hua ek truck khada thha."
- 39.8–47.5 · top-follow of the Fortuner → **rear-end impact** (42–44 s) → crumpled front with red arrow → close interior: driver with forehead blood decal and red arrow (45–47 s) "aur Khan Sir ke chehre par right eye ke paas… gehri chot lagti hai."
- 47.5–50.8 · a black Scorpio arrives; people in yellow and blue shirts run to the car · "Tabhi peeche chal rahi ek black scorpio se…"
- 50.8–56.0 · hospital bed (blue bed, grey pillow, monitors, dark blue curtain), red arrow; "Good news yeh hai ki aaj Khan Sir khatre se baahar hain" with thumbs-up pose (54 s).
- 56.0–63.0 · **HOST outro** "Lekin sabse ajeeb baat… khabar police ko… reportedly emergency number 112 se nahi, balki social media se mili."

### V3 — New Indian Army Headquarters (PoH, 82.7 s, 16 shots)

Palette: black 46–68 %, building warm brick/sand, map orange #E6814D.

- 0.0–4.0 · **HOOK split** · top: officers handing over a box to a figure in white kurta/vest; red bar "New Indian Army Headquarters"; round avatar; red text "79 Years" floating · caption "Indian Army ko azaadi ke poore 79 years baad…"
- 4.0–6.0 · Shaurya Bhawan diorama with soldiers and sign · "headquarter mila hai".
- 6.0–13.3 · South Block (dome, red brick) behind two officers on grid floor; "Lekin yeh sunke tumhara dimaagi hi hil jaayega…"; officers at desks 10–13 s; red neon "?" glow 11–12 s.
- 13.3–20.4 · India map → Delhi Cantt (yellow Hindi/English tag) → giant 3D "Delhi" text; ceremony figures hand the box · "Yahin 1 December 2026 ko…" · arrow.
- 20.4–24.3 · building "Shaurya Bhawan 40 acres": red arrow, huge red "40 acres", green football-field model "x22" · "yaani lagbhag 22 football grounds jitni jagah mein."
- 24.3–28.0 · cut-away view "8 floors", desks "5500" · "yahan sattar lagbhag 5,500 log kaam karenge."
- 28.0–31.3 · top view with yellow outline highlight tracing the two wings; rotunda with Ashoka-chakra-like roof.
- 31.3–33.6 · Army crest flag floats above; Ashoka Chakra icon · "…Ashoka Chakra se liya gaya hai."
- 33.6–39.2 · **HOST** "Army officers ne bataya thha ki yeh Chakra Delhi airport se udne wale planes mein baithe logon ko bhi dikhai dega."
- 39.2–49.6 (10.4 s) · building front with guards; "100 YEARS" red text; cash notes falling, "800 CRORE" (44–46 s); lone officer in front "79 YEARS", "wohi abhi kyun hua?" · camera slowly orbits low.
- 49.6–52.5 · group of officers on grid floor.
- 52.5–57.2 · South Block as museum: dinosaur skeleton on the roofline, red "MUSEUM" text (gag visual).
- 57.2–61.1 · South Block + desks, arrow · "…South Block mein to Army ke sirf kuch offices thhe."
- 61.1–74.1 (13.1 s) · extruded clay-brown Delhi map with huge red "DELHI" text; pins "RK Puram", "Shankar Vihar" with desks; grey "HUTMENTS" barracks with trucks/jeeps; "7,000 PERSON" text turns the barracks red.
- 74.1–82.6 · **HOST outro** "Aur PM Modi ne bhi khud bataya thha ki yeh hutments… World War 2 mein soldiers ko thehraane… ghodon ko baandhne ke liye…"

### V4 — Sheikh Hasina going back to Bangladesh (PoH, 87.4 s, 19 shots)

Palette: map orange #EE862A / #E5853B, slate #2E3738, wood tan, black.

- 0.0–3.0 · **HOOK split** · top: two officers and a hooded figure under a gallows with a red noose; red bar "Sheikh Hasina Faansi"; portrait avatar; host caption "Sheikh Hasina ko to Bangladesh ne faansi ki saza rakhi hai na…"
- 3.0–5.7 · green Bangladesh with flag on orange India; text "BANGLADESH", "16 December Victory Day".
- 5.7–8.5 · small figure at Delhi, red arrow, yellow dotted path to Bangladesh · "…jaane ka plan bana rahi hai."
- 8.5–13.1 · push into a **gallows platform miniature** on the map: 3 figures, red rope; fast push-in (~18 %/s) · "kya Bangladesh mein pair rakhte hi faansi par latka diya jaayegi?"
- 13.1–19.9 · dark-slate map of India, arrow on Bangladesh → green crowd of students on green Bangladesh · "2024 mein yahan students ne… aarop hai Sheikh Hasina ki sarkaar ke order par police ne…"
- 19.9–23.3 · red arrows, giant "1400" · "UN ke hisaab se kareeb 1400 log maare gaye."
- 23.3–29.3 · helicopter + figure flying to India with dotted path; tribunal building with red X "pesh hi nahi hui"; red 3D "17 Nov 2025".
- 29.3–33.2 · "International Crimes Tribunal" building diorama · "…ne Sheikh Hasina ko faansi ki saza suna di."
- 33.2–47.4 (14.2 s) · Bangladesh government badge, passport with red X ("mana kar diya"), name label + round portrait ("Humayun Kobir") over the map, figure with handcuffs, cage dropping over the figure, then gallows again with a green "BANGLADESH LAW" board.
- 47.4–58.3 · **HOST** "Supreme Court mein faansi ki saza ke khilaaf appeal, sirf starting ke 30 dinon ke andar hi ho sakti thi…"
- 58.3–64.2 · gallows close-up with President figure; round portrait ring "MR PRESIDENT"; red name text "Mirza Fakhrul Islam Alamgir"; BNP party badge card.
- 64.2–69.1 · India map zoom; passport line.
- 69.1–72.1 · Hasina figure in blue saree, handcuffs, red arrow on cuffs.
- 72.1–82.6 · cage with guard on top and smoke; Supreme Court diorama: judge arms raised, kneeling convict, red arrow; later a second figure on the left · "Supreme Court appeal sunegi."
- 82.6–87.4 · **HOST outro** "Nahi mila to Sheikh Hasina aur faansi ke beech sirf BNP wale President hi bachenge."

### V5 — Ambulances vs VIP Movements (PoH, 69.3 s, 18 shots)

Palette: asphalt greys #2C2C2E / #727378, red AIIMS ground #F02103, map tan #A37C34.

- 0.0–1.8 · **HOOK split** · top real night footage of a VIP convoy with source credit text; red bar "VIP Protocol my Foot"; 😡 + avatar; host "Upar iss viral video ko dekho…"
- 1.8–5.5 · night road, man standing out of the sunroof of a silver sedan, police SUV behind · fast pull-back (≈ −23 %/s) · "jahaan Tamil Nadu ke CM Vijay ka convoy sirf ek single lane mein chal raha hai".
- 5.5–10.4 · wide chase: one lane cleared, rest of the road crowded with autos/bikes · "autos, bikes aur aam janta bina…"
- 10.4–15.5 · **split-screen** real footage top + host bottom · "Aur ab zara in baaki netaon ke… jo vote maangte waqt toh haath jodke pairon mein girte hain".
- 15.5–22.7 · black void, politician on a chair slowly slumping; police cars with blue/red lights far behind · "ghatiya VIP bhoot ghusta hai… 25 gaadiyon ka kaafila… 50 siren bajakar poore shahar ko apne baap ki jaagir samajh lete hain."
- 22.7–29.2 · **HOST** "Sharm se doob marna chahiye aise netaon ko…"
- 29.2–36.5 · olive-tan India map, yellow outline, Kanpur dive; red circle on map; road with ambulance held by a traffic diversion; cutaway into the ambulance showing the patient · "…unki jaan chali gayi."
- 36.5–43.9 · red-ground diorama: AIIMS building and road; two ambulances blocked by red VIP SUVs; red arrow · "do ambulances ko rok diya gaya".
- 43.9–49.3 · Silchar map, convoy stops an ambulance (red SUV, ambulance with lights, camera pushes in).
- 49.3–52.3 · back to the sunroof scene.
- 52.3–55.9 · whips: street slap cutaway "ek zordaar tamaacha" (53–54 s); green highlighted lane flash 56–57 s "Sirf ek lane cover karke…".
- 56.7–61.2 · convoy shots with fast lateral moves; sunroof figure waves.
- 61.2–69.2 · **split-screen** real night footage + host outro "…janta ke tax ke paise ki gaadi mein baithkar janta ki hi saans ghontna koi VIP protocol nahi hai."

### V6 — Why Britishers Changed Capital (NR, 78.2 s, 16 shots)

Palette: orange #E03A05, parchment #FBC295, yellow #BD921E, blue #4769C7.

- 0.0–3.0 · title card (2 yellow boxes) over macro of a **finger pressing red pins** on a 3D map: "OLD CAPITAL", "CALCUTTA", then "NEW CAPITAL", "DELHI".
- 3.0–6.3 · host portrait on black, no captions.
- 6.3–15.4 (9.1 s) · tabletop parchment map with Greek-key border; red pill "1911"; dive into Bengal; yellow Bengal with blue text, red tag "CALCUTTA"; partition into blue Bengal and green "EASTERN BENGAL & ASSAM"; protesters with "VANDE MATARAM!" boards on the blue region.
- 15.4–22.2 · suited official at desk, second man's head in the foreground (OTS); book, lamp; map zoom; red banner "12 December 1911".
- 22.2–27.5 · official with red speech tag "Capital Shift to Delhi"; map zoom; blue arrows converge on Delhi (centrality); heavy zoom blur at 27 s.
- 27.7–33.3 · Qutub Minar billboard "DELHI SULTANATE", Taj Mahal billboard "MUGAL EMPIRE" (sic) behind small coloured land shapes.
- 33.3–39.0 · "RAISINA HILL" blue pill; a green hill extrudes from the orange ground, then a miniature street grid appears on top inside a blue rim.
- 39.0–46.0 · Edwin Lutyens figure with red name tag; "Viceroy's House" tag, hands placing the model; "Rashtrapati Bhavan" red 3D building; Herbert Baker figure.
- 46.0–57.0 · top-down city plan: red "PMO Office", "Home Ministry Office" (blue blocks), "Kingsway grand ceremonial road"; at 57–58 s camera flies low down the avenue toward India Gate with speed blur; green military truck.
- 59.0–70.0 · "Circular Parliament House", "Connaught Place" tags; **India Today** article card (torn paper edge, yellow highlight) 63–70 s.
- 70.0–75.5 · red Rashtrapati Bhavan + stacked cash block; red pill "15 crore".
- 75.5–78.2 · wooden treasure chest with Indian flag and gold coins (payoff).

### V7 — How to Survive Brake Fail (NR, 69.4 s, 23 shots)

Palette: car red-orange, cabin greys, blue shirt #4B70AE, mean saturation 93.

- 0.0–2.0 · title card "HOW TO SURVIVE BREAK FAIL" over dashboard macro (needle, speedo).
- 2.0–5.3 · foot on pedal macro; scared driver face; 4–5 s host cut (portrait on black).
- 5.3–7.0 · foot slams the pedal, macro with heavy DoF (soft grey cabin).
- 7.0–15.0 · hands on wheel, infotainment, side/over-shoulder cabin cam, road ahead.
- 15.0–21.0 · pedal macro; "BRAKE PRESSURE" tag with vertical green→red gauge (19–20 s).
- 21.0–29.7 · driver (teal jacket, beard) with a tag "NHAI HELPLINE" over his face, then "1033" tag; phone call, worried face.
- 29.7–34.0 · red hatchback outside, 3D engine cutaway appears over the hood (32–33 s).
- 34.0–42.0 · gear lever macro; inset circles "Manual Mode", "Paddle Shifters".
- 42.0–48.1 · red car with an engine inset badge, green arrow (direction) and red arrow (slowing), label "Engine Braking".
- 48.1–54.0 · arm on lever; car skids side-view with heavy motion blur.
- 54.0–58.3 · rear view on a city road with orange arrows, traffic lights.
- 58.3–61.0 · cabin: hands on wheel; red ✗ over a button (hazard/ignition "don't").
- 61.0–64.0 · car tumbles on the highway (impact ≈ 62.5 s).
- 64.0–69.4 · garage: mechanics, ticks "BRAKE FLUID: ✓", "BRAKING SYSTEM: ✓".

---

## 6. QUANTIFIED TARGET BANDS (measured)

| Video | Dur (s) | Hard cuts | Avg shot (s) | Cuts/min | Full host % | Mean luma | Mean sat | LUFS | LRA | True peak dBFS |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 Udaipur | 71.0 | 16 | 4.18 | 13.5 | 33 | 46 | 77 | −14.0 | 1.7 | −2.8 |
| V2 Khan Sir | 63.0 | 13 | 4.50 | 12.4 | 28 | 53 | 46 | −13.5 | 1.6 | −2.2 |
| V3 Army HQ | 82.7 | 15 | 5.17 | 10.9 | 17 | 63 | 57 | −14.1 | 2.1 | −1.6 |
| V4 Hasina | 87.4 | 18 | 4.60 | 12.4 | 18 | 68 | 67 | −13.6 | 1.1 | +0.2 |
| V5 Ambulance | 69.3 | 17 | 3.85 | 14.7 | ≈9 (+split) | 72 | 55 | −13.6 | 2.1 | −1.8 |
| V6 NR Capital | 78.2 | 15 | 4.89 | 11.5 | ≈4 | 120 | 130 | −15.6 | 3.1 | −0.3 |
| V7 NR Brake | 69.4 | 22 | 3.02 | 19.0 | ≈2 | 86 | 93 | −14.3 | 1.5 | 0.0 |

**Camera/motion bands (180 px-wide analysis frame)**

| Metric | PoH | NR |
|---|---|---|
| Median motion magnitude (px/frame) | 0.26–0.55 | 0.93–1.08 |
| 90th percentile motion | 1.05–3.03 | 5.06–5.60 |
| Median residual/parallax (px/frame) | 0.26–0.57 | 0.55–0.99 |
| Typical hero push/pull (apparent scale per s) | 1.5–3.5 % | 3–15 % |
| Punch/dive | 15–30 % | 30–100+ % |
| Whips per video (≥3× median motion) | 1–8 | 10–11 |

**Dip-to-black events [M]:** V1 5, V2 3, V3 2, V4 3, V5 0, V6 0, V7 2.

**Spectral band share of audio (magnitude share, low <250 Hz / mid 250–2k / high 2–8k):** PoH 24–28 % / 39–41 % / 32–38 %; NR 21–23 % / 50–52 % / 27 %. NR is more mid-heavy (voice-forward), PoH has more low and high (music/FX presence).

---

## 7. CAMERA COOKBOOK (named moves, parameters Kimi must implement)

Implementation notes: all moves are keyframed with **Bezier ease-in-out** (ease-out only for punches). Camera rigs: an Empty "pivot" + camera child so moves are composable. Every camera has lens (mm), sensor 36 mm, DoF focus object, f-stop. Speeds are *apparent scale change per second* (what was measured).

| ID | Name | Use | Parameters |
|---|---|---|---|
| C1 | **Hero push-in** | default for a subject for 4–7 s | push 1.5–3.5 %/s, lens 35–50 mm, f/2.0–2.8, focus on subject, slight drift ±0.3° |
| C2 | **Slow pull-back reveal** | establishing/explain scale | −2…−6 %/s over 5–10 s, lens 28–35 mm |
| C3 | **Diorama high-angle orbit** | miniatures (court, gallows, building) | pitch 35–60° down, orbit 8–20° over the shot, lens 35 mm, f/2.8 tilt-shift look |
| C4 | **Map dive** | zoom from country to the exact spot | 15–30 %/s, ease-out, 0.8–1.5 s; cut to the diorama on the same spot |
| C5 | **Punch-in** | emphasis on a word | 8–20 %/s for 0.5–1.0 s, ends in a hold |
| C6 | **Whip / impact** | transitions, crash, fire reveal | ≥60 %/s for 3–8 frames with motion blur, cut mid-whip |
| C7 | **Chase/top-follow** | cars (V2, V5) | camera above/behind at 25–35° pitch, matches car speed, soft sway |
| C8 | **Low-angle hero** | people, sunroof figure, officials | camera 0.3–1.0 m high, lens 28–35 mm, slow push |
| C9 | **Fast aerial sweep** | street fly-through (V1 ≈ 8 s) | 3–6 % of frame width per frame, motion blur on |
| C10 | **Macro hand shot (NR)** | finger on pin, hand on gear lever | lens 50–85 mm, f/1.8, focus on fingertip, handheld noise 0.2–0.5° |
| C11 | **OTS with foreground head (NR)** | dialogue/desk scenes | foreground head 20–30 % of frame, out of focus |
| C12 | **Handheld micro-shake** | NR cabin/POV | noise 0.1–0.4° at 2–4 Hz, 1–3 px translate |
| C13 | **Lateral track** | convoy flybys | 5–10 %W/s lateral, parallax on foreground poles |
| C14 | **Top-down plan view** | crowds, city plan, desks | pitch 85–90°, slow push, lens 35 mm |

**Shot duration rules** (from measured shots): hero 4–7 s (max 11 s); punch/whip shots 0.2–1.5 s; host cutaways 3.6–11 s; hook 1.2–6 s.

**Per-shot DoF rule:** shallow (f/1.8–2.8) on miniatures, hands, faces; deep (f/5.6+) on wide night streets (but keep fog).

---

## 8. LIGHTING AND LOOK RECIPES

Author lights in linear space. Use a **look pass** afterwards (FFmpeg chain in Appendix E) for bloom, vignette, grain.

### 8.1 Presets

| Preset | Used in | Setup |
|---|---|---|
| **L1 Night street fog** | V1, V2, V5 | World colour ≈ #0B0D10 strength 0.15; volumetric fog density 0.01–0.03 (anisotropy 0.3); 1 big soft area light (cool #9DB2D6, power 400–800 W) from above-behind as moon; sodium street lamps (#FFB060) as spot/point lights with visible glow; headlights (white-blue) as spots; wet asphalt: roughness 0.35, slight reflection; mean luma 46–72 |
| **L2 Grid diorama void** | V3, V4 court, V5 chair | World black (strength 0); floor charcoal #17181A roughness 0.5 with grid lines (white, 1–1.5 px at 720w, spacing ≈ 1 unit) and "+" markers at intersections; floor fades to black via radial gradient/fog; key = large soft area light from camera-left top (neutral warm #FFF2E0), fill 15 %, rim light from behind (cool #BFD4FF); soft contact shadows |
| **L3 Map table** | V4, V2, V3 Delhi, V5 | Dark slate base #2E3A44 + faint grid + radial lines; land colour orange #E8832A (PoH) with white rim; key from top-left, strong ambient occlusion; tilt-shift DoF; slight vignette |
| **L4 Interior practical** | jail, hospital, police, garage | Warm practical lamps (2700–3200 K) + cool window/monitor fill (5600–7000 K); monitor screens emissive; visible light cones with light fog |
| **L5 NR tabletop** | V6, V7 | Bright high-key: warm key 3200–4000 K strong, cool fill, colourful bounce from ground; flat saturated materials; standard (not AgX) view transform to keep #E03A05-type colours |
| **L6 Fire/emergency** | V1 fire, ambulance lights | Flickering orange point lights (noise on power ±30 %), red/blue rotating police lights as emissive + point lights |

### 8.2 Colour management

- PoH: **AgX or Filmic**, "Medium High Contrast"-type look; exposure −0.3…+0.3; mean luma target 46–72 (analyzer must confirm).
- NR: **Standard** view transform (flat saturated colours), exposure 0…+0.5; saturation target 93–130.
- Vignette strength ≈ 0.25–0.35; light film grain (σ ≈ 2–3 at 8-bit).

### 8.3 Common materials

- **Clay mannequin:** Principled BSDF, base colour per colour code, roughness 0.55–0.65, subsurface 0.05–0.10 (warm), tiny noise bump (scale 300, strength 0.02), sheen 0.2 on cloth.
- **Brick/stone:** tileable CC0 textures from ambientCG/Poly Haven; roughness 0.8; bump 0.3.
- **Car paint:** Principled, metallic 0.6, roughness 0.25, clearcoat 1.0; silver for CM car, white for Fortuner, red for NR hatchback.
- **Wet asphalt:** dark #1B1C1E, roughness 0.35, specular 0.5.
- **Inverted-hull outline (NR):** duplicate mesh, Solidify modifier thickness −0.004…−0.008 (flip normals), white emission material.

---

## 9. CHARACTER SYSTEM

### 9.1 Required character families

| Family | Needed for | How to build |
|---|---|---|
| **F1 Clay mannequin** (PoH) | crowds, antagonists, victims | One rigged base body (MB-Lab/MakeHuman export or Quaternius), clothing variants (hoodie, shirt, trousers, sneakers), 6–8 curly/short hair meshes, one material per colour code. Variation by scale ±4 %, pose, hair. |
| **F2 Stylised realistic** (PoH hero people, NR) | named people, officers | Image-to-3D (Section 15) or CC0/CC-BY humans; PBR skin; clothing textures; facial rig with 6–8 blendshapes (neutral, smile, worry, shout, shock, closed eyes). |
| **F3 Figurine** (maps) | miniature scenes | Use F1/F2 at 1/50 scale, add tilt-shift DoF; simplified materials. |
| **F4 Crowd** | swarms | Instance 40–120 F1 meshes with 6–10 pose variations; GPU instancing / geometry nodes `Instance on Points`; two colour groups. |

**Likeness note:** the references show named real people as stylised figures with name labels. For the owner's videos, prefer generic stylised figures + a name label/portrait circle; avoid photoreal likenesses of real people, and avoid graphic violence (see Section 18).

### 9.2 Pose and action library (observed; build all)

Idle sway, arms-raised cheer (judge), kneeling plea, sitting on chair (slump/tilt), standing in a sunroof and waving, phone to ear, pointing, fighting stance with rod raised, grabbing/arguing, handing over a box with two hands, salute, noose adjustment by two officers, standing guard, handcuffs on wrists, cage drop (rigid body + dust), helicopter flyby with figure, walking on a map (small), crowd running, jogging toward a car, lying injured on a bed with a bandage and thumbs-up, looking scared in a car, foot slam on pedal, hand on steering/gear lever.

**Animation sources:** (a) Mixamo FBX packs downloaded **once by the owner** (needs Adobe login; Kimi cannot log in) into `assets/animations/mixamo/`; (b) Quaternius CC0 animated characters; (c) hand-keyed poses with a pose library (pose-to-pose, 6–12 frames per transition) — enough for this style.

### 9.3 Facial/hair rules

- Hair is a significant part of the PoH polish: use sculpted clumps (curly/wavy) not flat caps; same colour as the mannequin or dark brown/black on realistic people.
- Eyes: simple glossy spheres with a small catch-light; eyebrows as thin meshes.
- Blood/injury: decal with alpha (forehead), keep it small, non-gory.

---

## 10. ENVIRONMENT / SCENE TEMPLATES (build once, reuse)

| Template | Contents | Notes |
|---|---|---|
| **T1 Night street/highway** | road with dashed white lines, median barrier (black/white kerb stripes), lamp posts every 18–25 m, buildings silhouettes, fog, car fleet (silver sedan, police SUVs with lights, autos, bikes, trucks, ambulance) | highway version (V2) wider, flat horizon; city lane version (V1) has shop fronts with awnings, fruit stalls |
| **T2 Grid diorama** | floor with grid and plus markers, optional round platform with yellow dashed ring (V3), plinth for a building | add soft spot light pool under the subject |
| **T3 Map table** | extruded GeoJSON/Natural Earth country/state with white rim, dark slate base, grid + radial lines, pins, flags, dotted-path curve | see Appendix C.4 |
| **T4 Interiors** | jail cell (bars, bench), hospital (bed, monitors, curtain), police station (desk, chairs), courtroom (bench, rail, kneeling spot, scales emblem), garage (lift, tool wall, mechanics) | each ≈ 4×4 m playable area, props instanced |
| **T5 NR tabletop** | leather desk, parchment map with Greek-key metal border, book, lamp, phone, pen; camera at table level | hands as a rigged pair (F2) |
| **T6 Car interior POV** | dashboard, steering wheel, pedals, gear lever, infotainment, seats, windows with moving road backplate | macro-friendly, high-res textures |
| **T7 Crowd swarm** | top-down plane of figures in two colours | geometry-nodes instancing |
| **T8 Billboard backdrop** | large card plane with photo (Qutub, Taj) behind the map, slight DoF | use PD/CC photos or generated art with licence cleared |
| **T9 VFX kit** | fire sprites, smoke, falling cash, sparks, red neon glow, glow zone on road | use image-sequence planes (Poly Haven/CC0 smoke & fire) and particles |
| **T10 Infographic props** | football-field mini model ("x22"), money stack, treasure chest, passport, flag poles, badge cards, newspaper card | small reusable GLBs |

**Scale/units:** 1 Blender unit = 1 m for streets/interiors; dioramas ~0.3–1.0 m tall; maps 6–10 m wide. Never mix unit systems within one scene.

---

## 11. OVERLAY / GRAPHICS SYSTEM

All overlays are **data-driven** (`overlays[]` in `shot_plan.json`). Two render paths: **in-scene 3D** (arrows, labels that sit on the diorama; they receive perspective and DoF) and **2D screen-space** (hook bar, avatar, captions, source credit text, photo frames). Reference-matched specs:

| ID | Overlay | Spec [M]/[O] |
|---|---|---|
| O1 | **Red arrow** | Block arrow, fill pure red #FF1917 (reference samples #EA140B–#FF1917), white outline ≈ 8 px at 720w, soft drop shadow, tilt in 3D, points to target. Animation: pop-in with overshoot (scale 0 → 1.15 → 1.0 in 8–10 frames), then bob 10–15 px along its axis at ~1.2 Hz until out. Frequency: 1 arrow per 3–5 s in explanatory shots. |
| O2 | **Big red 3D text** | Heavy rounded sans (Lexend Bold/Baloo-like), fill red, white outline 4–6 px, soft shadow; tilted with the scene's perspective; pop-in 8 frames; used for numbers/names ("40 acres", "79 YEARS", "1400", "800 CRORE", "7,000 PERSON", "12 DECEMBER", "HINDU", "MUSLIMS", "South Block", "MUSEUM"). |
| O3 | **Name plate** | cream/white rounded rectangle with red text ("Shaurya Bhawan"), stands as a 3D plaque above the building |
| O4 | **Person tag** | round portrait (white ring 4 px) + red name text above (V4); NR variant = red speech tag with a tail pointer |
| O5 | **Red ✗ / green ✓** | red cross ≈ 15 % of frame width over a refused item; green ✓ in checklist rows |
| O6 | **Floating red "?"** | neon-glow red question mark, slow float and pulse (V3) |
| O7 | **Dotted path** | yellow dotted curve with arrowhead along the route (flight/escape) |
| O8 | **Zone highlight** | glowing green plane over a road/area (V1 8–9 s, V5 56 s) with soft edge and pulsing opacity 0.6–0.9 |
| O9 | **Photo frame** | evidence photo with 6–8 px white border, slight drop shadow, scale-in; 2D layer or textured plane |
| O10 | **Hook title bar** | pure red #FD0001 rectangle, thin white border, white text (Lexend Regular/Medium), about 78 % of frame width, centre y ≈ 0.45 H; 😱/😡 emoji at the divider; round avatar right |
| O11 | **Source credit** | tiny white text at the very top of real footage ("Source - …") |
| O12 | **Yellow outline highlight** | animated outline tracing a building footprint (V3 28–31 s) |
| O13 | **Radial arrows (NR)** | blue arrows converge to a point (V6 24–27 s) |
| O14 | **Pill label (NR)** | glossy blue/red pill with white bold text ("RAISINA HILL", "1911", "15 crore") |
| O15 | **Gauge (NR)** | vertical bar green→yellow→red beside "BRAKE PRESSURE" red tag |
| O16 | **Inset badge (NR)** | dark circle with white rim containing an icon/cutaway at a corner |

**Text rules:** Latin script Hinglish uses Lexend/Quicksand-like rounded sans. **Devanagari signs** (e.g., "शादी में आपका स्वागत है", "दिल्ली छावनी") must be rasterised with a shaping engine (Pillow + libraqm, Pango or HarfBuzz) and applied as textures; Blender's text object does **not** shape Devanagari correctly. Use Noto Sans Devanagari; no letter-spacing, no uppercase transform.

---

## 12. CAPTION SYSTEM (PoH)

Measured on clean frames: two-line block spans **y = 0.702–0.765 H** (V2 frames), width up to **x = 0.17–0.83 W**, line pitch ≈ 47 px at 720w (≈ 1.15–1.2 × font size), font size ≈ 40 px at 720w (≈ 60 px at 1080w).

- **Font:** rounded geometric sans, looks like **Lexend SemiBold** (alternatives: Quicksand Bold, Outfit SemiBold). Hinglish in Latin script, sentence case, minimal punctuation; ellipsis "…" at breaks.
- **Style:** white fill; dark outline 2–3 px (at 720w) with soft shadow; no background box; no karaoke highlight.
- **Chunking:** phrases of 3–9 words, split into ≤2 lines (≤ ~26–30 characters per line), displayed for **1.5–3 s**; change on phrase boundaries; sometimes the same phrase persists across a cut.
- **Position:** centre-x, centre-y ≈ 0.733 H on full-frame shots; on the hook split-screen the host caption sits lower (≈ y 0.82).
- **Capitalisation:** proper nouns capitalised ("Khan Sir", "Vijay", "Tamil Nadu"); English words kept in English ("Good news", "convoy", "single lane").
- **NR:** no burned-in captions in the two analysed clips; use labels instead.

Implementation: ASS subtitles burned by libass (Appendix D) using word timestamps from WhisperX (Section 13).

---

## 13. AUDIO AND VO SYNC

**Targets [M]:** −14 LUFS integrated (NR capital −15.6), LRA ≤ 3.5, true peak ≤ −1 dBTP, silence <1 %. Heavy compression/limiting (LRA 1–2 in PoH).

**Mix (recommended; the references could not be listened to):**

| Layer | Level (relative to VO) | Notes |
|---|---|---|
| VO | 0 dB (−16 LUFS before master) | EQ: high-pass 80 Hz, +2 dB presence 3–4 kHz, de-ess, compressor 3:1 |
| Music bed | −18…−22 dB under VO (sidechain duck 6–8 dB) | steady, low-mid texture; royalty-free |
| SFX | −8…−12 dB | whoosh on whips and dips, hit on arrow/number pops, impact on crash, siren/horn per scene, camera shutter on photo inserts; **not on every cut** (only 20–40 % of cuts carry a transient) |

**Sync method**

1. Input: the owner's Hindi VO file (wav/mp3) + script text.
2. Run **WhisperX** (language `hi`) to get word timestamps; fallback `faster-whisper` with `word_timestamps=True`. Because the script is Hinglish (Latin), keep a mapping script-line ↔ Hindi speech; align by DP (see skill note: sentence-level DP on the 10 ms RMS envelope with pause dips) if ASR text is poor.
3. Build caption phrases from words (rules in Section 12), write `captions.ass`.
4. Shot boundaries = phrase boundaries; **visual changes lead the word by 3–6 frames (0.1–0.2 s)** (inference from standard practice; verify by listening).
5. Always verify by listening to a rendered preview; if the build box cannot play audio, plot waveform + caption timeline and have the owner check.

---

## 14. TOOL STACK AND ENVIRONMENT SETUP

### 14.1 Report first
Before installing anything Kimi must run and report: `nvidia-smi`, `nproc`, `free -g`, `df -h /workspace`, `lsb_release -a`, `python3 --version`, and whether outbound internet works (`curl -sI https://download.blender.org | head -1`). If the box has no root or no internet, say so and ask the owner; do not improvise.

### 14.2 Stack

| Purpose | Tool | Version | How |
|---|---|---|---|
| 3D render (main) | **Blender** (EEVEE Next for speed, Cycles for hero shots) | 4.2 LTS (4.2.3) | official tarball (script A); fallback `pip install bpy` (needs matching Python) |
| Video/audio | **FFmpeg** with libx264, libass, libfreetype, harfbuzz | ≥ 5 | apt |
| Python | venv with numpy, scipy, opencv-headless, pillow (+libraqm), shapely, geopandas, pyproj, trimesh, mapbox-earcut, pygltflib, pyloudnorm, soundfile, librosa, fonttools | 3.10–3.11 | pip |
| ASR/alignment | **WhisperX** (+ faster-whisper) for Hindi word timestamps; torch CUDA | latest | pip |
| GLB tooling | glTF Transform CLI, gltfpack | latest | npm (optional) |
| Fonts | Lexend, Quicksand, Noto Sans Devanagari, Baloo 2, Fredoka, Outfit (all OFL) | – | git sparse checkout of google/fonts |
| Map data | Natural Earth 10 m (India-perspective countries + admin-1 states) | – | download zip (script A); verify the file name/URL, they may change |
| Asset libraries | Poly Haven (CC0), ambientCG (CC0), Quaternius (CC0), Kenney (CC0), MakeHuman/MB-Lab bases | – | download by hand/API |
| Image→3D (optional, owner-approved) | Hunyuan3D-2.x, TRELLIS, TripoSR | check repo | GPU, weights from Hugging Face |
| QA | `analyze_video.py`, `sheets.py`, `compare_to_reference.py` (in zip) | – | python |

**Why Blender, not three.js:** physically based lights, volumetrics, true DoF/motion blur, hair/cloth, GLB import/export, Python API, headless GPU rendering. The previous browser-based tools could not deliver this quality.

**EEVEE headless note:** EEVEE needs an OpenGL context. Use `xvfb-run -a blender -b …` (or NVIDIA EGL if available). If EEVEE fails on this host, use Cycles with 48–64 samples + OptiX/OIDN denoise for everything, or a hybrid (EEVEE for dioramas, Cycles for hero close-ups). Measure both in the smoke test and report seconds/frame.

### 14.3 Install
Run Appendix A (`setup_env.sh`). It continues past failures and prints a PASS/FAIL summary; send that summary to the owner.

### 14.4 Smoke tests (all must pass)

| # | Test | Pass condition |
|---|---|---|
| T1 | `nvidia-smi` | GPU listed, ≥ 24 GB |
| T2 | `ffmpeg -filters` has `ass`, `vignette`, `sidechaincompress`, `loudnorm`, `xfade`, `rgbashift` | all present |
| T3 | `blender -b --python smoke_blender.py -- cycles` | prints `GPU backend OPTIX` (or CUDA), writes PNG, prints seconds |
| T4 | `xvfb-run -a blender -b --python smoke_blender.py -- eevee` | writes PNG, prints seconds |
| T5 | Pillow raqm: render "शादी में आपका स्वागत है" with Noto Sans Devanagari | conjuncts correct (`features.check('raqm')` is True) |
| T6 | `python -c "import whisperx, cv2, trimesh, shapely, geopandas"` | no errors |
| T7 | `fc-list | grep -i -E "lexend|quicksand|devanagari"` | fonts listed |
| T8 | Appendix C scripts compile and the 2-second demo (cube + red arrow + caption) renders to mp4 | file plays, analyzer runs |

---

## 15. ASSET SOURCING AND LICENSING

| Need | Source | Licence | Note |
|---|---|---|---|
| HDRIs, textures, small models | Poly Haven (api.polyhaven.com) | CC0 | prefer 2K textures for speed |
| PBR textures | ambientCG | CC0 | brick, asphalt, plaster, wood, fabric |
| Characters, vehicles, city kits | Quaternius, Kenney | CC0 | good base for mannequins and cars |
| Human base meshes | MakeHuman, MB-Lab (Blender add-on) | check each (MakeHuman assets CC0; MB-Lab AGPL add-on, output free) | rig with Rigify |
| Animations | Mixamo (owner downloads FBX once), CMU mocap BVH, Quaternius | Mixamo: free for projects, no redistribution of the pack | store in `assets/anim/` |
| Models for specific props (Fortuner-like SUV, ambulance, auto-rickshaw, AIIMS-like building) | Sketchfab downloadable CC0/CC-BY, or image→3D | per model | log each in `ATTRIBUTION.md`; avoid "NC/ND" if monetising; avoid trademarked logos |
| Map geometry | Natural Earth | public domain | use India-perspective boundary file for Indian audiences |
| Fonts | Google Fonts | OFL | |
| Music/SFX | Pixabay, Mixkit, Freesound (CC0 filter), YouTube Audio Library | check each | store licence text |

**Asset intake checklist (every GLB):** import → apply scale (1 unit = 1 m) → origin at feet/base centre → forward = −Y (Blender) → recalc normals → remove duplicate materials → decimate if >150k tris → bake or check textures ≤ 2K (hero 4K) → export `assets/glb/<name>.glb` → add a 512 px thumbnail and a JSON (`height_m`, `pivot`, `anchor points: head, hand_l, hand_r, top`) used by arrows/labels.

**Image→3D (optional):** generate or draw a clean front/three-quarter concept (flat lighting), run image-to-3D on the GPU, then **clean up** (retopology/decimate, fix normals, re-texture if needed). Check the model's licence terms before use. Output rigged by Mixamo/Rigify if the character must move; static props need no rig.

---

## 16. PIPELINE ARCHITECTURE

### 16.1 Folder layout
```
/workspace/projects/<video>/
  inputs/   script.txt  vo.wav  host/*.mp4  evidence/*.jpg
  plan/     shot_plan.json  captions.ass
  render/   draft/S001/%04d.png  final/S001/%04d.png
  comp/     S001.mp4 … hook.mp4  video_noaudio.mp4
  audio/    master.wav
  out/      final.mp4  contact_sheet.jpg  report.md
/workspace/kit/            # reusable code (written once)
  scenes/  templates T1…T10
  actors/  mannequin.py, human.py, crowd.py, anim.py
  cams/    moves.py (C1…C14)
  fx/      arrows.py, labels.py, zones.py, fire.py, cash.py
  post/    look.sh, captions.py, compose.py, audio.sh
  qa/      analyze_video.py, sheets.py, compare_to_reference.py
```

### 16.2 Stages

| Stage | What | Tool |
|---|---|---|
| S0 | ingest VO/script/host clips | ffprobe |
| S1 | word timestamps | WhisperX |
| S2 | **shot plan** (Claude writes `shot_plan.json` per Appendix B) | – |
| S3 | asset check: list missing GLBs/textures/animations, fetch or ask | script |
| S4 | **draft render** 540×960, EEVEE, 32 samples | Blender (parallel processes) |
| S5 | QA sheets + numeric check; owner approves | `sheets.py`, `compare_to_reference.py` |
| S6 | **final render** 1080×1920 | Blender |
| S7 | compositing: hook split, host cutaways, 2D overlays, captions, look pass, dips/whips | FFmpeg + Pillow |
| S8 | audio mix + loudness master | FFmpeg |
| S9 | final analyzer vs target bands; write `report.md` | python |

**Parallelism:** one Blender process per 6–8 GB VRAM, at most 4 on GPU, remaining CPU cores for FFmpeg/Pillow. Split frame ranges, not shots, when a single shot is long.

**Speed estimates (to be measured, not promised) [I]:** EEVEE Next 1080×1920 with raytracing on a 48 GB-class GPU ≈ 1–3 s/frame → 2,400 frames (80 s) ≈ 40–120 min. Cycles hero frames at 64 samples + denoise ≈ 5–20 s/frame.

### 16.3 The shot plan
Appendix B defines `shot_plan.json`. Kimi implements a renderer that **only** reads this file. Every creative decision (shot type, camera move ID, light preset, overlay IDs, timings) lives there.

---

## 17. QA

**Automated checks after each render**

1. No black/frozen frames inside a shot (mean luma > 3 and frame diff > 0.2 except designed holds).
2. Caption box inside x 0.10–0.90 W, y 0.68–0.80 H; ≤ 2 lines; no overlap with the arrow/labels > 20 % area.
3. Cuts/min, mean luma, mean saturation, motion percentiles, LUFS within the bands in Section 6 (`compare_to_reference.py`).
4. Flicker: per-frame mean luma jump > 12 levels without a cut → flag (shadow cache/noise).
5. Contact sheet: 1 frame/s labelled with shot ID, red border on cuts.

**Visual review checklist (look at the sheet)**

- Every shot has a clear subject, readable in 0.3 s; one idea per shot.
- Overlay present when a number/name/place is spoken.
- Colour code correct (green hero, red antagonists).
- Camera moving in every shot; no dead stills longer than 1.5 s (except host).
- **Scene-logic checks (owner's earlier complaints):** vehicle collision direction as scripted (rear-end vs head-on); patient lying straight on the bed, **inside** the scanner when scanning; people not clipping through seats; shadows grounded; feet on ground; clothes not intersecting; hands holding objects.
- No milky haze (fog + bloom too strong): shadows must still reach ≈ luma 5–13 (5th percentile).
- Hair has volume (not a flat cap); faces readable at 360 px width.

**Typical failure → fix**

| Failure | Fix |
|---|---|
| Washed-out/milky | lower fog density, bloom threshold up, check view transform |
| Flicker in EEVEE | fix shadow resolution, disable noisy volumetrics, increase samples, use denoise |
| Moiré on textures | texture normal ≤ 0.45, repeat ≤ 9 or use mipmaps/filter |
| Camera under the ground/water | clamp camera height ≥ floor + 0.75 |
| Offset sets (x=1000) | add offset to camera position and target |
| Text clipped | measure text box in pixels before placing |
| Devanagari broken | rasterise with raqm/Pango, apply as texture |
| Foot sliding | pin root or use pose-to-pose rather than walking in place |

---

## 18. COMPLIANCE AND SAFETY NOTES

- **Real people:** references show named public figures as stylised characters with name labels. In the owner's videos prefer generic stylised figures with a name label or portrait circle; avoid realistic likenesses and avoid claims the script cannot source. The owner is responsible for the factual script.
- **Violence/death:** references show a gallows scene, a crash with a small blood decal and a street fight. Keep it non-graphic; no gore; platform rules (YouTube/Instagram) can limit monetisation.
- **Maps:** for Indian audiences use India's official boundary (Natural Earth India-perspective file); verify before publishing.
- **Licences:** only use assets whose licence allows the use; keep `ATTRIBUTION.md`. No copying of another creator's characters, logos, avatar or channel branding. Do not use the references' footage in the owner's output.
- **Host A-roll:** must be the owner's own recorded footage (or omitted). Do not imitate another real person's face.
- **Music/SFX:** royalty-free only.

---

## 19. WHY THE PREVIOUS ATTEMPT LOOKED BAD (hypotheses; the output was not seen)

The owner reported a bad video from a browser-based code tool. Likely causes (inference): no shot plan (one-shot generation), primitive/procedural models instead of real GLBs, no lighting design or post (bloom, vignette, DoF), static or aimless camera, no overlay/caption system, no iterative QA on contact sheets, and no numeric target to compare against. This guide fixes each by design: shot plan → asset library → light presets → camera cookbook → overlay kit → QA bands.

**What the owner should send next (cheap, high value)**

1. `nvidia-smi` output from the cloud box (GPU model).
2. Does the box have root and internet? (Kimi will report.)
3. Host face-cam footage rules: will the owner provide face-cam clips for the hook and cutaways, or should hooks use a 3D narrator? Channel avatar image and channel name.
4. Which look first: **PoH dark** or **NR bright**?
5. Mixamo animation pack download (idle, talk, point, walk, run, fall, kneel, sit, salute, cheer, fight).
6. The 4 missing reference videos (especially the 2 long ones). See Appendix G.
7. A sentence about the reference audio (music mood, SFX types) because audio was only measured, not heard.

---

# APPENDICES

## APPENDIX A — `setup_env.sh`

```bash
# FILE: setup_env.sh
#!/usr/bin/env bash
# Pro 3D shorts build box. Ubuntu 22.04/24.04, run as root, NVIDIA driver already installed.
# Continues past failures; prints a PASS/FAIL summary at the end.
set -uo pipefail
WORK=${WORK:-/workspace}
BLENDER_VER=${BLENDER_VER:-4.2.3}
mkdir -p "$WORK"/tools "$WORK"/venv "$WORK"/projects "$WORK"/refs "$WORK"/kit \
         "$WORK"/assets/{glb,tex,hdri,fonts,anim,sfx,music,ne}
exec > >(tee -a "$WORK/setup.log") 2>&1
RESULTS=()
ok(){ RESULTS+=("PASS  $1"); }
bad(){ RESULTS+=("FAIL  $1"); }
step(){ echo; echo "=== $* ==="; }

step "System packages"
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y ffmpeg xvfb git git-lfs wget curl unzip xz-utils sox libsndfile1 \
  python3-venv python3-pip build-essential fontconfig libfontconfig1 libharfbuzz0b libraqm0 \
  libgl1 libegl1 libxi6 libxrender1 libxkbcommon0 libsm6 libxext6 libxfixes3 libxxf86vm1 \
  libvulkan1 mesa-vulkan-drivers fonts-noto-core \
  && ok "apt packages" || bad "apt packages"

step "Blender $BLENDER_VER"
cd "$WORK/tools"
if [ ! -x "$WORK/tools/blender/blender" ]; then
  wget -q "https://download.blender.org/release/Blender${BLENDER_VER%.*}/blender-${BLENDER_VER}-linux-x64.tar.xz" -O blender.tar.xz \
   && tar -xf blender.tar.xz && mv "blender-${BLENDER_VER}-linux-x64" blender && rm -f blender.tar.xz
fi
if [ -x "$WORK/tools/blender/blender" ]; then
  ln -sf "$WORK/tools/blender/blender" /usr/local/bin/blender
  blender -b --python-expr "import bpy;print('BLENDER',bpy.app.version_string)" | grep BLENDER && ok "blender" || bad "blender run"
else bad "blender download (try: pip install bpy)"; fi

step "Python venv + libraries"
python3 -m venv "$WORK/venv"
# shellcheck disable=SC1091
. "$WORK/venv/bin/activate"
pip install -U pip wheel setuptools
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121 || echo "torch cu121 failed"
pip install numpy scipy opencv-python-headless pillow shapely geopandas pyproj trimesh mapbox-earcut \
            pygltflib pyloudnorm soundfile librosa fonttools requests tqdm \
  && ok "python libs" || bad "python libs"
pip install faster-whisper whisperx && ok "whisper stack" || bad "whisper stack (use faster-whisper only)"
python - <<'PY' && ok "PIL raqm (complex-script shaping)" || bad "PIL raqm missing (Devanagari shaping)"
from PIL import features; assert features.check('raqm')
PY

step "Fonts (Lexend, Quicksand, Noto Devanagari, Baloo 2, Fredoka, Outfit)"
cd "$WORK/tools"
if [ ! -d gfonts ]; then
  git clone --depth 1 --filter=blob:none --sparse https://github.com/google/fonts.git gfonts
  (cd gfonts && git sparse-checkout set ofl/lexend ofl/quicksand ofl/notosansdevanagari ofl/baloo2 ofl/fredoka ofl/outfit)
fi
mkdir -p /usr/local/share/fonts/gfonts "$WORK/assets/fonts"
find gfonts -name '*.ttf' -exec cp {} /usr/local/share/fonts/gfonts/ \; 2>/dev/null
# make static instances of variable fonts (libass handles static fonts best)
for spec in "Lexend[wght].ttf:600:Lexend-SemiBold" "Lexend[wght].ttf:700:Lexend-Bold" "Quicksand[wght].ttf:700:Quicksand-Bold"; do
  f=${spec%%:*}; rest=${spec#*:}; w=${rest%%:*}; out=${rest#*:}
  src=$(find gfonts -name "$f" | head -1)
  [ -n "$src" ] && fonttools varLib.instancer "$src" wght="$w" --update-name-table -o "/usr/local/share/fonts/gfonts/$out.ttf" 2>/dev/null
done
fc-cache -f
fc-list | grep -i -E "lexend|quicksand|devanagari" | head -5
fc-list | grep -qi lexend && ok "fonts" || bad "fonts (check google/fonts clone)"

step "Natural Earth (India-perspective countries, admin-1)"
cd "$WORK/assets/ne"
for z in ne_10m_admin_0_countries_ind ne_10m_admin_1_states_provinces; do
  [ -f "$z.shp" ] || { wget -q "https://naciscdn.org/naturalearth/10m/cultural/$z.zip" -O "$z.zip" && unzip -oq "$z.zip" && rm "$z.zip"; }
done
ls *.shp 2>/dev/null | head && ok "natural earth" || bad "natural earth (use github nvkelso/natural-earth-vector sparse clone)"

step "Node tools (optional)"
if command -v npm >/dev/null 2>&1; then
  npm i -g @gltf-transform/cli gltfpack 2>/dev/null && ok "gltf tools" || bad "gltf tools (optional)"
else bad "npm missing (optional)"; fi

step "FFmpeg capability check"
miss=""
for f in ass vignette sidechaincompress loudnorm xfade rgbashift blend; do ffmpeg -hide_banner -filters 2>/dev/null | grep -qw "$f" || miss="$miss $f"; done
[ -z "$miss" ] && ok "ffmpeg filters" || bad "ffmpeg missing filters:$miss"

step "GPU"
nvidia-smi --query-gpu=name,memory.total --format=csv && ok "nvidia-smi" || bad "nvidia-smi"

echo; echo "================ SUMMARY ================"
printf '%s\n' "${RESULTS[@]}"
```

## APPENDIX B — `shot_plan.json` (schema + example)

Field meaning: `type` ∈ `3d | host | split_footage | photo_insert | hook`. Times in seconds on the final timeline. `camera.move` refers to Section 7 IDs. `lighting.preset` refers to Section 8 IDs. `overlays[].type` refers to Section 11 IDs. Colour codes: `green` (focus), `red` (threat/crowd), `neutral`.

```json
{
  "meta": {
    "title": "Example short",
    "style": "PoH",
    "fps": 30, "width": 1080, "height": 1920,
    "vo": "inputs/vo.wav", "music": "assets/music/bed_a.mp3",
    "avatar": "assets/brand/avatar.png", "channel": "OWNER CHANNEL"
  },
  "hook": {
    "t0": 0.0, "t1": 2.4,
    "top_shot": "S001", "host_clip": "inputs/host/hook.mp4",
    "title_bar": "Example Case Title", "emoji": "😱",
    "caption": "Example mein pehli line..."
  },
  "shots": [
    {
      "id": "S001", "type": "3d", "t0": 0.0, "t1": 4.1,
      "script_line": "Poore shehar ka mobile internet band karna pada",
      "scene": {"template": "T1_night_street", "variant": "city_lane", "fog": 0.02, "assets": ["glb/auto_blue.glb", "glb/tower_green.glb"]},
      "actors": [
        {"id": "hero", "family": "F1", "color": "green", "asset": "glb/mannequin_m_a.glb",
         "pos": [0, 0, 0], "rot_z_deg": 180, "anim": "idle_slump", "loop": true}
      ],
      "camera": {"move": "C1", "lens_mm": 35, "start": {"pos": [4, -6, 2.2], "look_at": "hero.chest"},
                 "push_pct_per_s": 2.5, "dof": {"focus": "hero.head", "fstop": 2.8}, "shake": 0.0},
      "lighting": {"preset": "L1", "overrides": {"key_power_w": 600}},
      "overlays": [
        {"type": "O1", "target": "hero.head", "t_in": 1.0, "t_out": 3.6},
        {"type": "O2", "text": "12 DECEMBER", "anchor": "above:auto_blue", "t_in": 0.4, "t_out": 2.6}
      ],
      "transition_in": {"type": "cut"}, "transition_out": {"type": "cut"},
      "sfx": [{"t": 1.0, "name": "pop_soft", "gain_db": -10}]
    },
    {
      "id": "S002", "type": "host", "t0": 4.1, "t1": 8.6,
      "clip": "inputs/host/a1.mp4", "clip_start": 12.3,
      "transition_in": {"type": "dip_black", "dur": 0.25},
      "transition_out": {"type": "dip_black", "dur": 0.25}
    }
  ],
  "captions": {"source": "whisperx", "style": "Cap", "y_frac": 0.733}
}
```

## APPENDIX C — Blender and Python snippets (UNTESTED against Blender here; compile-checked only)

Property names differ between Blender 4.2 and 4.4+. Every snippet uses `hasattr`/enum checks; Kimi must run the smoke tests and fix names for the installed version.

### C.1 `smoke_blender.py`
```python
# FILE: smoke_blender.py
# run: blender -b --python smoke_blender.py -- cycles
#      xvfb-run -a blender -b --python smoke_blender.py -- eevee
import bpy, sys, time

engine = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'cycles').lower()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=10)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.5))
bpy.ops.object.light_add(type='AREA', location=(2, -2, 4))
bpy.context.object.data.energy = 500
bpy.context.object.data.size = 3
bpy.ops.object.camera_add(location=(3, -3, 2.2), rotation=(1.1, 0, 0.78))
sc.camera = bpy.context.object
sc.render.resolution_x, sc.render.resolution_y = 540, 960

if engine == 'cycles':
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    found = None
    for dev_type in ('OPTIX', 'CUDA', 'HIP', 'METAL'):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == dev_type]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == dev_type)
                sc.cycles.device = 'GPU'
                found = (dev_type, [d.name for d in devs])
                break
        except Exception as e:
            print('backend failed', dev_type, e)
    print('GPU backend', found)
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
else:
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in ids else 'BLENDER_EEVEE'
    print('engine', sc.render.engine)

sc.render.filepath = f'/tmp/smoke_{engine}.png'
t = time.time()
bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS', round(time.time() - t, 2), 'file', sc.render.filepath)
```

### C.2 Render setup and look
```python
# FILE: kit_render.py
import bpy

def hex_to_linear(hex_color, alpha=1.0):
    h = hex_color.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), alpha)

def setup_render(scene, look='PoH', draft=False, w=1080, h=1920, fps=30):
    scene.render.resolution_x, scene.render.resolution_y = (540, 960) if draft else (w, h)
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = 'PNG'
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in ids else 'BLENDER_EEVEE'
    ev = scene.eevee
    for attr, val in (('taa_render_samples', 32 if draft else 96), ('use_raytracing', True),
                      ('use_shadows', True), ('use_volumetric_shadows', True)):
        if hasattr(ev, attr):
            setattr(ev, attr, val)
    # motion blur (location differs by version)
    for holder in (scene.render, ev):
        if hasattr(holder, 'use_motion_blur'):
            holder.use_motion_blur = True
    if hasattr(scene.render, 'motion_blur_shutter'):
        scene.render.motion_blur_shutter = 0.5
    vs = scene.view_settings
    vt_ids = [i.identifier for i in vs.bl_rna.properties['view_transform'].enum_items]
    if look == 'PoH':
        vs.view_transform = 'AgX' if 'AgX' in vt_ids else 'Filmic'
        for it in vs.bl_rna.properties['look'].enum_items:
            if 'Medium High Contrast' in it.identifier:
                vs.look = it.identifier
                break
        vs.exposure = 0.0
    else:  # NR: flat saturated colours
        vs.view_transform = 'Standard'
        vs.exposure = 0.2
```

### C.3 Camera moves (push-in, orbit, whip, handheld) and DoF
```python
# FILE: kit_camera.py
import bpy, math
from mathutils import Vector

def _key(obj, path, frame, index=-1):
    obj.keyframe_insert(data_path=path, frame=frame, index=index)

def make_camera(name='Cam', lens=35.0, fstop=2.8, focus_obj=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = 36.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = fstop
    if focus_obj is not None:
        cam_data.dof.focus_object = focus_obj
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam

def aim_at(cam, target_obj):
    c = cam.constraints.new('TRACK_TO')
    c.target = target_obj
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'

def push_in(cam, target_obj, f0, f1, pct_per_s, fps=30):
    """Apparent scale grows pct_per_s %/s (negative = pull back). Camera moves along its line to the target."""
    sec = (f1 - f0) / fps
    p0 = cam.location.copy()
    tgt = target_obj.matrix_world.translation.copy()
    scale = 1.0 / max(0.05, 1.0 + (pct_per_s / 100.0) * sec)
    p1 = tgt + (p0 - tgt) * scale
    cam.location = p0; _key(cam, 'location', f0)
    cam.location = p1; _key(cam, 'location', f1)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

def orbit(cam, pivot, f0, f1, deg, radius=None, height=None):
    """Orbit around an Empty 'pivot': parent camera to a pivot and rotate the pivot."""
    cam.parent = pivot
    pivot.rotation_euler[2] = 0.0; _key(pivot, 'rotation_euler', f0, 2)
    pivot.rotation_euler[2] = math.radians(deg); _key(pivot, 'rotation_euler', f1, 2)
    for fc in pivot.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'

def whip(cam, f0, f1, dx=6.0, roll_deg=12.0):
    """Very fast lateral move + roll over 3-8 frames. Needs motion blur on."""
    p0 = cam.location.copy()
    cam.location = p0; _key(cam, 'location', f0)
    cam.location = p0 + Vector((dx, 0, 0)); _key(cam, 'location', f1)
    cam.rotation_euler[1] = 0.0; _key(cam, 'rotation_euler', f0, 1)
    cam.rotation_euler[1] = math.radians(roll_deg); _key(cam, 'rotation_euler', f1, 1)

def handheld(cam, amp_deg=0.25, amp_pos=0.01, freq=2.5, seed=1):
    """Add noise modifiers to existing F-curves (keyframe the camera first)."""
    ad = cam.animation_data
    if not ad or not ad.action:
        cam.keyframe_insert('location', frame=1); cam.keyframe_insert('rotation_euler', frame=1)
    for fc in cam.animation_data.action.fcurves:
        m = fc.modifiers.new('NOISE')
        m.scale = 30.0 / freq
        m.strength = amp_pos if fc.data_path == 'location' else math.radians(amp_deg)
        m.phase = seed * 7.3 + fc.array_index
```

### C.4 Clay material, inverted-hull outline
```python
# FILE: kit_materials.py
import bpy
from kit_render import hex_to_linear   # same folder

def clay_material(name, hex_color, rough=0.6, sss=0.07):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = hex_to_linear(hex_color)
    bsdf.inputs['Roughness'].default_value = rough
    for k in ('Subsurface Weight', 'Subsurface'):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = sss
            break
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 300
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.02
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat

def add_outline(obj, thickness=0.006, color=(1, 1, 1, 1)):
    """Inverted-hull white outline (NR look). If the outline appears inside the mesh, flip the sign."""
    mat = bpy.data.materials.new('outline_' + obj.name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = color
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    if hasattr(mat, 'use_backface_culling'):
        mat.use_backface_culling = True
    obj.data.materials.append(mat)
    mod = obj.modifiers.new('Outline', 'SOLIDIFY')
    mod.thickness = -thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = len(obj.data.materials) - 1
    return mod
```

### C.5 Extruded map from Natural Earth (with white rim)
```python
# FILE: kit_maps.py
import numpy as np
import trimesh
from shapely.geometry import MultiPolygon

def geom_to_mesh(geom, height, simplify):
    geom = geom.simplify(simplify, preserve_topology=True)
    polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    parts = [trimesh.creation.extrude_polygon(p, height) for p in polys if p.area > 1e-6]
    return trimesh.util.concatenate(parts)

def build_map_meshes(gdf, name_col, names, crs='EPSG:7755', width_units=8.0,
                     height=0.18, rim=0.035, simplify=0.004):
    """Return {name: (land_mesh, rim_mesh)} in a shared, centred, scaled coordinate frame."""
    g = gdf[gdf[name_col].isin(names)].to_crs(crs)
    minx, miny, maxx, maxy = g.total_bounds
    s = width_units / (maxx - minx)
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    out = {}
    for _, row in g.iterrows():
        geom = row.geometry
        from shapely import affinity
        geom = affinity.translate(geom, -cx, -cy)
        geom = affinity.scale(geom, s, s, origin=(0, 0))
        land = geom_to_mesh(geom, height, simplify)
        base = geom_to_mesh(geom.buffer(rim), height * 0.5, simplify)   # white rim, sits lower
        out[row[name_col]] = (land, base)
    return out

def to_blender(tm, name):
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata(tm.vertices.tolist(), [], tm.faces.tolist())
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = False
    return ob

# usage (inside Blender with the venv site-packages on sys.path):
#   import geopandas as gpd
#   world = gpd.read_file('/workspace/assets/ne/ne_10m_admin_0_countries_ind.shp')
#   m = build_map_meshes(world, 'NAME', ['India', 'Bangladesh'])
#   land, rim = m['India']; ob = to_blender(land, 'India_land')   # orange #E8832A
#   rim_ob = to_blender(rim, 'India_rim')                         # white, z slightly below
```
*Using venv packages inside Blender:* add `sys.path.append('/workspace/venv/lib/python3.X/site-packages')` at the top of the script, or generate meshes outside Blender and import them as `.glb`/`.obj` (recommended; simpler).

### C.6 3D arrow and label
```python
# FILE: kit_fx.py
import bpy, bmesh, math
from kit_render import hex_to_linear

def make_arrow(name='Arrow', color='#FF1917', length=1.0, shaft_w=0.30, head_w=0.66, head_len=0.46,
               thick=0.14, outline=0.04):
    pts = [(0, -shaft_w / 2), (length - head_len, -shaft_w / 2), (length - head_len, -head_w / 2),
           (length, 0), (length - head_len, head_w / 2), (length - head_len, shaft_w / 2), (0, shaft_w / 2)]
    bm = bmesh.new()
    verts = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    face = bm.faces.new(verts)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    top = [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, thick), verts=top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bev = ob.modifiers.new('Bevel', 'BEVEL'); bev.width = thick * 0.35; bev.segments = 3
    mat = bpy.data.materials.new(name + '_mat'); mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hex_to_linear(color)
    b.inputs['Roughness'].default_value = 0.35
    for k in ('Emission Color', 'Emission'):
        if k in b.inputs:
            b.inputs[k].default_value = hex_to_linear(color)
            break
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 0.4
    ob.data.materials.append(mat)
    from kit_materials import add_outline
    add_outline(ob, thickness=outline, color=(1, 1, 1, 1))
    return ob

def pop_in(obj, f_in, f_out=None, overshoot=1.15, fps=30):
    """Scale 0 -> overshoot -> 1 in ~10 frames; optional shrink-out in 6 frames."""
    for f, s in ((f_in, 0.0), (f_in + 6, overshoot), (f_in + 10, 1.0)):
        obj.scale = (s, s, s); obj.keyframe_insert('scale', frame=f)
    if f_out:
        obj.scale = (1, 1, 1); obj.keyframe_insert('scale', frame=f_out)
        obj.scale = (0, 0, 0); obj.keyframe_insert('scale', frame=f_out + 6)

def bob(obj, amp=0.06, hz=1.2, fps=30, axis=2):
    fc = obj.driver_add('delta_location', axis)
    fc.driver.expression = f'{amp}*sin(frame/{fps}*{2 * math.pi * hz:.4f})'

def make_label(text, font_path, color='#E8281E', size=0.5, extrude=0.03, rim=0.025):
    """3D label with a white rim (a second, slightly expanded copy behind). Latin text only."""
    def _txt(name, offset, rgba, z):
        cu = bpy.data.curves.new(name, 'FONT')
        cu.body = text
        cu.font = bpy.data.fonts.load(font_path)
        cu.size = size
        cu.extrude = extrude
        cu.bevel_depth = 0.008
        cu.offset = offset
        cu.align_x = 'CENTER'
        ob = bpy.data.objects.new(name, cu)
        ob.location.z = z
        bpy.context.scene.collection.objects.link(ob)
        m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = rgba
        m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.4
        ob.data.materials.append(m)
        return ob
    front = _txt('lbl_front', 0.0, hex_to_linear(color), 0.0)
    back = _txt('lbl_rim', rim, (1, 1, 1, 1), -0.012)
    back.parent = front
    return front
```

### C.7 Per-shot renderer skeleton (contract for the kit)
```python
# FILE: render_shot.py
# blender -b --python render_shot.py -- plan.json S001 /out/dir --draft
import bpy, sys, json, os
sys.path.append(os.path.dirname(__file__))
args = sys.argv[sys.argv.index('--') + 1:]
plan_path, shot_id, outdir = args[:3]
draft = '--draft' in args
plan = json.load(open(plan_path))
shot = next(s for s in plan['shots'] if s['id'] == shot_id)
fps = plan['meta']['fps']

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
import kit_render
kit_render.setup_render(sc, look=plan['meta']['style'] if plan['meta']['style'] == 'NR' else 'PoH', draft=draft, fps=fps)

# Kimi implements these in /workspace/kit (each reads only the JSON fields documented in Appendix B)
# import kit.scenes as scenes; import kit.actors as actors; import kit.cams as cams; import kit.fx as fx
# scenes.build(shot['scene'], shot['lighting']); actors.place(shot['actors']); cams.apply(shot['camera'])
# fx.apply(shot.get('overlays', []), fps)

sc.frame_start = int(round(shot['t0'] * fps))
sc.frame_end = int(round(shot['t1'] * fps)) - 1
sc.render.filepath = os.path.join(outdir, shot_id, 'f_')
bpy.ops.render.render(animation=True)
```

## APPENDIX D — Captions (ASS) generator
```python
# FILE: make_captions.py
# usage: python make_captions.py words.json captions.ass [y_frac=0.733]
# words.json = [{"w":"Lekin","s":0.00,"e":0.30}, ...]  (seconds)
import json, sys

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},60,&H00FFFFFF,&H00FFFFFF,&H26000000,&H80000000,0,0,0,0,100,100,0,0,1,4,2,5,160,160,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ts(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def chunk(words, max_words=9, max_chars=56, pause=0.35):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = ' '.join(x['w'] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt['s'] - w['e']) if nxt else 9
        punct = w['w'].rstrip().endswith(('.', '?', '!', ',', '…'))
        if (len(cur) >= max_words or len(text) >= max_chars or gap >= pause
                or (punct and len(text) >= 14) or nxt is None):
            out.append(cur); cur = []
    return out

def two_lines(text, max_line=28):
    if len(text) <= max_line:
        return text
    mid = len(text) // 2
    left = text.rfind(' ', 0, mid + 1)
    right = text.find(' ', mid)
    cut = left if (left != -1 and (right == -1 or mid - left <= right - mid)) else right
    return text if cut == -1 else text[:cut] + r'\N' + text[cut + 1:]

def main():
    words = json.load(open(sys.argv[1]))
    y_frac = float(sys.argv[3]) if len(sys.argv) > 3 else 0.733
    font = sys.argv[4] if len(sys.argv) > 4 else 'Lexend SemiBold'
    y = int(round(1920 * y_frac))
    chunks = chunk(words)
    lines = [HEADER.format(font=font)]
    for i, c in enumerate(chunks):
        t0 = c[0]['s']
        t1 = c[-1]['e'] + 0.25
        if i + 1 < len(chunks):
            t1 = min(t1, chunks[i + 1][0]['s'] - 0.02)
        t1 = max(t1, t0 + 0.9)                      # minimum display time
        txt = two_lines(' '.join(x['w'] for x in c))
        lines.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{{\\pos(540,{y})}}{txt}\n")
    open(sys.argv[2], 'w', encoding='utf-8').write(''.join(lines))

if __name__ == '__main__':
    main()
```
Burn: `ffmpeg -i video_noaudio.mp4 -vf "ass=plan/captions.ass:fontsdir=/usr/local/share/fonts/gfonts" -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4`

## APPENDIX E — FFmpeg recipes (all tested syntax here with synthetic input)

**E.1 Hook split (top 3D, bottom host, white divider)**
```bash
ffmpeg -y -i top3d.mp4 -i host.mp4 -filter_complex "\
[0:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960[t];\
[1:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960[b];\
[t][b]vstack=inputs=2,drawbox=x=0:y=954:w=1080:h=12:color=white:t=fill[v]" \
-map "[v]" -an -c:v libx264 -crf 18 -pix_fmt yuv420p hook_base.mp4
# then overlay title bar PNG, emoji PNG and avatar PNG with:  overlay=(W-w)/2:(H*0.45-h/2)
```

**E.2 Host cutaway box with soft top/bottom fade (mask made once)**
```python
# FILE: make_mask.py
# writes mask.png (white centre, black fade at top/bottom 18%)
import numpy as np, cv2
h, w = 960, 1080
fade = int(h * 0.18)
col = np.ones(h, np.float32)
col[:fade] = np.linspace(0, 1, fade)
col[-fade:] = np.linspace(1, 0, fade)
cv2.imwrite('mask.png', (np.tile(col[:, None], (1, w)) * 255).astype(np.uint8))
```
```bash
ffmpeg -y -f lavfi -i color=c=black:s=1080x1920:r=30:d=5 -i host.mp4 -loop 1 -i mask.png -filter_complex "\
[1:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,format=yuva420p[h];\
[2:v]format=gray[m];[h][m]alphamerge[ha];\
[0:v][ha]overlay=0:(H-h)/2:shortest=1[v]" -map "[v]" -t 5 -c:v libx264 -crf 18 -pix_fmt yuv420p host_box.mp4
```

**E.3 Dip-to-black join of two clips**
```bash
ffmpeg -y -i a.mp4 -i b.mp4 -filter_complex "[0:v][1:v]xfade=transition=fadeblack:duration=0.3:offset=3.7,format=yuv420p[v]" -map "[v]" ab.mp4
```

**E.4 Look pass: highlight bloom + vignette + light grain (+ edge colour fringe for NR)**
```bash
ffmpeg -y -i in.mp4 -vf "split[a][b];\
[b]lutyuv=y='if(gt(val,190),val,0)':u=128:v=128,gblur=sigma=18[bl];\
[a][bl]blend=all_mode=screen:all_opacity=0.30,\
vignette=angle=PI/3.5,noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -crf 18 look.mp4
# NR extra (append before format): ,rgbashift=rh=-2:bh=2
```

**E.5 Audio mix and loudness master (VO + ducked music + SFX bus)**
```bash
ffmpeg -y -i vo.wav -i music.wav -i sfx.wav -filter_complex "\
[0:a]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,asplit[vo][sc];\
[1:a]volume=-20dB[m];[m][sc]sidechaincompress=threshold=0.04:ratio=8:attack=20:release=400[md];\
[2:a]volume=-10dB[fx];\
[vo][md][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=7[a]" \
-map "[a]" -ar 48000 master.wav
```
For exact loudness run `loudnorm` in two passes (measure, then apply `measured_*` values).

**E.6 Final encode**
```bash
ffmpeg -y -i video_final.mp4 -i master.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart final.mp4
```

**E.7 One-line contact sheet (1 frame/s, 10 columns)**
```bash
ffmpeg -y -i final.mp4 -vf "fps=1,scale=150:-1,tile=10x5" -frames:v 1 contact_sheet.jpg
```

## APPENDIX F — The data pack and the compare script

The zip `reference_data.zip` contains, per reference video: `frames.csv` (per-frame metrics, all 15,633 frames), `shots.json` (detected shots with camera stats and palettes), `audio.json`, `timeline_*.jpg` (1 frame/s contact sheets), and `tools/` (`analyze_video.py`, `sheets.py`, `compare_to_reference.py`).

Usage after every render:
```bash
python tools/analyze_video.py out/final.mp4 qa/final final
python tools/sheets.py out/final.mp4 qa/final final
python tools/compare_to_reference.py qa/final PoH out/final.mp4    # or NR; prints PASS/WARN per metric (video path adds the LUFS check)
```
Bands come from only 5 PoH and 2 NR videos; treat as guidance, widen when more references are analysed.

## APPENDIX G — Missing references and how to add them cheaply

4 of the 11 videos did not arrive (including both long ones). To add them: place them in `/workspace/refs/`, run `analyze_video.py` + `sheets.py` (for long videos set sampling to 1 frame / 3 s), look at the sheets, and append a beat sheet under Section 5 and a row in Section 6. Cost is mostly one image read per ~50 seconds of video.
