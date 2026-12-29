# @xu11as — avtomatik kontent qoidalari

Instagram: **@xu11as** (Windsor.ai, connector `instagram`, account id `17841473637311085`).
**HECH QACHON @robotjon_chat (17841428736563567) ga joylanmaydi.**
Muallif (Khafizullo) bilan kelishilgan (18-dek 2026): namuna tasdiqlangach, jadval bo'yicha **so'ramasdan joylanadi**.
Javob va hisobotlar o'zbekcha, qisqa.

## Kunlik jadval (Asia/Tashkent)
| Vaqt | Nima |
|---|---|
| 08:00–10:00 | 1 ta ODDIY Reel + 1 ta interaktiv storis |
| 19:00–20:00 | 1 ta TRIAL Reel + 1 ta interaktiv storis |
**Mavzular ARALASH** (muallif, 18-dek): ertalab/kechqurun qat'iy bo'linmaydi; ketma-ket ikki post bir xil mavzu turida bo'lmasin.
Har run Windsor statistikasidan profilda **eng ko'p uchgan** (ko'rish + ulashish/ko'rish %) videolarni topadi va keyingi videoni
o'shalarning mavzu turi, formati va dizayniga asoslab qiladi (hozir: kuyov/kelin yoshi, ko'chish, uy narxi, oylik, ajrim, Qo'shtepa).
Geopolitika haftasiga 1–2 marta.

