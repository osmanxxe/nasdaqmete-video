# nasdaqmete günlük video akışı

> ANALİZ: İşe başlamadan `analiz/ig.md` dosyasını oku ve aktif deneyi uygula. Sabit kurallarla (format, süre, kredi, çağrı, risk notu) çelişirse sabit kural geçerli.

Bu dosya zamanlanmış görevin her çalışmada uyguladığı talimattır. Her çalışma sıfırdan başlar.
Kullanıcıya soru sorma; bir adım başarısız olursa **hiçbir şey paylaşma**, hatayı bildir ve dur.

## Kota tasarrufu (her zaman uy)
- Az konuş, az düşün: ara açıklama yazma, sadece işi yap. Son rapor en fazla 5 satır.
- Web araması en fazla 2 tane (hisse sebebi için). Sayfaları WebFetch ile okumak yerine arama özetleriyle yetin.
- Dosyaları gereksiz yere okuma; chatvid.py'yi açma, sadece çalıştır. Videonun karelerine/ekran görüntüsüne bakma.
- ElevenLabs durumunu tek bir `creative_get_flow_run_status` çağrısıyla sorgula (önce `sleep 15`); tamamlanmadıysa bir kez daha `sleep 15` + sorgu.
- Bir adım iki denemede olmazsa uğraşmaya devam etme: dur ve hatayı raporla.

## SERT KURAL: video en fazla 35 saniye
Toplam süre **35 sn'yi asla geçmesin**. Senaryoyu baştan buna göre yaz: 5–6 mesaj, seslendirilen toplam ≤ 26 sn (mesaj başına ≤ ~70 karakter `say`).
Sesleri indirince her mp3'ün süresini `ffprobe` ile topla; toplam > 26 sn ise paylaşma, en uzun mesajı kısaltıp yalnızca o satırı yeniden üret. Video bitince `ffprobe` ile süre ≤ 35 sn doğrula; değilse paylaşma ve raporla.

## VİRAL KURALLARI (aşağıda çelişen bir şey varsa BUNLAR geçerli)
Sebep: 6-7 Aralık reel'lerinde ortalama izlenme süresi yalnızca ~4 sn, paylaşım 0. Hedef: ilk 3 saniyede tutmak ve sonuna kadar izletmek.
- Süre hedefi **18-24 sn** (35 sn sert sınırı aynen geçerli): 4-5 mesaj, toplam ses ≤ 19 sn.
- İlk mesaj ≤ 40 karakter, merak/çelişki ile başlar; ses etiketi kısa olsun (uzun [sighs]/[gasps] ile açma). Ses 0. saniyede başlar.
- "N TL → X TL" kartı en geç 3. mesajda gelsin; ondan sonra yeni bir ters köşe olsun (sonuna kadar izlesinler).
- Son çağrı mesajı ≤ 3,5 sn (üç öğe yine olsun: işlemleri kaçırma, biyodan kanala gel, sayfayı takip et).
- `card` içine `period` yaz: "BUGÜN", "DÜN" veya "BU HAFTA" (gerçek döneme göre).
- Instagram açıklaması (uzun kalır): ilk satır ≤ 100 karakterlik kanca; ortada izleyiciye hisseyle ilgili GERÇEK tek bir soru
  (ör. "Sen bu seviyeden sonra ne beklersin? Yoruma yaz"); ardından "Bunu görmesi gereken arkadaşına gönder 📩".
- Instagram etiketi **en fazla 5**: #borsa #nasdaq #TICKER + konuyla ilgili 2 etiket (aşağıdaki "8-12 etiket" geçersiz).
- Eşik: en az %50; %50+ yoksa en çok yükseleni paylaş. Görev metnindeki "%70" ifadeleri eskidir, geçersiz.
- Risk notu ve "yatırım tavsiyesi değildir" kalır; uydurma bilgi, kazanç vaadi yok.

