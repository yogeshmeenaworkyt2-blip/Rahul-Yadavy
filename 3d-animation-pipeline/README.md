# 3D Animation Pipeline (Code-based, Blender)

Professor-style explainer video jaisi **script-driven 3D animation** banane ka reusable setup.
AI video-generator / paid API **nahi** use hoti — sab local render hota hai: Blender (3D scene + render) → PNG frames → ffmpeg (H.264 MP4 + tumhara voice-over).

## ⚠️ Sachai pehle (hardware limitation)

| | Is cloud sandbox me (jahan ye setup bana) | Tumhari apni PC par (final video ke liye) |
|---|---|---|
| CPU / RAM | 2 core, 8 GB | Jo bhi hai |
| GPU | **Nahi hai** | Hai to Cycles-GPU / Eevee fast + better |
| Consequence | Sirf smoke test possible. 1080×1920 photoreal Cycles yahan **ghanton** lega — jhootha vaada nahi karenge | Wahan full render realistic hai |

Is sandbox ke installs session ke saath ephemeral hain. Isi liye ye poora folder (scripts + instructions) tumhe de diya hai taaki **apni PC par ek command me wahi setup** chal jaye. Yahan sirf pipeline verify ki gayi hai.

## Tools jo setup hue

- **Blender 4.3.2** (Debian stable apt) — 3D scene, camera, lighting, render
- **ffmpeg 7.1.6** — frames → H.264 MP4, voice-over mux, ffprobe QA
- **Python 3.13** — scripts chalane ke liye
- Koi paid service, koi external API, koi model download **nahi** (smoke test me sirf Blender primitives, license-free)

## Folder structure

```
3d-animation-pipeline/
├── README.md                  <- tum ye padh rahe ho
├── install_linux.sh           <- Linux: apt se Blender+ffmpeg+Python
├── install_windows.ps1        <- Windows: winget se teeno install
├── scripts/
│   ├── render_template.py     <- Blender scene builder + renderer (resumable)
│   ├── run_smoke.sh           <- 1-sec technical smoke test
│   ├── render_full.sh         <- Full video render + voice-over mux
│   └── qa_check.sh            <- ffprobe + start/mid/end thumbnails + black-frame check
├── input/
│   ├── script.example.txt     <- script ka format (example)
│   └── shots.example.json     <- shot-plan ka format (example)
└── output/                    <- renders yahan bante hain (smoke/ preview/ final/ qa/)
```

## Kaise chalao (apni PC par)

### 1. Install
- **Windows:** PowerShell me `.\install_windows.ps1`
- **Linux:** `bash install_linux.sh`

### 2. Smoke test (setup sahi hai ya nahi)
```bash
bash scripts/run_smoke.sh
# -> output/smoke/smoke_test.mp4  (24 frames, 360x640 — ye preview nahi, sirf check hai)
```

### 3. Apni video ke liye
1. `input/` me apni **script (.txt)** aur **complete voice-over (.wav/.mp3)** rakho.
2. Main script ko sentence/shot plan me todunga — har shot ka visual us narration se match hoga, doubtful claims pehle alag note honge.
3. Pehle **5–15 sec ka silent preview** banega (final style/lighting/camera). Tum approve karoge tabhi full render chalega.
4. Full render (resumable — beech me band ho to wahi command dobara, frames reuse):
```bash
bash scripts/render_full.sh input/voiceover.wav 1080 1920 30 CYCLES 64
# Slow/low machine ho to: 720 1280 24 CYCLES 32  (pehle bata kar switch hoga)
```
5. QA: `bash scripts/qa_check.sh output/final/video.mp4`

## Quality settings (camera/machine ke hisaab se)

| Use | Resolution | FPS | Engine | Samples |
|---|---|---|---|---|
| Smoke test | 360×640 | 24 | Cycles (CPU) | 16 |
| Preview (5–15s) | 540×960 | 24 | Eevee (GPU) / Cycles | 32 |
| Final — GPU PC | 1080×1920 | 30 | Cycles-GPU | 64–128 (+ denoiser) |
| Final — no GPU | 720×1280 | 24 | Cycles CPU | 32 (time zyada lagega) |

- Default format **9:16 vertical** hai (Shorts/Reels). Landscape chahiye to 1920×1080 use karna.
- On-screen text kam rakhenge; Hindi text ke liye Devanagari font (Noto Sans Devanagari) `assets/fonts/` me dalna hoga — render se pehle check hoga.
- "Real jaisa" photoreal look tabhi ayega jab scene-specific modeled assets + achi lighting/materials hon; sirf primitives se photorealism ka daava nahi hoga. Asli video me script ke hisaab se scene modeling hogi.

## Future videos ke liye

Nayi video = nayi `script.txt` + naya `voiceover.wav` do, baaki pipeline wahi rahegi (shot plan → preview → approval → render → QA).

## Asset licensing
Smoke test ke assets Blender ke built-in primitives hain (koi license issue nahi). Bahar se models laane se pehle unka license check karke `assets/README` me note karenge.
