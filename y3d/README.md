# Y3D Animation Setup

Cloud/local Blender pipeline — setup file `5a01d75e...md` (Y3D ANIMATION) ke hisaab se.

## Is repo me kya hai
```
y3d/
  install_y3d.sh        <- apni Ubuntu PC par ek command me poora setup (Section 1-11)
  requirements.txt      <- venv packages: pillow numpy requests faster-whisper
  assets/               <- {characters,vehicles,buildings,props,textures,hdri,fonts,animation}
  video_template/       <- har video ke liye copy karo (Section 7)
    config.py           <- saari settings yahi (Rule 8)
    scene.py            <- main entry, sirf order
    assets_build.py     <- materials/props (data API only)
    camera_shots.py     <- camera keyframes BEZIER auto-clamped
    animation.py        <- object animation (start/end keyframes)
    text_cards.py       <- PIL Hindi PNG -> plane (Blender text object kabhi nahi)
    render.py           <- EEVEE/Cycles + ffmpeg encode + loudnorm helper
    audio/ frames/ output/logs/
```

## Chalane ka tareeka (Rule 9 — preview pehle!)
```bash
blender -b video_template/scene.py -- --preview   # har shot ka 1 frame (5 frames)
# preview frames dekho -> output/preview/
blender -b video_template/scene.py -- --render    # full render + ffmpeg mp4 (crf 17)
```

## Headless render (Section 9)
```bash
blender -b scene.blend -o /workspace/video_name/frames/frame_ -a
ffmpeg -framerate 30 -i frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 17 output.mp4
ffmpeg -i output.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy final.mp4
```

## Sachai is machine ke baare me (setup report `SETUP_REPORT.md` dekho)
Ye sandbox Ubuntu+GPU nahi hai: Debian 13, 2 CPU, 8 GB RAM, **GPU nahi**.
Yahan EEVEE/Cycles **CPU fallback** par preview/screen test hota hai.
GPU wali apni PC par `bash install_y3d.sh` chalao — wahan OptiX GPU
auto milega (`render.py` me try + fallback dono code me hain).