## 10 ARALIK 2026 VİRAL GÜNCELLEMESİ (yukarıdaki her şeyden ve görev metninden ÖNCELİKLİ)
Kullanıcının önceliği viral video. Ölçüm: 6-9 Aralık reel'leri ortalama 3-4 sn izlendi, paylaşım 0, görüntülenme 160-475.
- Süre **15-20 sn**: 4-5 mesaj, toplam ses ≤ 17 sn (35 sn sınırı aynen geçerli).
- İlk mesaj ≤ 35 karakter ve izleyiciye dokunsun ("100 binin vardı, değil mi?", "Bunu sana kim söylemedi?"). İlk seste uzun etiket yok.
- Sonuç kartı en geç 3. mesajda. `card` içine `to` yaz: mesaj metnindeki TL sonucuyla birebir aynı sayı.
- Kartlı mesajdan sonraki replik, arkadaşa göndertecek bir an olsun (herkesin "bu sensin" diyeceği bir pişmanlık/şaka).
- Instagram açıklamasının ikinci satırı: "Bunu hep geç kalan arkadaşına gönder 📩" (sözünü her seferinde değiştir).
- Görev metnindeki "2b EK METİN" testi BİTTİ (7 Aralık reel'leri 475 ve 384 izlenme, 5000 altı): metni hiçbir yere ekleme, bunun için metrik sorgulama.

## KREDİ SINIRI (4 Ocak 2027'ye kadar; aşağıdaki her uzunluk kuralından ÖNCELİKLİ)
Bir videodaki tüm `say` metinlerinin toplamı (ses etiketleri dahil) **en fazla 230 karakter**, 4 mesaj.
Seslendirmeden önce karakterleri say; fazlaysa kısalt. Her satır bir kez üretilir (yalnızca başarısız olan satır yeniden).

## 0. Hazırlık
- Repo: `osmanxxe/nasdaqmete-video` (yalnızca bu repo; `onurbey-2`'ye ASLA dokunma).
- Slot: görev metni `SLOT=ogle` veya `SLOT=aksam` der.
  - `ogle`  → Instagram 13:30 (Europe/Istanbul, +03:00)
  - `aksam` → Instagram 20:30
- Buffer org `6b1494829a5817de0a00fe97`
  - Instagram (nasdaqmete): `6b1496888541f09ecb5daea3`
- ElevenLabs (model `eleven_v3`, `generations_count: 1`). **Her videoda farklı erkek sesleri**: iki karakter (Cemil = bilgiç/alaycı, soldaki;
  Rıza = saf/hep geç kalan, sağdaki) de erkek. Aşağıdaki havuzdan seç; `log.json`'daki son 3 videoda kullanılan sesleri tekrar seçme,
  aynı videoda iki karakter farklı ses olsun. Seçtiğin iki `voice_id`'yi `log.json`'a `sesler` olarak yaz. Yeni ses araması/aboneliği/ücretli ek yok;
  tüm sesler aynı jeton/karakter fiyatındadır (ücretsiz ek bir seçenek yok), jeton tasarrufu kısa metinle sağlanır.
  - `djCrLiIhRk9t9j1Zxmy4` Semih Bal (genç, sakin) · `TA7RCSTD5b2z14h1TDTX` Piko (genç, enerjik) · `Q5n6GDIjpN0pLOlycRFT` Yunus (genç, kendinden emin)
  - `lxZLq5dcyw12UangGJgN` Cavit (enerjik, hızlı) · `7VqWGAWwo2HMrylfKrcm` Fatih Yıldırım (derin) · `ewgzwVywwo2pwiucAGxW` Fuat Han (samimi)
  - `tILIOdKERNNbBHVEXk7I` Hasan Yasin (sıcak) · `c9eIhSvMHBxtYhLX4oBt` Orçun Togan (sıcak) · `z2ObNnp0E5ZGeTlSXkX0` Mert Aksoy (ciddi)
  - Cemil için daha olgun/alaycı sesleri (Fatih, Fuat, Mert, Hasan), Rıza için genç/saf sesleri (Piko, Yunus, Semih, Cavit) tercih et.
- Jeton tasarrufu: yukarıdaki KREDİ SINIRI geçerli; test amaçlı fazladan ses üretme.

## 0.5 Çift paylaşım kontrolü
Buffer `list_posts` ile (status scheduled/sent) bu slotun Instagram saatinin ±15 dk içinde zaten bir Instagram gönderisi varsa
bu çalışmayı atla ve "zaten planlı" diye raporla.

## 1. Hisse seç
- Hafta içi (Pzt–Cuma):
  `curl -s -A "Mozilla/5.0" "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?scrIds=day_gainers&count=25"`
  - `ogle` çalışması ABD piyasası kapalıyken olur → liste son seansın kapanış yükselenleridir ("dün" de).
  - `aksam` çalışması seans içidir → liste canlıdır ("bugün şu an" de).
- Hafta sonu: haftanın en çok yükselenlerini web aramasıyla bul (ör. "top gaining stocks this week"), haftalık yüzdeyi kullan.
- **Öncelik: en az %50 yükselmiş hisse. %50+ yoksa ASLA atlama: listedeki EN ÇOK yükselen uygun hisseyi seç ve paylaş.** (Her slot mutlaka paylaşılır.)
  - **Hafta içi (Pzt–Cuma): SADECE gün içi/günlük yükselenler.** `day_gainers`, `small_cap_gainers`, `aggressive_small_caps`
    screener'larına bak (`count=100`, `regularMarketChangePercent`'e göre sırala). %50+ bulmak için küçük şirketler ve 1 $ altı
    hisseler de olabilir (en az 0,10 $). Haftalık/aylık yükselişe geçme. Hiç %50+ günlük yükselen yoksa en yüksek günlük yükseleni seç (yine paylaş), raporda yüzdeyi yaz.
  - **Hafta sonu (Cmt–Paz): haftanın en çok yükselenleri** (web araması), haftalık yüzdesi %50+ olanlardan seç, yoksa en çok yükseleni seç; videoda "bu hafta" de.
- Kurallar: listedeki gerçek yükselenlerden seç; Nvidia/Apple gibi dev şirketleri (piyasa değeri > 200 milyar $) atla.
  `log.json`'daki son 6 kayıtta olan hisseyi tekrar seçme. Aynı gün öğlen ve akşam farklı hisse olsun.
- Seçtiğin hisse için neden yükseldiğini web aramasıyla bul (1–2 arama). Bulamazsan "belirgin bir haber yokken" de, uydurma.

## 2. Senaryo yaz (FORMAT HİÇ DEĞİŞMEZ)
**İSİM / KANCA / MANTIK kuralları (her videoda uygula):**
- **İsimler her videoda farklı olsun.** Bu dosyada geçen "Cemil" (bilgili, alaycı, soldaki) ve "Rıza" (saf/meraklı, sağdaki) sadece ROL adıdır;
  her videoda yeni Türk erkek isimleri seç (ör. Kerem, Tuncay, Burak, Mert, Emre, Oğuz, Serkan, Barış, Cenk, Volkan, Tolga, Yiğit),
  `log.json`'daki son 6 videoda kullanılan isimleri tekrar etme, `isimler` olarak kaydet. `spec.json`'daki `contact` = soldaki kişinin adı.
- **Kanca "hisse yükseldi" diye başlamasın.** İlk mesaj ve ekrandaki `hook`, izleyiciyi merak ettiren, her videoda FARKLI bir açılış olsun:
  "Oha, bugün çok ilginç bir şey oldu 😳", "Bunu kimse konuşmuyor ama...", "Dur dur, şunu duydun mu?", "Abi sen bunu görmedin mi?", "Haberi duyan herkes bir anda...",
  "Bir şey itiraf edeceğim...", "Bugün borsada garip bir şey var". Yükseliş rakamı kancada değil, sohbetin ortasında açılsın.
- **Sohbet MANTIKLI olsun:** haber/sebep → şirketin ne yaptığı → hisseye etkisi zinciri sohbette açıkça anlatılsın; izleyici "bunun hisseyle ne alakası var?" diye
  sormasın. Karakterlerden biri bu soruyu sorsun, diğeri sade bir dille cevaplasın. Espri, gerçek sebepten ya da karakterin durumundan doğsun; sebepten bağımsız
  saçma espri (ör. alakasız şifre/ekmek esprisi) YASAK. Doğrulanmamış şeyi kesin gibi söyleme ("söylenti", "korku çıktı", "açıkladı" gibi doğru fiil seç).
Her video aynı formattadır: Cemil ile Rıza'nın sesli mesajlaşması. Ton **ironik, komik, viral**.
- 5–6 mesaj, toplam konuşma ~15–20 sn. Kısa, vurucu cümleler.
- İlk mesaj merak uyandıran kanca olsun. Bir mesajda "N lira koysaydın X TL olurdu" sonucu verilir ve o mesaja `card` eklenir.
  **N her videoda farklı olsun, hep 10.000 deme:** 15.000, 20.000, 30.000, 50.000, 75.000, 100.000, 250.000 gibi değişen yuvarlak tutarlar;
  `log.json`'daki son 4 videoda kullanılan tutarı tekrar etme ve `tutar` olarak kaydet. Karttaki `from` = N.
  X = N × (1 + yüzde/100), yuvarla, Türkçe binlik ayırıcıyla yaz (ör. 30.000 TL → %39 → 41.700 TL).
- **Son mesaj = doğrudan izleyiciye takip çağrısı** ("takip ettim bile" gibi karakterin kendi eylemi DEĞİL). Karakter kameraya/izleyiciye döner: işlemleri kaçırmamak için **biyodaki linkten kanala gelin ve sayfayı takip edin**. Sözü her videoda biraz değiştir ama bu üç öğe hep olsun (işlemleri kaçırma, biyodan kanala gel, sayfayı takip et). Ör: "[crying] Siz yapmayın! İşlemleri kaçırmamak için biyodan kanala gelin, sayfayı takip edin!" Süre ≤ ~6,5 sn.
- Hisseye kod ile hitap et ("LSCC hissesi"); şirket adını sadece Tesla gibi çok bilinenlerde kullan.
- **HER VİDEODA FARKLI SOHBET.** `log.json`'daki son kayıtların `senaryo` alanına bak; aynı espriyi/kurguyu tekrar etme,
  her seferinde yeni bir durum yaz. Bitince kullandığın kurguyu 3–5 kelimeyle `log.json`'a `senaryo` olarak kaydet.
- **Sohbet kalitesi (saçma/tekrarlı olmasın):**
  - "İki ekmek", "ben satınca roket olur" gibi espriler yasak/nadir: son 6 videoda geçtiyse kullanma; hiçbir kalıp art arda iki videoda tekrar etmesin.
  - Sohbet bir **durum** anlatsın: gerçek bir olay (hisse neden uçtu, haber/sektör), karakterlerin kişisel bağı (Rıza'nın maaşı, kaçırdığı fırsat,
    Cemil'in önceden uyarmış olması) ve sonunda beklenmedik bir dönüş. Mesajlar birbirine cevap versin, kopuk replikler olmasın.
  - Kanca (ilk mesaj): ilk 3 saniyede merak uyandıran net bir rakam/çelişki; kapanış ipucu vermesin, soruyu açık bıraksın.
  - Konuşma dilinde yaz, kısa cümleler; "gerçekten de", "bu bağlamda" gibi yapay/kitabi dolgu yok. Sesli okunduğunda doğal olmayan satırı at.
  - Her mesaj ya yeni bilgi ya yeni duygu/gerilim getirsin; sadece bir öncekini tekrar eden mesaj yazma. Esprinin hedefi tek kişi olsun (çoğunlukla Rıza), alay edilen kişiyi hep aynı yapma.
  - Rakam inandırıcı olsun; hisse hakkında yalnızca bulduğun gerçek bilgiyi kullan, uydurma.
- İroni kalıpları (her seferinde farklısını seç, zamanla yenilerini üret): Rıza tam yükselişten önce satmıştır; Rıza pişmanlıktan hesap makinesiyle kaybını hesaplar;
  Rıza alınca hisse düşer; annesi/kuzeni almıştır; haberi geç duymuştur; Cemil "tebrikler 👏" diye dalga geçer.
  Ek kurgu fikirleri: Rıza "garanti" diye başka hisse almıştır ve düşmüştür; Rıza hisseyi yanlış yazıp başka şirket almıştır;
  Rıza "yüzde yetmiş mi, yüzde yedi mi?" diye karıştırır; Rıza sabah uyuyakalmıştır; Rıza'nın babası "borsa kumar" demiştir;
  Cemil ekran görüntüsü atar, Rıza inanmaz; Rıza "ben uzun vadeciyim" der ama 1 saat sonra satmıştır.
  Viral ifadeler serpiştir (her videoda 2–3 tane, farklılarını seç): "abi bu ne ya", "sessiz sedasız", "kimse konuşmuyor ama",
  "ben zaten demiştim", "bu hafta kaçıran ağlıyor", "gözlerime inanamadım", "bu bir şaka mı", "tarih yazıldı", "yok artık",
  "kafayı yiyeceğim", "ekran görüntüsü aldım", "kimseye söyleme", "bunu kimse konuşmuyor", "sona kadar izle", "efsane",
  "uçtu gitti", "roket gibi", "trene binemedik", "kaçan balık büyük olur".
- `text` (ekranda görünen) rakamları sayıyla, emoji ile; `say` (seslendirilen) rakamları yazıyla
  ("yüzde otuz dokuz", "on üç bin dokuz yüz lira").
- **Duygu efektleri ŞART (gerçekçi dursun):** `say` metninde HER mesajda en az bir eleven_v3 ses etiketi kullan, cümlenin
  başına ya da ortasına koy. Örnekler: [laughs], [laughing hard], [giggles], [sighs], [groans], [angry], [frustrated],
  [annoyed], [sad], [crying], [shocked], [gasps], [excited], [whispers], [sarcastic], [nervous], [screaming].
  Duyguyu sahneye uydur: Rıza kaybını öğrenince [gasps]/[crying]/[groans], Cemil dalga geçerken [laughs]/[sarcastic],
  şaşkınlıkta [shocked], sinirde [angry]/[frustrated]. Ör: "[gasps] Ne?! [crying] Ben bunu neden kaçırdım ya..." 
- Kanca başlığı (`hook`): 2 satır, **her satır en fazla ~24 karakter (emoji dahil), yoksa ekranda kenarlardan taşar**, büyük harf vurgulu, merak uyandıran (ör. "HABER YOK, AÇIKLAMA YOK...\\nhisse UÇTU 🤡").

`work/spec.json` dosyasını şu şekilde yaz:
```json
{"contact":"Cemil","avatar_color":[240,120,60],
 "hook":"SATIR 1\nsatır 2 😳",
 "disclaimer":"Yaklaşık hesap, kur farkı hariç · Yatırım tavsiyesi değildir",
 "msgs":[
  {"side":"L","audio":"01.mp3","text":"...","say":"...","time":"13:02"},
  {"side":"R","audio":"02.mp3","text":"...","say":"...","time":"13:02"},
  {"side":"L","audio":"03.mp3","text":"...","say":"...","time":"13:03","card":{"ticker":"LSCC","pct":39,"from":30000}}
 ]}
```
`side`: L = Cemil, R = Rıza. `time` saatleri slot saatine yakın olsun.

## 3. Sesler
Her mesaj için ElevenLabs bağlayıcısı `creative_generate_speech` (flow oluştur: `creative_create_flow`, hepsine aynı `flow_id`;
`model_id: eleven_v3`, `generations_count: 1`, `prompt` = `say`, sese göre `voice_id`). Hepsini başlat, ~15 sn bekle,
sonra tek bir `creative_get_flow_run_status` çağrısıyla tüm `session_ids`'i sorgula; `media[].url` adreslerini
sırayla `curl -s -o work/NN.mp3` ile indir. Her dosyanın HTTP 200 ve > 2 KB olduğunu kontrol et.
Bir üretim başarısızsa o satırı bir kez yeniden üret; yine olmazsa dur ve hata bildir.

## 4. Video
`python3 chatvid.py work/spec.json videos/TARIH-SLOT-TICKER.mp4` (ör. `videos/2026-12-07-ogle-LSCC.mp4`).
Çıktı `OK ... ['video', 'audio']` ile bitmeli. Ayrıca `ffprobe` ile ses akışı olduğunu doğrula. Yoksa paylaşma.

## 5. Yayınla
1. Videoyu repoya ekle, `log.json`'a `{"date":"...","slot":"...","ticker":"...","pct":...,"donem":"gün/hafta/ay","tutar":30000,"isimler":["Kerem","Tuncay"],"sesler":["voice_id1","voice_id2"],"senaryo":"..."}` ekle, commit + push (main).
   Videoların 20'den fazlası varsa en eskilerini `git rm` ile sil.
2. Adres (jsDelivr, doğru video/mp4 türüyle sunar): `https://cdn.jsdelivr.net/gh/osmanxxe/nasdaqmete-video@main/videos/DOSYA.mp4`
   `curl -sI` ile `HTTP/2 200` ve `content-type: video/mp4` döndüğünü doğrula (push sonrası gecikebilir; 5 kez 30 sn arayla dene).
   Olmazsa yedek: `https://raw.githubusercontent.com/osmanxxe/nasdaqmete-video/main/videos/DOSYA.mp4`.
3. Buffer `create_post` Instagram: `schedulingType: automatic`, `mode: customScheduled`, `dueAt` slotun IG saati,
   `assets: [{"video":{"url":ADRES}}]`, `metadata.instagram: {"type":"reel","shouldShareToFeed":true}`.
   `text` = **uzun açıklama** (1200–1800 karakter): güçlü ilk cümle (kanca) → hissenin ne iş yaptığı → neden ve ne kadar
   yükseldiği (gerçek verilerle) → seçtiğin tutar örneği (yaklaşık, kur farkı hariç) → risk notu → "Her gün en çok yükselen hisseler için
   takip et, kanal linki biyoda 🔔" → 8–12 etiket (#borsa #nasdaq #hisse #TICKER #yatırım #amerikanborsası ...). Yatırım tavsiyesi değildir notu.
4. Gönderinin `status`'unun `scheduled` olduğunu kontrol et. (YouTube paylaşımı 10 Aralık 2026'da kullanıcı isteğiyle KAPATILDI; YouTube'a hiçbir şey gönderme.)

## 6. Rapor
Kısa özet: hisse, yüzde, video dosyası, gönderinin saati. Hata olduysa ne olduğunu ve hiçbir şeyin paylaşılmadığını yaz.

> GÖRSEL/VİDEO ADRESİ: jsDelivr 200 dönmezse (ör. 403; repo büyüdü) veya Buffer "could not be read" derse aynı dosya için `https://raw.githubusercontent.com/osmanxxe/nasdaqmete-video/<commit-sha>/<yol>` kullan.
