# @xu11as — avtomatik kontent qoidalari

Instagram: **@xu11as** (Windsor.ai, connector `instagram`, account id `17841473637311085`).
**HECH QACHON @robotjon_chat (17841428736563567) ga joylanmaydi.**
Muallif (Khafizullo) bilan kelishilgan (18-dek 2026): namuna tasdiqlangach, jadval bo'yicha **so'ramasdan joylanadi**.
Javob va hisobotlar o'zbekcha, qisqa.

## Kunlik jadval (Asia/Tashkent)
| Vaqt | Nima |
|---|---|
| 08:00–10:00 | 1 ta Trial Reel + 1 ta "kun fakti" storisi |
| 19:00–20:00 | 1 ta Trial Reel + 1 ta "kun fakti" storisi |
**Mavzular ARALASH** (muallif, 18-dek): ertalab/kechqurun qat'iy bo'linmaydi; ketma-ket ikki post bir xil mavzu turida bo'lmasin.
Har run Windsor statistikasidan profilda **eng ko'p uchgan** (ko'rish + ulashish/ko'rish %) videolarni topadi va keyingi videoni
o'shalarning mavzu turi, formati va dizayniga asoslab qiladi (hozir: kuyov/kelin yoshi, ko'chish, uy narxi, oylik, ajrim, Qo'shtepa).
Geopolitika haftasiga 1–2 marta.

## Versiyalar (mavzu turi → uslub, oldindan kelishilgan)
| Mavzu turi | Uslub | Shablon |
|---|---|---|
| Viloyat va hayot (statistika) | **Hidden Origins = "KUYOVLAR" (Kuyov yoshi, 198k) FORMATI VA DIZAYNI — O'ZGARTIRILMAYDI** (muallif, 19-dek). Qorong'i relyefli sun'iy yo'ldosh; viloyatlar ISSIQ palitra: past qiymat sariq → to'q sariq → yuqori to'q qizil (`WARM`); ko'tarilgan viloyat + krem yorliq, raqam XARITA USTIDA katta; payoff yozuvi tilla (`GOLDT`) qora konturli; reyting raqami chapda tilla; oq sarlavha + tilla qator; markaz subtitr; MUSHUK YO'Q (`CAT=False`); xaritani yopadigan qora panel ISHLATILMAYDI | `templates/ho_main.py` (dizayn), `templates/ref_kelin_kuyov.py` (tuzilish namunasi: 1-qism Kelinlar, Kuyovlar shu koddan) |
| G'alati geografiya | V1 klassik sun'iy yo'ldosh | `templates/v1_classic_sox.py` (+`fetch_sox.py`) |
| Geopolitika | V2 yorqin sun'iy yo'ldosh + navy/tilla kartochkalar | `templates/v2_satellite.py` |
| A vs B / masofa / daryo | V3 sokin Map Story | `templates/v3.py` (+`v2_base.py`) |
| Yillar bo'yicha o'zgarish | V4 sun'iy yo'ldosh brifingi (EOX 2016/2020/2024) | `templates/v4_v5_styles.py` → `Aral` |
| Chegaralar / qo'shnilar | V5 qorong'i data xarita | `templates/v4_v5_styles.py` → `DarkMap` |
Eski hujjatli vektor xarita (paper/grain) ISHLATILMAYDI.

