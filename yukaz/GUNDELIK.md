# Yük.az gündəlik realistik Reels: iş qaydası

28.12.2026-dan istifadəçinin seçdiyi üsul: **kodla çəkilmiş, amma real çəkiliş kimi görünən video** (Blender Cycles). Stok kadr və AI-generasiya video YOXDUR. Köhnə oyuncaq 3D üslubu (`sims/yukaz-*`, three.js) ehtiyat üsuldur (bax: 6).
Nümunə və keyfiyyət həddi: `yukaz/real/shots.py` ("Özünüz köçürsünüz?", qırılan vaza). Səviyyəsini saxla, kompozisiyasını və obyektini təkrarlama.

## 1. Mövzu: satış gətirməlidir
- Mücərrəd metafora yox: müştərinin real qorxusu və ya ehtiyacı. Quruluş: tanış problem (ilk 2 saniyə, hərəkət içində) → nəticəsi → Yük.az həlli → aydın çağırış.
- `yukaz/history.json`: ideya, başlıq, mahnı təkrar OLUNMUR; son 3 günün məkanı və əsas obyekti də.
- Videoda qiymət rəqəmi, bayram, siyasət, rəqib, başqa brend YOXDUR. Uydurma rəqəm, aksiya, rəy YOXDUR. Köçənləri lağa qoyma.
- Faktlar: 7/24; hər daşınma pulsuz sığortalıdır; təlimli yükdaşıyanlar; paketləmə, yükləmə, çatdırılma; qiymət təklifi pulsuzdur; 2020-dən; "Yükünüz bizə əmanət!"; 050 209 62 99.
- **Şəhər sadalama:** "Bakı, Sumqayıt, Gəncə" yazma, yalnız "Bütün Azərbaycan üzrə".
- Realistik insan qurmaq çətindir: hekayəni əşyalar, işıq və fizika danışsın (insansız səhnə ucuz insandan yaxşıdır).

### Mövzu bankı (işlənəni sil, 6-dan az qalanda yenilərini əlavə et)
1. **Divan qapıdan keçmir.** Divan dar qapıda ilişir, divarı cızır → sökülür, bükülür, yeni otaqda yığılır.
2. **Qutunun dibi açıldı.** Nazik qutunun dibi verir, boşqablar tökülür → ikiqat dib, lent, ayrı-ayrı bükülmüş boşqablar.
3. **Ofis bazar ertəsi açılmalıdır.** Sökülmüş kabel və masalar, saat → səhər hazır iş yerləri.
4. **Güzgü.** Kəmərsiz furqonda sürüşən güzgü → künclük, örtük, kəmər, divarda bütöv güzgü.
5. **Pianino.** Çarxı sınan pianino pilləkənin başında → yorğan, kəmər, rampa, otaqda ilk not.
6. **Gecə yarısı köç.** Pəncərədə gecə, küçədə fənər, telefon işığı → 7/24 gələn furqon, səhər yığılmış ev.
7. **Soyuducu.** Yatırdılıb daşınan soyuducu, qapısı açılır, içi dağılır → dik, kəmərli, bükülü daşınma, yeni mətbəxdə işıq yanır.
8. **Kitab rəfi.** Sökülmədən çəkilən rəf yırğalanıb dağılır → sökülür, vintlər etiketli torbada, yeni evdə düz yığılır.

## 2. Hazırlıq
- `bash yukaz/real/setup.sh` → iş qovluğu `/home/claude/real` (Blender `bpy` pip-dən, HDRI-lər, CC0 səslər). Sonra orada `python3 tex.py` və arxa planda `python3 bake.py` (parket teksturası, ~1 dəq).
- `lib.py`: materiallar (`m_kraft`, `m_floor`, `m_wood`, `m_porcelain`, `m_tape`, `m_simple`…), `carton` (açılan qapaqlı real qutu, çap), `tape_strip`, `room`, `window_wall`, `world` (HDRI), `sun`, `camera/aim/shake`, `dust`, `render_cfg`. `frac.py`: `fracture` (əyri çatlı qırılma), `Sim` (döşəməyə dəyən bərk cisimlər). `shots.py`: səhnələr (`s1`, `s2`…), `stack`, `books`, `rug_roll`, `plant`, `paper_nest`, `stem`. Yağış dəsti `yagis/wet.py`: yaş asfalt, gölməçə, yağış, sıçrayış, islanan karton, abajur, kitab; `yagis/rbd.py`: Bullet ilə yıxılma; `yagis/shots.py`: furqonun içi, gecə pəncərəsi. Pilləkən dəsti `pilleken/wash.py`: mozaika pillələr, lift qapısı, məhəccər, paltaryuyan (qapısı açılır), yorğan örtük, kəmər, üçtəkərli araba, kafel; `pilleken/shots.py`: `Dents` (əzilmə + boya qopması), `Chips` (pilləyə dəyib sıçrayan qırıntı); `pilleken/rbd.py`: Bullet, parametrlər mühit dəyişəni ilə (başlanğıcda obyekt pilləyə girməsin, yoxsa partlayıb uçur). Televizor dəsti `televizor/tv.py`: televizor (`off`/`br` sınıq/`ok` işləyən ekran, ayaqlar, arxa panel), pult, qapı, daş plitə, palıd/qoz, köpük künclük; `televizor/shots.py`: `Bits` (şüşə qırıntısı), `strip` (tədricən çəkilən kəmər). Şarj dəsti `sarj/kit.py`: telefon (ekran şəkli ilə), şarj cihazı + kabel, `sticker` (yapışdırılan etiket, `tex4.py` əlyazma), qazan, tava, qapaq, qaşıq, fincan, dəsmal (rulon/qatlı), rezin ördək, açar, əzilmiş kağız; `sarj/shots.py`: əl fənəri (`spot`), yastıq, yorğan. Yeni obyekti özün modellə, yaxşı alınanı lib-ə əlavə et (mövcud nəticəni dəyişmə).
- Hər gün `yukaz/real/<id>/` qovluğu: `shots.py`, `audio.py`, `comp.py`, `tex.py` dəyişiklikləri (skriptlər; şəkil, wav, mp4 yox).

