# Realistik Reels (Blender Cycles, kodla)
Test: 28.12.2026 "Qırılan vaza". 28.12.2026-dan gündəlik üsuldur, qayda: yukaz/GUNDELIK.md.
Quraşdırma: `setup.sh` (daxilində: `pip install bpy==5.3.1 scipy pillow --break-system-packages`); HDRI: npm `@pmndrs/assets` (hdri/*.exr.js → hdri/*.exr); səslər: npm `game-sound-effects`, `sfx-brain-kit`, `@fastmotion/sfx`, `media-cut-workbench-sounds-sfx` (CC0) → sfx/p/; musiqi: reels-library (pick.py).
Sıra: tex.py → bake.py → shots.py <s1|s2|s4|s5> <kadrlar|all> <en> <spp> (sınaq: 360 10; final: 648 12, ~27 s/kadr, 2 nüvədə ~2 saat) → snd.sh → comp.py all | cover.
12 üsul: displacement, Blender modelləmə, instancing, normal/bump, PBR, kölgə, AO (path tracing), HDRI, atmosfer tozu, hissəciklər (qırıntılar), bloom, color grading.
