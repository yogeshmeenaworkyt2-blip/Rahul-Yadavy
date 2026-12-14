# Y3D Setup Report — kya laga, kya alternative, kya baaki

Setup file: `5a01d75e-621f-4924-9f1a-fe64f17bb4b8.md` (Y3D ANIMATION)
Date: 14 Dec 2026 · Installer script (apni PC ke liye): `install_y3d.sh`

## ⚠️ Pehle sachai — machine file se alag hai

| | File assume karti hai | Ye sandbox asal me hai |
|---|---|---|
| OS | Ubuntu 22.04/24.04 | **Debian 13 (trixie)** |
| GPU | NVIDIA 52GB | **GPU hai hi nahi** (`nvidia-smi`/`nvcc` nahi, `/dev/nvidia*` nahi) |
| CPU/RAM | 16 core | **2 core, 8 GB RAM, 15 GB disk** |
| sudo | sudo | sudo hai hi nahi — main **root** hoon, seedha `apt` chalaya |
| Pehle se tools | — | python3/ffmpeg/blender kuch nahi tha |

Isliye GPU wala render yahan **test nahi ho sakta**. Uski jagah CPU fallback
(EEVEE-llvmpipe / Cycles-CPU) par preview chalaya gaya. Asli GPU wali PC par
OptiX auto milega — `render.py` me try+fallback dono code me hain.

## Section-wise status

| Section | Status | Detail |
|---|---|---|
| 0 Verify | ✅ (GPU ❌ hardware) | `Blender 4.2.3 LTS`, `GPU devices: []`, ffmpeg 7.1.6, Devanagari fonts mile |
| 1 System packages | ✅ alternative naam | `apt update` + build-essential, git-lfs, ffmpeg, imagemagick, saari X11/GL libs, python3-pip/venv. `apt upgrade -y` **nahi** chalaya (time/disk, zaroori nahi tha). `fonts-noto-devanagari` Debian me hai hi nahi → **`fonts-deva` + `fonts-lohit-deva` + `fonts-samyak-deva`** lagaya (Noto Sans Devanagari isi se aaya) |
| 2 Blender 4.2 LTS | ✅ bilkul file jaisa | `blender-4.2.3-linux-x64.tar.xz` (336 MB, sha256 `3a64efd1...`) → `/opt/blender-4.2.3-linux-x64/`, symlink `/usr/local/bin/blender`, headless `bpy.app.version_string = 4.2.3 LTS` verify |
| 3 Hindi fonts | ✅ | Noto Sans/Serif Devanagari, Lohit, Samyak (system) + **Baloo 2, Hind, Poppins** Google Fonts se `assets/fonts/` me. PIL raqm shaping = **True** (dono Python me) |
| 4 Python packages | ✅ | System venv: pillow 13.0.0, numpy 2.5.5, requests 2.34.2, **faster-whisper 1.2.1** bhi. Blender ke andar (py3.11): pillow+requests lagaye, numpy bundled 1.24.3. File wala `pip3 install --user` Debian externally-managed hai → venv + `--break-system-packages` fallback use hua |
| 5 Addons | ✅ zyada tar (alag tareeke se) | 4.2.3 tarball me LoopTools/BoolTool/F2/Extra Objects **shipped hi nahi** — extension repo sync karke lagaye: `looptools`, `bool_tool`, `f2`, `extra_mesh_objects` + **Rigify** (ops se enable). Sab userpref me saved. Import-Images-as-Planes extension me mili hi nahi → uska kaam `text_cards.py` data-API plane se hota hai (Rule 1 ke hisaab se wahi sahi hai). **MB-Lab/MPFB try kiya**: latest release v2.0.18 me koi installable asset zip nahi mili → skip, alternative **Rigify base rig**. BlenderKit: account/GUI chahiye, file khud kehti hai headless API slow → nahi lagaya, assets pehle download karne wala rasta hi sahi hai. HardOps paid — file ke hisaab se skip |
| 6 Asset sources | ⏳ folder taiyaar, download baaki | `assets/{characters,vehicles,buildings,props,textures,hdri,fonts,animation}` banaya, `README_ASSETS.md` me license-table rakhi. Poly Haven/Kenney/Mixamo se **koi asset download nahi kiya** (kaunsi video, kaunsa asset — ye tumhe chunna hai; galat/bina-license asset daalna sahi nahi hota). Normalize helper `assets_build.normalize_imported()` ready hai |
| 7 Project structure | ✅ | `video_template/` me saare 7 files + `audio/ frames/ output/logs/`. Har video ke liye poora folder copy karo |
| 8 Render settings | ✅ code me | Route A EEVEE default (AgX, TAA 128 full / 16 preview, motion blur shutter 0.5, raytracing try), Route B Cycles (64 samples, denoise, bounces 8/4/4/12, OPTIX try). Ek video me mix nahi — `config.py` ka ek `engine` switch |
| 9 Headless commands | ✅ verify | Preview + ffmpeg encode (h264 360×640 test mp4) + loudnorm (-14 LUFS, sine test par OK) chal ke dekhe |
| 10 Sakht rules | ✅ template me lagaye | Data-API only, `S03_...` naam, per-shot Collection, BEZIER AUTO_CLAMPED keyframes (start/end hi), ek hi car rig parent-pattern, sirf Principled, seed 42 top par, CONFIG dict, 5-frame preview pehle, `output/logs/` me har run ka log |
| 11 Verify checklist | ✅ 4/5 (GPU hardware ❌) | blender ✅ · Cycles devices list ✅ (khaali = GPU nahi) · ffmpeg ✅ · `nvidia-smi` ❌ (driver nahi, hardware hi nahi) · Devanagari fc-list ✅ |

## Chal ke verify hua (jhooth nahi, numbers ke saath)

- **5-frame preview** (Rule 9): EEVEE Next, 360×640, 16 samples, CPU-llvmpipe par
  **36 sec total** (pehli baar 64 samples par 225 sec tha — is 2-core CPU par
  full 720×1280@128 samples ghanton lega; GPU PC par file ka 20–45 min estimate
  wahi lagu hoga, yahan nahi).
- Preview frames dekh ke 3 bugs pakde aur fix kiye: English card tofu-font,
  camera end-keyframe drift, text-plane ground shadow. Final frames:
  car assembled chalti hui, Hindi `क्षेत्र ज्ञान` conjunct sahi, English card sahi.
- **ffmpeg**: preview frames → h264 MP4 (crf 17 setting code me), loudnorm filter OK.
- `output/template_demo.blend` (1.1 MB) save kiya — scene.py se bani hui.

## Apni GPU PC par (final video ke liye)

```bash
cd y3d && bash install_y3d.sh        # poora setup ek command me (Section 1-11)
nvidia-smi                            # pehle ye, driver = sabse pehle
blender -b video_template/scene.py -- --preview   # 5 frames dekho/aapprove karo
blender -b video_template/scene.py -- --render    # tabhi full render
```

Bhaari asset (Poly Haven HDRI, Mixamo FBX) apni pasand se download karke
`assets/` me rakho, license table bharo, `normalize_imported()` se 1 unit = 1 m karo.

> Note: is sandbox ke installs (Blender, packages) session ke saath khatam ho
> jayenge — isliye saara setup **is repo me** (scripts + template + ye report)
> rakha hai taaki tumhari PC par ek command me wahi ban jaye.