## 3. Realizm üçün 12 üsul (hamısı olmalıdır)
Displacement · Blender modelləmə (real ölçülər, metrlə) · Instancing · Normal/bump · PBR · Kölgə · Ambient occlusion (path tracing) · HDRI · Atmosfer (dərinlik, toz zərrəsi) · Hissəciklər (qırıntı, toz, damcı) · Bloom · Color grading.
Əlavə: dayaz fokus, yüngül əl kamerası titrəməsi, hərəkət bulanıqlığı (motion blur), pəncərədən düşən günəş, kiçik qüsurlar (cızıq, qabarma, əyri qutu). Hər səhnədə real fizika: heç nə bir-birinin içindən keçmir.

## 4. Render, səs, montaj
- Sınaq: `python3 shots.py s1 0,30,54 360 10` → montaj edib bax, düzəlt, yenidən. Final: `run.sh` (648 px, 12 spp, ~27 s/kadr, 2 nüvə). **Ümumi 3D kadr ≤ 250** (~2 saat), 24 fps, video 14–17 s. Yağışlı/şəffaf səhnə 648 px, 9 spp-də ~42 s/kadr (30.12: 248 kadr ≈ 2 saat 40 dəq). Pilləkən səhnəsi 648 px, 8 spp ~40 s/kadr (31.12: 238 kadr ≈ 2 saat 30 dəq). Televizor səhnələri 648 px, 9 spp ~23 s/kadr (01.01: 248 kadr ≈ 1 saat 40 dəq). Qutu divarı/fənər/yataq otağı 648 px, 9 spp ~36 s/kadr (02.01: 250 kadr ≈ 2 saat 30 dəq). Geri sarma, donma, təkrar kadr pulsuzdur.
- Arxa planda işə sal (`setsid nohup`), hər 10 dəqiqədə log-a bax, arada cavabı bitirmə: cavab bitsə proses dayana bilər. Kəsilsə `run.sh`-i yenidən işə sal, hazır kadrları saxlayır.
- Səs (`audio.py`): real CC0 yazılar + fiziki foley; otaq səsi, zərbə, sürüşmə, karton, lent; sintetik "bip" yox. **Fon musiqisi həmişə var**: hər gün yeni trek (`pick.py` və ya `yukaz/tools/pick_music.py`), həll səhnəsində güclənir, zərbədə kəsilə bilər. `snd.sh` → −14…−15.5 LUFS, pik < −1; `out/wave.png`-ə bax.
- `comp.py all`: böyütmə, bloom, grading, yazılar, son kart. `comp.py cover`: cover.
- Yazı: Unbounded, ağ + narıncı nöqtə (#FF4C00), x 90–930, y 260–1480 (cover y 420–1500). Bir yazı itməmiş o birisi çıxmır; hər yazı ≥1 s oxunur; son kart ≥2.5 s.
- Yoxla: hər səhnənin kadr vərəqi, ən azı 3 tam ölçülü kadr, hər keçid, son mp4-ün kontakt vərəqi. "Real çəkiliş kimi görünür?" cavabı "yox"dursa, düzəlt.

## 5. Çatdırma
- `yukaz/tools/publish.sh <tarix> out/reel.mp4 out/cover.jpg out/caption.txt` (reels-drop; tam keyfiyyət arxivi).
- **Drive-a birbaşa** (Apps Script köçürməsi 10.11.2026-dan görünmür): Google Drive qoşması ilə "Yük.az Reels" qovluğunda (id `1jVR4tHwN7nnIL9p1Sz_ONORTh_h0QY1g`) `<tarix>` qovluğu yarat; `yukaz/tools/drive_mp4.sh out/reel.mp4 <iş qovluğu>/…` ilə <7 MB versiya; `yukaz_reel_<tarix>.mp4`, `yukaz_cover_<tarix>.jpg`, `yukaz_caption_<tarix>.txt` fayllarını `create_file` ilə yüklə (`base64Content: sha256:<hash>:<mütləq yol>`, `disableConversionToGoogleType: true`; fayl sessiyanın iş qovluğunda, /home/claude/motion-design altında olmalıdır). Qovluq və ya fayl artıq varsa təkrar yaratma. Sonda qovluğu axtarıb 3 faylı gör.
- history.json (date, id, style, idea, title, set, music, genre, caption_first_line), mövzu bankı, `yukaz/real/<id>/`: commit + push `yukaz-motion`.

## 6. Ehtiyat üsul
Blender qurulmursa və ya render vaxtında bitmirsə: kadr sayını azalt (≤150) və ya 540 px götür. Heç cür alınmırsa köhnə üsul: `yukaz/GUNDELIK-3D.md`. Hansı üsulla hazırlandığını hesabatda yaz.
