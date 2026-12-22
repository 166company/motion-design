# Yük.az gündəlik 3D Reels: iş qaydası

Hər gün bir yeni, zəkalı vizual metafora: köçü başqa, hamıya tanış bir şeyə bənzədirik. İzləyici 2 saniyəyə "aha" deməlidir.
Nümunə və keyfiyyət həddi: `sims/yukaz-ctrlxv` (Kəs. Daşı. Yapışdır.). Kompozisiyasını təkrarlama, səviyyəsini saxla.

## 1. İdeya
- `yukaz/history.json`: işlənmiş ideya, başlıq və mahnı təkrar OLUNMUR. Son 3 gündəki `set` (fon rəngi, məkan, əsas obyekt) də təkrarlanmır.
- Aşağıdakı bankdan seç və ya daha yaxşısını özün tap. Bank azalanda (10-dan az) yeni ideyalar əlavə et.
- Bir cümləlik sınaq: "Köç = ___, çünki ___". Cümlə alınmırsa, ideya zəifdir.
- 3 addımlı hekayə + bir əsas an (hero). Qısa əmr felləri və ya tanış ifadə işləyir. Mətn düzgün, təbii Azərbaycan dilində.
- Videoda qiymət mövzusu YOXDUR. Bayram, siyasət, rəqib, başqa brendin adı/loqosu/personajı/oyun dizaynı YOXDUR.
- Uydurma rəqəm, aksiya, rəy yoxdur. Faktlar: 7/24; pulsuz sığorta; təlimli yükdaşıyanlar; paketləmə, yükləmə, çatdırılma; Bakı, Sumqayıt, Gəncə, bütün Azərbaycan; 2020-dən; "Yükünüz bizə əmanət!".

### İdeya bankı (işlənəni sil)
1. **Boşluqsuz.** Qutu və mebel yuxarıdan düşüb furqonun içində blok-pazl kimi tam yerləşir (furqonun yanı şəffaf). Yanlış parça fırlanıb oturur.
2. **Sürüşdür və burax.** Nəhəng kursor bütöv evi 3D xəritədə Bakıdan Gəncəyə sürükləyir, ev yerinə "çıqq" oturur.
3. **Yüklənir… 100%.** Furqonun yanı yükləmə zolağıdır: əşya mindikcə dolur.
4. **Geri al yoxdur, ehtiyac da.** Vaza düşür, zaman geri qayıdır, köpük və qutu onu tutur (sığorta/qayğı).
5. **Kitab kimi açılan ev.** Qutunun qapağı açılır, içindən katlanan kağız ev qalxır.
6. **Şüşə kürə.** Otaq şüşə qübbənin içində, furqonda bir tük belə tərpənmir (ehtiyatlı daşıma).
7. **Lift düyməsi.** Panelə basılır, bütöv otaq mərtəbələr arasında lift kimi qalxır.
8. **Gecə/gündüz açarı.** Divar açarı basılır, səma dəyişir, furqon hər iki halda işləyir (7/24).
9. **Domino.** Bir qutu itələnir, zəncir yeni evin qapısını açır və işığı yandırır.
10. **Konveyer.** Mebel lentlə gedir, hər stansiyada bükülür, lentlənir, möhürlənir.
11. **Stolüstü oyun.** Furqon xanalarla Bakı → Sumqayıt → Gəncə gedir, zər həmişə "yeni ev" düşür.
12. **Pazl.** Yeni otağın çatışmayan parçaları furqondan çıxıb yerinə oturur.
13. **Pianino.** Dillərə basıldıqca pilləkən yaranır, pianino öz pillələri ilə düşür (ağır yük).
14. **Ofis: Söndür / Yandır.** Güc düyməsi: köhnə ofis sönür, furqon keçir, yeni ofis stolbastol yanır.
15. **Matryoşka.** Böyük qutudan kiçik, ondan daha kiçik çıxır, sonuncuda evin açarı.
16. **Tutucu kran.** Oyun avtomatının pəncəsi divanı götürür və bu dəfə salmır.
17. **Yapışqan kağızlar.** To-do siyahısının vərəqləri bir-bir qopub qutuya çevrilir, siyahı boşalır.
18. **Küləkli çətir.** Yağış yağır, furqonun üstündə nəhəng çətir açılır, qutular quru qalır.
19. **Saat mexanizmi.** Komanda və qutular dişli çarxlar kimi fırlanır, hər şey vaxtında yerinə düşür.
20. **Ağırlıq lələk kimi.** Tərəzidə şkaf ilə lələk bərabər dayanır (ağır mebel bizim üçün yüngüldür).

