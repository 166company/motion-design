# Yük.az motion — Instagram Reels (1080×1920)

claude-motion toolkit-i (MIT, whaleyxbt) üzərində Yük.az üçün öz motion dizaynlarımız. Stok kadr yoxdur: hər kadr koddan, səs `sfx` mühərrikindən çıxır.

| Kompozisiya | Nədir | Timeline | Səs |
|---|---|---|---|
| `YukazTecili` | Təcili köç · 7/24 (24 saatlıq halqa → qutu özü yığılır → loqo) | `yukaz/timeline-tecili.json` | `sfx/cues/yukaz_tecili.py` |
| `YukazQiymet` | Sürpriz ödəniş? · qiymət kartı + "Əlavə ödəniş yoxdur" möhürü | `yukaz/timeline-qiymet.json` | `sfx/cues/yukaz_qiymet.py` |
| `YukazCoverTecili`, `YukazCoverQiymet` | Cover (1080×1920) | — | — |

## Instagram safe zone (`src/yukaz/brand.ts` → `SAFE`)
- Yuxarı 0–260 px: profil / "Reels" başlığı — mətn yoxdur.
- Aşağı 1480–1920 px: caption, istifadəçi adı, audio — mətn yoxdur.
- Sağ 930–1080 px: like / şərh / paylaş sütunu — mətn yoxdur. Sol kənar 90 px.
- Cover: profil şəbəkəsi mərkəzi 3:4-ü (y 240–1680), bəzi yerlər 1:1-i (y 420–1500) göstərir; cover-də vacib hər şey 1:1 daxilindədir.
- Yoxlama: `--props='{"guides":true}'` ilə render — qırmızı zonalar və kəsik xətlər çəkilir (final renderdə heç vaxt).

## Əmrlər
```bash
npm install
python3 -m sfx sfx/cues/yukaz_tecili.py                       # səs → public/yukaz-tecili.wav (−14 LUFS)
npx remotion render YukazTecili out/t.mp4 --scale=0.5 --props='{"guides":true}'   # qaralama + safe zone
node scripts/sheet.mjs --video out/t.mp4 --timeline yukaz/timeline-tecili.json      # kontakt vərəqi
npx remotion render YukazTecili out/yukaz-tecili-silent.mp4
ffmpeg -y -i out/yukaz-tecili-silent.mp4 -i public/yukaz-tecili.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest out/yukaz-tecili.mp4
npx remotion still YukazCoverTecili out/yukaz-cover-tecili.png
```
Brauzer yoxdursa: `REMOTION_BROWSER=/path/to/chrome`.

## Brend
Narıncı `#FF4C00`, boz `#4A4A4A`, tünd fon. Başlıq: Unbounded (bütün Azərbaycan hərfləri, Ə daxil), mətn: Inter, rəqəmlər: JetBrains Mono. Ekranda yalnız icazəli faktlar: 050 209 62 99, 7/24, pulsuz sığorta, qiymət əvvəlcədən, Bakı daxili 20 AZN-dən, Bakı · Sumqayıt · Gəncə, "Yükünüz bizə əmanət!".

## 3D: "Kəs. Daşı. Yapışdır." (`sims/yukaz-ctrlxv`)
three.js səhnəsi, `sims/` pipeline-ı ilə kadr-kadr çəkilir.
```bash
node sims/build.mjs yukaz-ctrlxv
node sims/capture.mjs yukaz-ctrlxv --size 1080x1920 --dpr 1 --out out/sims/silent.mp4
node sims/capture.mjs yukaz-ctrlxv --size 1080x1920 --dpr 1 --config sims/yukaz-ctrlxv/cover.json --still 8.2 --out out/cover.png
python3 -m sfx sfx/cues/yukaz_ctrlxv3d.py   # klaviatura, mühərrik, karton (foley)
```
Musiqi: Mixkit 860 (`reels-library` branch-i), 28.39-cu saniyədən, foley altında −9 dB.
İşıq: Neutral tone mapping saxlanmalıdır, ACES brend narıncısını ağardır.
