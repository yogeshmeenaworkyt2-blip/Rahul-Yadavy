# Assets library (Section 6)

```
assets/
  characters/   vehicles/   buildings/   props/
  textures/     hdri/       fonts/       animation/
```

## License-safe sources (pehle se download karke yahan rakho)
- **Poly Haven** (CC0): HDRI, textures, models — polyhaven.com
- **Kenney.nl / Quaternius** (CC0): low-poly props, vehicles, buildings
- **Mixamo** (free, account): walk/run/sit/point FBX — Rigify rig par retarget
- **Sketchfab Downloadable**: sirf "Downloadable + CC" filter, license is file me note karo

## Har GLB/FBX ke liye pehle ye karo (warna video ganda hoga)
1. Ek baar import karo, **scale 1 unit = 1 meter** me normalize karo
   (`assets_build.normalize_imported()` dekho)
2. Origin ground (z=0) par rakho
3. Naam English me: `car_sedan_red.glb`, `char_base_01.blend` type
4. License note is table me:

| File | Source | License | Date |
|---|---|---|---|
| _(abhi koi bahar ka asset nahi — smoke test sirf built-in geometry)_ | | | |

## Fonts (`fonts/`)
- `NotoSansDevanagari-*.ttf` — Hindi text cards ke liye (PIL se PNG, Section 3)
- `Baloo2.ttf`, `Hind-*.ttf`, `Poppins-*.ttf` — display/captions
- Rule: **Hindi kabhi Blender Text Object me nahi** — PIL image -> plane
  (`video_template/text_cards.py`)