## 2. Səhnə
- `sims/yukaz-<id>/`: `main.js`, `timeline.json`, `cover.json` ({"cover": true}), `fonts.json` (`sims/yukaz-kit/fonts.json`-dan kopya).
- `sims/yukaz-kit/kit.js`: `createStudio` (işıq, kölgə, fon rəngi, `look`), `createText` (başlıqlar, sayğac, narıncı final, cover yazısı), `makeVan/Room/Sofa/Lamp/Plant/Boxes/Frame/Rug/Key`, `mat/rbox/cyl/canvasTex`, `prog`, `spring`. Yeni obyektləri özün qur; yaxşı alınanı kit-ə əlavə et (mövcud funksiyaların nəticəsini dəyişmə).
- İllüstrasiya HƏR DƏFƏ fərqli olmalıdır: yeni əsas obyekt, yeni kamera bucağı/hərəkəti, yeni fon (ağ, krem, açıq şaftalı, açıq mavi, yaşılımtıl, tünd…). Brend narıncısı #FF4C00 vurğu kimi qalır (3D-də `COL.orange3d`). Otaq+furqonu eyni düzümdə qoyma.
- `render(t)` saf funksiyadır: Math.random, Date, yaddaş yoxdur. 13–17 saniyə, 60 fps.
- Neutral tone mapping saxlanır. Narıncı ağarırsa işığı azalt.
- **Safe zone:** yazı x 90–930, y 260–1480. Cover yazısı y 420–1500. Yazının arxasından obyekt keçmir. İlk kadr boş deyil.
- Başlıqlar arasında ≥0.35 s; hər mətn oturandan sonra ≥1 s oxunur; nömrəli final ≥2.5 s qalır.

## 3. Səs
- `sfx/cues/yukaz_<id>.py`: `sfx/foley.py` səsləri (klaviatura, siçan, karton, taxta, hava, mühərrik, təkər, əyləc, parça). Yeni obyektə uyğun yeni foley yaz: fiziki, səs-küy əsaslı. Sintetik "bip/chime" İŞLƏTMƏ. Bütün vaxtlar timeline.json-dan.
- Mahnı hər gün fərqlidir: `python3 yukaz/tools/pick_music.py --hit <əsas anın saniyəsi> --len <uzunluq> --seed <tarix> [--genre ...]`. Janr ideyaya uyğun olsun.
- `python3 -m sfx sfx/cues/yukaz_<id>.py`, sonra `node scripts/wave.mjs public/<foley>.wav --timeline sims/yukaz-<id>/timeline.json` və out/wave.png-ə bax: zərbələr anlara düşməli, mühərrik onları basmamalıdır.

## 4. Yoxlama (məcburi)
1. `node sims/build.mjs yukaz-<id>`
2. `node sims/capture.mjs yukaz-<id> --size 1080x1920 --dpr 1 --stills 0,1,2,… --cols 6 --out out/sims/review.png`: hər anın və hər KEÇİDİN kadrı. Şəklə bax.
3. Ən azı 3 kadra tam ölçüdə bax. Suallar: ideya səssiz anlaşılır? rənglər dolğun, narıncı brend rəngidir? obyekt bir-birinin içindən keçmir? yazı kəsilmir, üstünə heç nə düşmür? premium görünür, yoxsa boş/ucuz? Zəifdirsə düzəlt, "olar" demə.
4. Cover: `--config sims/yukaz-<id>/cover.json --still <t> --out out/cover.png`, tam ölçüdə bax, sonra `ffmpeg -i out/cover.png -q:v 2 out/cover.jpg`.

## 5. Final
- Capture 15–25 dəqiqə çəkir: arxa planda işə sal, log-u gözlə (`--fps 60 --crf 16 --out out/sims/silent.mp4`).
- `yukaz/tools/mux.sh out/sims/silent.mp4 public/<foley>.wav out/reel.mp4` → −14…−15.5 LUFS, pik < −1.
- Final mp4-dən kontakt vərəqi çıxar və bax.
- `yukaz/tools/publish.sh <tarix> out/reel.mp4 out/cover.jpg out/caption.txt`
- history.json-a yaz (date, id, idea, title, set, music, genre, caption_first_line), işlənən ideyanı bankdan sil, commit + push `yukaz-motion`. wav/mp3/mp4 commit etmə.