## "SO'Z JANGI" seriyasi (muallif, 28-dek) — HAFTASIGA 1 ta (geopolitika kvotasiga kiradi)
Namuna: `episodes/2026-12-23-soz-jangi` (Lukashenko vs Pashinyan, 27,9k ko'rish, 38,5 s tomosha = eng uzun, LEKIN ulashish 0,26%). Muallif: "radikalroq va tarqatishga sabab bo'lsin".
- Ikki rahbar/davlat o'rtasidagi REAL ommaviy so'z to'qnashuvi, 3–5 raund, har iqtibos manbali (sana + nashr), tarjima mazmunan; to'qima iqtibos, haqorat qo'shish, tomon olish YO'Q.
- Radikal = hook'da eng KESKIN real iqtibos (birinchi 2 s da) + qoida 6: "Bu bizga nima?" — O'zbekistonga to'g'ridan-to'g'ri bog'lanish (gaz, migrantlar, savdo, chegara, ODKB/EOII) videoning o'rtasida alohida raund sifatida.
- Yakun: "Kim haq? 1 yoki 2 deb yozing" + ulashish CTA aniq guruhga ("…ni qo'llaydigan do'stingizga yuboring"). Seriya raqami: "So'z jangi #N" (obuna sababi).
- Dizayn: V6 to'xtatilgani uchun V2 (bayroqlar, davlat porlashi, raund kartochkalari). Rahbar fotosi faqat muallif o'zi yuborgan bo'lsa; aks holda bayroq/silueti.
- Mavzu tanlashda: oxirgi 30 kunda yangi bo'lgan to'qnashuv, faktlar tekshirilmasa — joylanmaydi.

## Rasmlar (barcha versiyalar; muallif, 20-dek)
- Faqat **rasmiy manbalar**dan: davlat saytlari (gov.uz, president.uz, vazirliklar, hokimliklar, UzA, stat.uz), BMT/Jahon banki kabi xalqaro tashkilotlar,
  muzey/arxiv (LoC, milliy kutubxona). Sayt shartlari "manba ko'rsatilsa foydalanish mumkin" bo'lishi kerak; bo'lmasa — ochiq litsenziya (Wikimedia Commons PD/CC).
- Har rasmda kredit: "Foto: <tashkilot/sayt> · <yil>" (kartochkada yoki burchakda) va caption oxiridagi Manba qatorida.
- Taniqli shaxslar (rahbarlar, siyosatchilar) fotosi QO'YILMAYDI; joy, bino, xarita, hujjat, arxiv suratlari mumkin.
- Rasm topilmasa yoki ruxsati aniq bo'lmasa — rasmsiz qilinadi (o'ylab topilgan/AI rasm "haqiqiy" deb ko'rsatilmaydi).

## V8 "Afsona" — TO'XTATILDI (muallif, 29-dek: "v8 multfilmni olib tashlayver")
Hech qaysi kun V8 kuni EMAS, ertalab ham, kechqurun ham V8 qilinmaydi. Run topshirig'ida "V8 kunimi" deb so'ralsa — javob doim YO'Q, odatdagi mavzu qilinadi. Shablon va namuna repoda arxiv sifatida qoladi; muallif so'ramasa qaytarma.

## SERIYA "BIZ VA QO'SHNILAR" (muallif, 29-dek) — haftasiga 2 qism: CHORSHANBA va YAKSHANBA ertalab, ODDIY reel
**Seriya — ko'p formatlardan BITTASI, boshqalarini TO'XTATMAYDI (muallif, 29-dek).** Haftadagi 14 slotdan faqat 2 tasi seriya; qolgan 12 tasida barcha versiya va mavzu turlari odatdagidek aylanadi. OBUNA klipi va qism belgisi faqat seriya qismlarida, boshqa videolarga qo'yilmaydi.
Maqsad — yangi obunachi. Bizda va qo'shnilarda (Qozog'iston, Qirg'iziston, Tojikiston, Rossiya) bir xil narsa qancha. Har qism yolg'iz o'zi ham kuchli bo'lsin (kelin/kuyov seriyasida 3-qism atigi 4,9k edi).
- Dizayn: V2, `templates/v2_compare.py`. `SERIYA = ("BIZ VA QO'SHNILAR", N)` — tepada oltin belgi. Muqova (thumb_offset) hook kadri: belgi + katta raqam ko'rinsin.
- Tartib: HOOK (≤4 s) → OBUNA klipi (3 s) → asosiy qism → savol → keyingi qism e'loni.
- **OBUNA klipi har qismda SHART** (muallif): "Obuna bo'lib qo'ying! Sizdan nima ketdi?" — tayyor ovoz `pipeline/assets/obuna.wav`, QAYTA GENERATSIYA QILMA, skriptga ham yozma.
  Ovoz va wt.json tayyor bo'lgach (sfx va filmdan OLDIN): `python3 pipeline/insert_obuna.py <ish papkasi> <hook oxirgi so'zining indeksi>` — ovozga qo'yadi, vaqtlarni suradi, out/obuna.json yozadi; film.py dagi seriya_layer() kartani o'zi chizadi. Klip paytida boshqa zarba/whoosh SFX qo'yma.
- Oxirgi gap: keyingi qism kuni va mavzusi, masalan "Yakshanba kuni: Cobalt kimga qimmat?" Aytilgan qism o'sha kuni chiqishi SHART.
- Caption boshida: "Biz va qo'shnilar · N-qism". Log'da "series": "biz-va-qoshnilar", "episode": N. Bu mavzular boshqa kunlarda qilinmaydi.
- Halollik: bizda arzonroq/yaxshiroq bo'lgan qatorni ham ko'rsat; kurs joylash kunidagi MB kursi; oylikka nisbatan ham solishtir.
- Qismlar: 1) 30-dek JARIMALAR; 2) 3-yan (yakshanba) MASHINA: Cobalt MCM bizda 156,1 mln, Qozog'istonda 6,5 mln tenge (~171 mln, kursiv.media 23.09.2026) — bizda arzonroq, lekin o'rtacha oylik bizda ~7,3 mln, u yerda 480,5 ming tenge: taxminan 21 oylik vs 13–14 oylik (narx/oylikni yangilab qayta hisobla); 3) 6-yan INTERNET; 4) 10-yan UY NARXI (1 kv.m va necha oylik); 5) 13-yan — izohlarda eng ko'p so'ralgani. Pasport, benzin, svet, pensiya, eng kam oylik, yashash minimumi — QILINGAN, takrorlama.
- Baholash: 4 qismdan keyin haftalik review'da kunlik yangi obunachi va qism ko'rishini oldingi hafta bilan solishtir.

## DAM OLISH REJASI 26–27-dek 2026 (muallif, 25-dek: "gazga o'xshagan OG'RIQLI mavzular") — bu 4 slotda mavzu tanlash o'rniga SHU
Namuna: gaz-import (V2) — "bizda bor edi / to'layapmiz, endi yo'q": har uyga tegadi, oldin → hozir, tashqi sabab, viloyatini izohda so'raydi. V2 dizayn, 45–55 s.
**26-dek (shanba) kechqurun V8 YO'Q — 2-yanvarga suriladi.** Ertalab ODDIY, kechqurun TRIAL (o'zgarmaydi).
1. 26-dek ertalab — SVET: "Nega svet ko'proq ishlab chiqarilyapti, lekin baribir o'chyapti?" 22-dek 297,9 mln kVt·soat, bir yil oldingidan +10% (uzdaily 23.12); Bekobodda mahallalarda cheklov, 22:00 dan ko'cha chiroqlari o'chadi (daryo 23.12). Narx solishtiruvi EMAS (21-dek "svet puli" bilan takror bo'lmasin).
2. 26-dek kechqurun — GAZ davomi: "Gaz yana qimmatlaydimi?" 2027 budjetida gaz subsidiyasi −15,3%, tarif oshishi hisobga olingan (gazeta 15.12); aholiga ko'pi bilan 10% (gazeta 22.12). Import raqamlari takrorlanmasin, "2-qism" deb bog'la.
3. 27-dek ertalab — GO'SHT: "Nega go'shtni Hindistondan olyapmiz-u, narxi baribir oshyapti?" Import 5 yilda 7,2x (spot 24.11); suyaksiz mol go'shti yiliga +17,3%, qo'y +19,4% (spot 10.12). 130 ming so'm — PROGNOZ, haqiqiy narx deb yozma.
4. 27-dek kechqurun — MIGRANT: "Nega bir yilda 321 ming o'zbek Rossiyadagi ishidan ketdi?" 1.11.2026 da 715 ming, −31% (anhor.uz). Jo'natilgan pul miqdori mavzusi EMAS (22-dek takror). Deport 143 ming — BARCHA xorijliklar, faqat o'zbeklar deb yozma.
Har raqam joylashdan oldin manbada qayta tekshiriladi, TAKROR TEKSHIRUVI amal qiladi. Tasdiqlanmasa — shu ruhdagi boshqa og'riqli mavzu (uyga tegadigan). Sabablarni manbasiz aytma, hech kimni ayblama.

## BAYRAM REJASI 30-dek 2026 – 3-yan 2027 (muallif, 29-dek: "og'riqli mavzular ko'proq") — shu kunlari mavzu tanlash o'rniga SHU
Ertalab ODDIY, kechqurun TRIAL. Har kuni kamida 1 tasi V2, ikkinchisi boshqa versiya.
1. 30-dek ertalab — **"BIZ VA QO'SHNILAR" 1-QISM: JARIMALAR** (seriya qoidasi bilan; muallif, 29-dek: "eng muhimi"): bizda qancha, qo'shnilarda qancha. V2 (`templates/v2_compare.py`), bayroqlar, ustunlar.
   Hook: "Nega telefon uchun jarima bizda Rossiyadagidan 6 baravar ko'p?" Birinchi marta, chegirmasiz to'liq summa:
   | | O'zbekiston | Qozog'iston | Qirg'iziston | Rossiya |
   |---|---|---|---|---|
   | Rulda telefon | 1,32 mln so'm | 21 625 tenge ≈ 580 ming | 3 000 som ≈ 420 ming | 1 500 rubl ≈ 224 ming |
   | Tezlik +20–40 km/soat | 2,2 mln | 43 250 tenge ≈ 1,16 mln | 3 000 som ≈ 420 ming | 750 rubl ≈ 112 ming (bizdan ~20 baravar kam) |
   | Qizil chiroq | 1,32 mln | 43 250 tenge ≈ 1,16 mln | 5 500 som ≈ 770 ming | 1 500 rubl ≈ 224 ming |
   | Kamar | 220 ming | 21 625 tenge ≈ 580 ming (bizdan KO'P) | 1 000 som ≈ 140 ming | 1 500 rubl ≈ 224 ming |
   Manba: gazeta.uz 4.09.2026 (BHM 440 ming); tengrinews 2026; zakon.kg, 24.kg; KoAP RF 2026. Kurslar taxminiy (rubl 149,2; som 139,3; tenge ~26,9) — joylash kuni MB kursi bilan QAYTA HISOBLA.
   Ogohlantirishlar: qizil chiroq bizda ayrim saytlarda 2 BHM (880 ming) deb yozilgan, gazeta.uz 3 BHM — lex.uz MJtK 128-4 dan tekshir, hal bo'lmasa bu qatorni TASHLA. Tojikiston: faqat qizil chiroq topildi (702–858 somoni), zaif manba — tasdiqlanmasa qo'shma.
   Chegirmalar: Qirg'iziston 70%, Rossiya 25%, bizda 50% (gazeta'da yo'q, tekshir) — captionda ayt. Qozog'istonda 1-yanvardan jarimalar +8,5%. Kamar qatorini albatta ko'rsat (halol: hammasi bizda qimmat emas). Qoidabuzarlikni oqlama.
   Savol: "Oxirgi jarimangiz qancha edi?" Ulashish: "haydovchi do'stingizga yuboring".
2. 30-dek kechqurun — DASTURXON: Yangi yil dasturxoni necha pul? So'rovda ko'pchilik 1–3 mln, ayrimlar 4 mln (spot 25.12); o'tgan yil bitta do'kon hisobi 0,9–1 mln (anhor). Bu ikki raqam usuli HAR XIL — "shuncha oshdi" deb solishtirma. Yashash minimumi 715 ming bilan yonma-yon qo'yish mumkin.
3. 31-dek ertalab — DORI: dorixonalar ustamani 10% dan 3 baravargacha oshirgan: 166 222 holat, 2,18 mlrd so'm ortiqcha olingan, 281 dan ortiq dorixona (Raqobat qo'mitasi, spot 30.11). Dorixona nomi aytilmaydi. V2.
4. 31-dek kechqurun — 1-YANVARDAN cho'ntakda nima o'zgaradi: nasiya 12 oydan oshmaydi, chetdan tovar to'lovi 30% -> 20% va h.k. (kun.uz 24.12, spot 24.12). Faqat kuchga kirgani tasdiqlanganlari, "taklif"larni qonun deb yozma.
5. 1-yan ertalab — KONTRAKT: Toshkent yuridik univ. bakalavr 22,5 mln, magistr 18,6 -> 24,4 mln (aniq.uz); O'zMU 8,1–12,4 mln (infoedu). O'rtacha/mediana oylikka nisbatan ko'rsat. V2.
6. 1-yan kechqurun — YILNING BIRINCHI CHAQALOQLARI viloyatlar bo'yicha (2026: 1 094 ta, Farg'ona 138, Sirdaryo 19). FAQAT 1-yan 2027 yangi raqami chiqqan bo'lsa; chiqmasa — boshqa og'riqli viloyat mavzusi. Hidden Origins.
7. 2-yan ertalab — QOZOG'ISTON RUXSATNOMASI (QazETA): 1-yan Ostona va Olmaota aeroportlari, 1-mart boshqa punktlar, 1-iyul majburiy (spot 24.12). Narxi va kimga tegishini tekshir. V2.
8. 2-yan kechqurun — VILOYATLAR mavzusi (muallif tanladi): 14 hudud, og'riqli ko'rsatkich, 3 variantdan >= 4/5. TAKROR TEKSHIRUVI majburiy. Hidden Origins.
9. 3-yan ertalab — **"BIZ VA QO'SHNILAR" 2-QISM: MASHINA** (seriya bo'limiga qara).
   4-yan ertalab — NARXLAR: "7% deyishadi, lekin sizning cho'ntagingizda-chi?" Noyabr yillik inflyatsiya 7%, benzin +19,6%, tuxum +13,2% (kun.uz 8.12); suyaksiz mol go'shti +17,3%, qo'y +19,4% (spot 10.12). Go'sht videosidagi so'm narxlarini takrorlama. V2.
   (Zaxira: HAVO — Toshkent havosi, yoqilg'i yoqish 54–57%, anhor 27.12; biror mavzu tasdiqlanmasa ishlat.)
10. 3-yan kechqurun — YOSHLAR ISHSIZLIGI: 15–24 yoshda 11,4%, umumiy 4,6% (2025, ETF 07.2026); 342 ming ishsiz yosh. Yangiroq raqam bo'lsa shuni ol.
Har raqam joylashdan oldin manbada qayta tekshiriladi; tasdiqlanmasa — shu ruhdagi boshqa og'riqli mavzu. Hech kimni ayblama, sababni manbasiz aytma.
"So'z jangi" haftalik qismi shu kunlarga to'g'ri kelsa — og'riqli mavzuni emas, 3-yan kechqurungi slotni oladi.

## KEYINROQ (hozir QILMA)
"Dunyo 24 soatda: bizga nima?" yangi versiyasi — muallif 5-yanvarda ko'rib chiqadi, unga qadar boshlanmaydi.

## TRIAL vs ODDIY test (muallif, 19-dek — davom etadi)
- Har kuni 2 Reel (muallif, 22-dek QAT'IY): **ERTALAB — ODDIY** (trial_params BERILMAYDI), **KECHQURUN — TRIAL** (`trial_params: {"graduation_strategy": "SS_PERFORMANCE"}`).
  Mavzu turidan qat'i nazar shunday. Ertalab joylanmagan bo'lsa ham kechki — trial.
- Har postda `reel_type` (trial|regular) log'ga yoziladi; haftalik review ikkalasini 24 soat/72 soatdagi ko'rish, ulashish/ko'rish, skip rate bo'yicha solishtiradi.

## MAVZU TANLASH — ENG MUHIMI (muallif, 19-dek)
Mavzular o'sha kelishilgan turlardan (pastdagi jadval), versiya mavzuga mos. Lekin mavzu **yetarlicha radikal va emotsional** bo'lishi SHART.
3 variantning har birini 5 savol bilan bahola (har "ha" = 1 ball), eng yuqori ballisi olinadi, 4 dan kam bo'lsa — yangi variant qidir:
1. Shaxsan tegadimi? (pul, oylik, uy, to'y/oila, bola, ko'chish/ish uchun ketish, adolatsizlik, chegara/suv/urush xavfi)
2. Tomoshabin O'Z viloyati/guruhini qidiradimi? (14 hudud yoki "biz vs ular")
3. Hook'da aniq odamlar guruhi va zarba bormi? ("Nega sirdaryoliklarning yarmi…", "Nega afg'onlar suvimizni…")
4. Farq kattami? (eng yuqori va eng past kamida 2 baravar; 18% kabi kichik farq — RAD)
5. Do'stiga "qara!" deb yuboradimi? (g'azab, hayrat, faxr yoki "bizniki yaxshiroq" hissi)
6. **Chet el mavzusi bo'lsa — doim O'zbekistonga bog'la (muallif, 23-dek).** Chet davlat/siyosat/dunyo solishtiruvi o'zi yetmaydi: hook va asosiy raqam
   tomoshabinning cho'ntagi yoki hayotiga tegsin ("bizga nima bo'ladi?"). Dalil: gaz (Xitoy→bizning gaz bosimi) 597k va 17,8k ulashish;
   So'z jangi (faqat chet siyosat) 31 s tomosha, lekin 10 ulashish; svet 1,6k, eng kam oylik 0,7k. 1-savolga "ha" faqat O'zbekistonga to'g'ridan-to'g'ri ta'sir bo'lsa.
**MUALLIF, 28-dek (haftalik review'dan keyin):** go'sht darajasidagi MUHIM, har uyga tegadigan mavzular (bozordagi kundalik narx: un/non, piyoz-kartoshka, shakar kabi — "chetdan olyapmiz-u, narx oshyapti" + viloyatlar narxi + "Sizda necha pul?") va QO'SHNI DAVLATLAR bilan solishtirish ("biz vs qozoqlar", Pasport formulasi) ma'qullandi. Har raqam baribir tekshiriladi, 7 kun ichida takror yo'q.
Namuna sifatida uchgan videolar: Kuyov yoshi 198k (7% ulashish), Qashqadaryodan ketish 133k, Kelin 102k, Qo'shtepa 85k, Uy narxi 81k, Oylik 55k, Ajrim 53k.
RAD etilgan namunalar: osh narxi (farq 18%), tug'ilish (faqat Toshkent), chet eldan ko'chib kelganlar (begona, kichik sonlar), kredit, uy qurilishi, Orol.

## VERSIYALAR ALMASHINUVI (muallif, 25-dek: "bir versiyani ko'p ishlatyapsan, gaz versiyasidaqasini ham ko'p ishlat") — QAT'IY
19–25-dekda deyarli faqat Hidden Origins va V6 chiqdi, V2 (gaz, eng ko'p uchgan) atigi 2 marta. Endi:
- Har kuni 2 reeldan KAMIDA 1 tasi **V2** (gaz videosi dizayni). Dam olish rejasi (26–27-dek) — to'rttalasi V2, o'zgarmaydi.
- Bir kundagi 2 reel bir xil versiyada bo'lmasin (V2 rejalashtirilgan kunlar bundan mustasno). **V6 TO'XTATILGAN (muallif, 28-dek: svet puli 1,8k, pensiya 0,4k, Pasport V6 20k < V2 54k) — muallif qayta ruxsat bermaguncha V6 ishlatilmaydi; dunyo/qo'shni solishtiruvi faqat V2 (`templates/v2_compare.py`).** Hidden Origins — ko'pi bilan 4 ta.
- "Dunyo/qo'shnilar bilan solishtirish" mavzusi endi avvalo **V2**: `templates/v2_compare.py` (Pasport videosi: davlat qizil/O'zbekiston sariq porlash, bayroq, katta raqam, ustunlar, X li yo'l). Asl gaz namunasi: `episodes/2026-12-20-gaz-import/film.py`.
- Mos kelganda V1, V3, V4, V5, V7 ham ishlatilsin. Mavzu tanlashdan oldin log'dagi oxirgi 6 postning `version` ini sanab chiq. Quyidagi jadval bilan zid kelsa — SHU bo'lim ustun.

## Versiyalar (mavzu turi → uslub, oldindan kelishilgan)
| Mavzu turi | Uslub | Shablon |
|---|---|---|
| Viloyat va hayot (statistika) | **Hidden Origins DIZAYNI = "KUYOVLAR" (Kuyov yoshi, 198k) videosi bilan bir xil — O'ZGARTIRILMAYDI** (muallif, 19-dek; faqat dizayn, tuzilish avvalgidek). Qorong'i relyefli sun'iy yo'ldosh; viloyatlar ISSIQ palitra: past qiymat sariq → to'q sariq → yuqori to'q qizil (`WARM`); ko'tarilgan viloyat + krem yorliq, raqam XARITA USTIDA katta; payoff yozuvi tilla (`GOLDT`) qora konturli; reyting raqami chapda tilla; oq sarlavha + tilla qator; markaz subtitr; qora mushuk QOLADI (`CAT=True`); xaritani yopadigan qora panel ISHLATILMAYDI | `templates/ho_main.py` (dizayn namunasi: `templates/ref_kelin_kuyov.py`) |
| G'alati geografiya | V1 klassik sun'iy yo'ldosh | `templates/v1_classic_sox.py` (+`fetch_sox.py`) |
| Geopolitika | V2 yorqin sun'iy yo'ldosh + navy/tilla kartochkalar | `templates/v2_satellite.py` |
| A vs B / masofa / daryo | V3 sokin Map Story | `templates/v3.py` (+`v2_base.py`) |
| Yillar bo'yicha o'zgarish | V4 sun'iy yo'ldosh brifingi (EOX 2016/2020/2024) | `templates/v4_v5_styles.py` → `Aral` |
| Chegaralar / qo'shnilar | V5 qorong'i data xarita | `templates/v4_v5_styles.py` → `DarkMap` |
| Dunyo bilan solishtirish (O'zbekiston vs boshqa davlatlar: oylik, narx, soliq, benzin…) | **V6 "Dunyo"** — qora tekis dunyo xaritasi, davlat to'q sariq + porlash, O'zbekiston kulrang-oq; tepada kartochka (nom, qatorlar, "bizdan ×N" pill), hook katta "×N", pastda O'zbekiston vs davlat ustunlari, mushuk, markaz subtitr. 40–55 s, 4–6 davlat (qo'shnilardan boshlab eng kattasiga). Raqamni hayotga o'gir ("oyiga 300 kg go'sht"), valyutani so'm/dollarga keltir, manba va yilni yoz | `templates/v6_world.py` (faqat SPEC; `ne/ne_10m_admin_0_countries`; BAYROQLAR (muallif, 22-dek): har ko'rsatilgan davlat ustida hilpirayotgan bayroq + ustunlarda bayroq ikonkasi — `python3 pipeline/get_flag.py "Kazakhstan" flags/KAZ.png` (Commons PD), BARS['iso']) |
| Yaqin joy hikoyasi: anklav, chegara yo'li, qishloq, dara, daryo bo'yi (kichik hudud, relyef muhim) | **V7 "Relyef"** (muallif, 20-dek; namunadan FAQAT dizayn) — qiya 3D relyef (DEM parallax), iliq to'q sariq-yashil grade, krem chegara + porlash, firuza hudud, qora yorliq-kartochka (firuza nuqta + ko'rsatkich chiziq), tepada seriya + rang legendasi, yo'nalish pill'lari, katta tilla yil kartochkasi, RASMLAR faqat RASMIY yoki ochiq manbadan (pastdagi "Rasmlar" qoidasi), qora qutili subtitr | `templates/v7_terrain.py` (SPEC; `pipeline/fetch.py` z12 + `pipeline/dem.py`) |
Eski hujjatli vektor xarita (paper/grain) ISHLATILMAYDI. Eski "Plakat" (tekis explainer) rad etilgan (20-dek) — ISHLATILMAYDI.

## Har bir run tartibi
0. `state/log.json` o'qi: oxirgi postlar, mavzular, xatolar (`errors`). Oxirgi 7 kunda bo'lgan mavzuni takrorlama.
   **TAKROR TEKSHIRUVI (24-dek, muallif):** log faqat 18-dekdan boshlanadi, muallif undan oldin o'zi joylagan videolar unda YO'Q. Shuning uchun mavzu tanlashdan oldin
   Windsor'dan `last_30dT` bo'yicha (tarif faqat 30 kun beradi; muallif, 28-dek: undan eskisi o'xshash bo'lsa o'zi aytadi; takror/o'rinbosar postlarni muallif o'zi o'chiradi) profildagi BARCHA media_caption'larni ol va variantni ular bilan solishtir. Bir xil ko'rsatkich (masalan ko'chish, kelin/kuyov yoshi, oylik, ajrim, umr,
   vodoprovod, uy narxi, to'y) yangi raqam bilan bo'lsa ham TAKROR hisoblanadi — rad. Xato misol: 24-dek "ichki ko'chish" = 4-dek "Qashqadaryodan ketishyapti".
1. Windsor `get_data` (connector `instagram`, account `17841473637311085`, fieldlar: timestamp, media_caption, media_views, media_reach,
   media_saved, media_shares, media_comments_count, media_like_count, media_reel_avg_watch_time, media_reel_skip_rate; `last_14dT`)
   → statistikani `state/log.json` ga yoz. Ulashish/ko'rish nisbati eng yuqori mavzu turlariga og'irlik ber.
   **OBUNA KUZATUVI (muallif, 28-dek):** shu bilan birga `date, follower_count_1d` (`last_7d`) va `followers_count` ni ol → log'dagi `stats` yozuviga
   `followers_total` va `new_followers_by_day` qilib yoz (media_follows Reel'lar uchun kelmaydi).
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
   **OBUNA VA'DASI (muallif, 28-dek):** eng oxirgi jumla va oxirgi kadr (kartochka): "Obuna bo'ling — ertaga: <keyingi mavzu>".
   Keyingi mavzuni shu run tanlab, log'ga `next_promise` (sana, slot, mavzu, seriya) qilib yozadi; keyingi run AVVAL shu va'dani bajaradi
   (faktlar tasdiqlanmasa — shu seriyadagi eng yaqin mavzu, sababi log'da). Aniq mavzu bo'lmasa — seriya va'dasi ("ertaga yana bitta narx").
   **RAQAMLI SERIYALAR:** har Reel bitta seriyaga kiradi va sarlavha/caption'da raqami bilan: "Narxlar #N" (bozordagi narx, go'sht formulasi),
   "Biz vs qo'shnilar #N" (qo'shni davlat solishtiruvi), "So'z jangi #N", "Viloyatlar #N" (Hidden Origins viloyat statistikasi). N log'dan hisoblanadi.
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
savol + "Izohda yozing 👇", "📌 Saqlab qo'ying va do'stingizga yuboring", "🔔 Obuna bo'ling — ertaga: <next_promise>", manba qatori, oxirida 5 ta heshteg.
Seriya qatori raqam bilan: "Narxlar #N — raqamlar ortidagi O'zbekiston" va h.k.

## Joylash (Windsor `execute_action`: Instagram `17841473637311085` + YouTube `229675`)
- Reel: `create_video_post`, `video_url`, `caption`, `thumb_offset` (hook kadri, ~2000 ms); `trial_params` faqat Trial navbatida.
- Reel: Trial yoki Oddiy — yuqoridagi test qoidasi bo'yicha (Oddiyda `trial_params` umuman berilmaydi).
- **Storis — INTERAKTIV (muallif, 19-dek; "bemani kun fakti" EMAS).** API so'rovnoma/quiz stikerini qo'ya olmaydi, shuning uchun interaktivlik rasmning o'zida:
  har run 2 ta storisni KETMA-KET joylaydi (bosib o'tish = javob):
  1) SAVOL kartasi: "QAYSI VILOYATDA …?" / "SIZNINGCHA …?" + 2–3 variant (A / B / C), pastda "Javobni DM'ga yozing 👇 · javob keyingi storisda →";
  2) JAVOB kartasi: to'g'ri variant katta raqam bilan + "Siz topdingizmi? 🔥" + "To'liq video — profilda".
  Savol bugungi Reel mavzusiga yoki profilga oid (viloyatlar, pul, oila, chegara), tekshirilgan raqam, har safar boshqacha. Yasash:
  `python3 pipeline/make_quiz_story.py q stories/<sana>-<am|pm>-q.jpg - "SAVOL?" "A" "B" ["C"]`
  `python3 pipeline/make_quiz_story.py a stories/<sana>-<am|pm>-a.jpg - "SAVOL?" "A" "B" ["C"] --ok B --big "3,0 MLN" --note "izoh" --src "Manba: …"`
  (namuna: stories/2026-12-19-extra-q.jpg / -a.jpg). Matnda emoji ishlatilmaydi (shrift chiqarmaydi).
  → push → `create_story` (avval savol, keyin javob). Storis YouTube'ga joylanmaydi.
- **YouTube Shorts — Windsor limiti: har 13:00 (Toshkent) dan keyingi 24 soatda 1 ta video (20-dek aniqlandi):** shuning uchun YouTube'ga FAQAT KECHKI run o'z Reel'ini yuklaydi; ertalabki run YouTube'ga yuklamaydi (limit oynasi kechagi kechki post bilan band). Backlog yig'ilmaydi. Tafsilot: Windsor `execute_action`, connector `youtube`, account `229675` (kanal "Xu11as", @xu11as1, UCC70O_WQ23mr1GLTPA2XAZw), action `upload_video`:
  `video_url` = o'sha Pages havola, `title` = hook savoli (≤90 belgi) + " #shorts", `description` = Instagram caption (≤5000), `tags` = caption'dagi hashtaglar (# siz),
  `made_for_kids: false`, `privacy_status: "public"`, `category_id: "27"` (Education). Storis YouTube'ga joylanmaydi. HECH QACHON boshqa YouTube kanalga emas.
  YouTube xato bersa Instagram posti o'chirilmaydi: xatoni `errors` ga yoz, keyingi run boshida o'sha videoni YouTube'ga qayta yukla (bir marta).
- Natija (media_id, youtube_video_id, vaqt, slug, mavzu, versiya, caption) → `state/log.json`, commit + push.

## Xatolar
- Biror qadam xato bersa (ovoz, render, havola 200 emas, Windsor xatosi): **joylama**. Sababini `state/log.json` → `errors` ga yoz
  (sana, qadam, xato, keyingi safar nima qilinadi). Keyingi run avval shu ro'yxatni o'qib, xatoni takrorlamaydi.
- **ISTISNO — Instagram videoni qayta ishlay olmasa** (muallif, 21-dek): faqat `create_video_post` "Instagram could not process the video" / "container status: ERROR" xatosini bersa,
  avval Windsor `get_action_history` (connector `instagram`, account `17841473637311085`) bilan video chiqmaganini tekshir, keyin AYNAN shu parametrlar bilan (reel turi ham o'zgarmaydi) **BIR MARTA** qayta urin.
  O'tsa — odatdagidek davom et (storis, log) va xatoni `errors` ga "resolved" bilan yoz. Ikkinchi marta ham xato bersa — to'xta. Chiqqan-chiqmagani noaniq bo'lsa yoki xato boshqa bo'lsa — qayta urinma.
- Ertalabki run joylay olmasa, kechki run ikkita postni ketma-ket joylamaydi — faqat o'zinikini.

## Haftalik review (yakshanba kechqurun)
7 kunlik statistika: eng yaxshi/yomon 3 tadan post (ko'rish, ulashish/ko'rish %, saqlash, skip rate, o'rtacha tomosha), qaysi mavzu/versiya/hook ishladi,
xatolar ro'yxati va tuzatishlar, OBUNA: haftalik yangi obunachilar (oldingi hafta bilan) va qaysi kun/videodan keyin ko'paygani, va'dalar bajarildimi, keyingi hafta uchun 3–5 ta taklif. `state/reviews/<sana>.md` ga yoz; muallif bilan birga ko'rib chiqiladi.
Qoidalar faqat muallif tasdig'idan keyin o'zgartiriladi.