## Hidden Origins tuzilishi — "Kuyovlar" kabi (majburiy, 19-dek)
1. Hook ≤4–5 s: "Nega …?" — IKKI viloyat taqqoslanadi, 0-kadrdan ikkalasi ham bo'yalgan, raqamlari xaritada; bitta katta tilla payoff ("1,8 YIL ERTAROQ", "×4 KO'P").
2. Keyingi gap "Xullas, …" bilan boshlanadi.
3. SANAB TUSHISH: 14 hududning hammasi, eng pastdan eng yuqoriga, guruhlab: "Bir: …, Ikki: …, Uch: …". Har guruhda kamera o'sha viloyatga zoom, viloyat ko'tariladi, aniq raqam xaritada katta, chapda reyting chip (#12–13, #9–10 … #2). Hook'dagi eng yuqori hudud — oxirida yolg'iz klimaks.
4. Xarita hech qachon panel bilan yopilmaydi; ro'yxat/ustun kerak bo'lsa — kichik chip qatorlar, xaritaning bo'sh joyida.
5. Javob aytilmaydi: oxirida farq ekranda ("15 BARAVAR FARQ!") + "Sizningcha, sababi nima?" yoki "Sizning viloyatingiz nechanchi o'rinda? Izohda yozing va do'stingizga yuboring." Oxirgi kadr — butun mamlakat, hamma viloyat rangda, sarlavha "SIZNING VILOYATINGIZDA?" + "IZOHDA YOZING ↓".
6. Mavzu testi: eng yuqori va eng past hudud kamida ~30% farq qilsin (hitlarda 2–4×). Farq kichik bo'lsa (masalan osh narxi 113 vs 134 ming = 18%) — shaxsiy nisbatga o'gir ("oylikka necha qozon osh?") yoki boshqa mavzu ol.
7. 40–55 s.

## Har bir run tartibi
0. `state/log.json` o'qi: oxirgi postlar, mavzular, xatolar (`errors`). Oxirgi 7 kunda bo'lgan mavzuni takrorlama.
1. Windsor `get_data` (connector `instagram`, account `17841473637311085`, fieldlar: timestamp, media_caption, media_views, media_reach,
   media_saved, media_shares, media_comments_count, media_like_count, media_reel_avg_watch_time, media_reel_skip_rate; `last_14dT`)
   → statistikani `state/log.json` ga yoz. Ulashish/ko'rish nisbati eng yuqori mavzu turlariga og'irlik ber.
2. **3 ta variant** tayyorla (mavzu + raqamlar + to'liq skript), hammasi faktlari tekshirilgan. Ichidan **eng emotsional / eng radikal,
   xatosiz va silliq** chiqadiganini tanla. Tanlov sababini log'ga 1 qatorda yoz.
3. **Faktlar qoidasi (muallif sharti):** har raqam rasmiy/ishonchli manbadan (stat.uz, cbu.uz, gov.uz, kun.uz, xalqaro tashkilotlar) va
   eng yangi davr. Tekshirib bo'lmagan fakt **joylanmaydi**: aniq manbasi bor boshqa faktga yoki shu mavzudagi boshqa faktga almashtir.
   Manbalar bir-biriga zid bo'lsa — o'sha raqamni ishlatma. Sabab-oqibatni manbasiz da'vo qilma (savol qilib qo'y).
4. Raqamlar ODDIY xalqqa tushunarli: foiz, o'nli kasr, "har 1000 / har 10 000 kishiga" YO'Q. Faqat to'g'ridan-to'g'ri son ("6 500 ta kam"),
   "2 baravar", yaxlitlangan sonlar (muallif talabi, 18-dek).
   TABIIY gapir: o'zgarishni "oldin → hozir" qilib ayt — "o'tgan yili 7 ta bola tug'ilgan bo'lsa, bu yil 6 ta", "48 mingdan 41 mingga tushdi".
   "Har 7 tadan 1 tasi kam tug'ildi" kabi g'ayritabiiy ulushlar ISHLATILMAYDI (muallif, 18-dek). Har jumlani ovoz chiqarib o'qib ko'r: oddiy odam shunday gapiradimi?
   Hook radikal: aniq guruhga qaratilgan ("Nega toshkentliklar …?").
5. Skript: hook "Nega …?" (ikki viloyat yoki aniq raqam), keyin "Xullas, …". 35–50 s. Raqamlar so'z bilan, "ming" ("bir ming" emas).
   Oxiri: savol + "Izohda yozing" + "Saqlab qo'ying va do'stingizga yuboring".
6. Ovoz: ElevenLabs `creative_generate_speech`, voice **Davronbek – Journalist** `agoC45V78njTIxYzwmSb`, model `eleven_v4`,
   `generations_count: 1`, prompt `[serious] …`. Bir marta; qayta urinma. `creative_get_flow_run_status` → mp3 yuklab ol,
   `media.words` ni `words.json` ga yoz → `python3 pipeline/words2wt.py words.json out/wt.json`; `ffmpeg -i voice.mp3 -ar 48000 -ac 1 out/voice2.wav`.
7. Ish papkasi: `bash pipeline/setup.sh WORK`; mozaikalar `pipeline/fetch.py` `mosaic(name, z, lon0, lon1, lat0, lat1)` (TILES=/tmp/tiles).
   Vertikal kadr uchun mozaika balandligi yetarli bo'lsin (qora chiziq chiqmasin).
8. Shablonni nusxala, faqat SPEC/kalit so'zlar/koordinatalarni moslashtir. **Stills** (6–10 kadr) tekshir: matn ustma-ust tushmasin,
   yorliqlar kadr ichida, raqamlar ovoz bilan bir xil. Keyin render: `python3 film.py vid 0 N | ffmpeg … out/v.mp4`
   (xotira uchun BITTA jarayon). SFX (`templates/sfx_example.py` uslubida) → `bash pipeline/mix.sh WORK DUR` (−14 LUFS).
9. `episodes/<sana>-<slug>/video.mp4` + `script.txt` + `caption.txt` → commit + push (`git -c push.negotiate=true push origin main`).
   Ochiq havola: `https://khafiz13.github.io/xu11as_v/episodes/<sana>-<slug>/video.mp4` (200 + video/mp4 qaytguncha `curl -sI`, 3 daqiqagacha).

## Tavsif (caption)
2–3 qisqa paragraf: hook savol + emoji, asosiy raqamlar, seriya qatori ("Hidden Origins — raqamlar ortidagi O'zbekiston" yoki "G'alati geografiya"/"Geopolitika"),
savol + "Izohda yozing 👇", "📌 Saqlab qo'ying va do'stingizga yuboring", manba qatori, oxirida 5 ta heshteg.

## Joylash (Windsor `execute_action`, connector `instagram`, account `17841473637311085`)
- Reel: `create_video_post`, `video_url`, `caption`, `trial_params: {"graduation_strategy": "SS_PERFORMANCE"}`, `thumb_offset` (hook kadri, ~2000 ms).
- Storis: `python3 pipeline/make_story.py stories/<sana>-<am|pm>.jpg <mozaika.png|-> "<kicker>" "<KATTA RAQAM>" "<qator>" … --src "Manba: …"`
  → push → `create_story` `image_url` = Pages havola. Storis = "kun fakti", profil mavzusiga oid, tekshirilgan, har kuni boshqacha.
- Natija (media_id, vaqt, slug, mavzu, versiya, caption) → `state/log.json`, commit + push.

## Xatolar
- Biror qadam xato bersa (ovoz, render, havola 200 emas, Windsor xatosi): **joylama**. Sababini `state/log.json` → `errors` ga yoz
  (sana, qadam, xato, keyingi safar nima qilinadi). Keyingi run avval shu ro'yxatni o'qib, xatoni takrorlamaydi.
- Ertalabki run joylay olmasa, kechki run ikkita postni ketma-ket joylamaydi — faqat o'zinikini.

## Haftalik review (yakshanba kechqurun)
7 kunlik statistika: eng yaxshi/yomon 3 tadan post (ko'rish, ulashish/ko'rish %, saqlash, skip rate, o'rtacha tomosha), qaysi mavzu/versiya/hook ishladi,
xatolar ro'yxati va tuzatishlar, keyingi hafta uchun 3–5 ta taklif. `state/reviews/<sana>.md` ga yoz; muallif bilan birga ko'rib chiqiladi.
Qoidalar faqat muallif tasdig'idan keyin o'zgartiriladi.
