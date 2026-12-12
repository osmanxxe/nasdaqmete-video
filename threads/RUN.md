# nasdaqmete Threads akışı (her slotta bir gönderi)

> ANALİZ: İşe başlamadan `analiz/threads.md` dosyasını oku ve aktif deneyi uygula. Sabit kurallarla (format, süre, kredi, çağrı, risk notu) çelişirse sabit kural geçerli.

Kısa çalış: ara açıklama yazma, rapor ≤5 satır, en fazla 1 web araması. Bir adım başarısız olursa görev metnindeki
"önce kendin çöz" kuralı geçerli. Soru sorma. `onurbey-2` reposuna ASLA dokunma.

> ÖNCELİK: Görev metnindeki "hisse seçimi en az %50" ifadesi yalnızca ilk denemedir. %50 uygun hisse vermezse
> aşağıdaki 1. bölümdeki kademeli eşik (%30 → %20 → tekrar) GEÇERLİDİR; "%50 yok" gerekçesiyle slot atlanmaz.

## Slotlar (Europe/Istanbul) ve format
Görev metni `SLOT=13|15|18|19|2130|23` der. Gönderi saati = slot saati (13:00, 15:00, 18:00, 19:00, 21:30, 23:00); görev ~25 dk önce çalışır.
- 13 → FORMAT B (tutar), 15 → FORMAT A (haber), 18 → FORMAT B, 19 → FORMAT A, 2130 → FORMAT A, 23 → FORMAT B.
- Buffer org `6b1494829a5817de0a00fe97`, Threads kanalı `6b17ce4f5ead0a865d5663c8`.

## 0. Çift paylaşım kontrolü
Buffer `list_posts` (channelIds=[Threads kanalı], status scheduled+sent): slot saatinin ±15 dk içinde zaten gönderi varsa atla, "zaten planlı" de.

## 1. Hisse seç (en az %50)
`python3 threads/pick.py --min 50 --dislari <bugünkü threads log kayıtlarındaki tickerlar>`
- Liste boşsa (13:00/15:00/18:00 slotlarında ABD borsası daha açılmadan çalışıldığı için sık olur) ASLA boş geçme:
  `python3 threads/pick.py --min 50 --hafta --dislari <aynı dışlananlar>` ile 5 işlem günlük %50+ yükselenleri al
  ve kartı `tcard.py ... --hafta` ile üret (etiket "Son 5 gün"). Önce son 8 kayıt kuralını uygula; o da boş kalırsa
  tekrar serbest, yani bugün kullanılmamış en yüksek yüzdeli hisseyi seç. Gönderi YALNIZCA her iki liste de boşsa atlanır.
- Hafta sonu da aynı: önce `pick.py --hafta`, web araması gerekmez.
- Aynı gün aynı ticker'ı tekrar etme; aday azsa aynı hisse FARKLI formatta kullanılabilir. `threads/log.json`'daki son 8 kayıtta
  geçen ticker'ı (başka güne ait) tekrar seçme, sadece başka aday yoksa serbest.
- ATLAMA YASAK (slot boş geçmesin): %50 listeleri (gün + hafta) boşsa eşiği kademeli düşür:
  `pick.py --min 30 [--hafta] --dislari ...`, sonra `--min 20 [--hafta]`. Yine boşsa bugün kullanılan en yüksek yüzdeli hisseyi
  FARKLI bir açıyla (yeni haber/gün içi gelişme, farklı format) tekrar kullan. Gönderi ancak hiçbir veri alınamıyorsa atlanır.
  %50 altı hissede metne "bugün yükseldi" ifadesini koru ama risk notu ekle; %50 altında "tek günde uçtu" gibi abartılı kancalar kullanma.
- Çeşitlilik: log.json'da son 2 günde 2 veya daha fazla geçen ticker'ı (ör. XTND, MOD) yalnızca başka hiçbir aday yoksa seç.
- Bu çalışmada eşik düşürüldüyse raporda yaz ("eşik %30'a indi"); arama yapma.
- Büyük şirketler (pick.py zaten eler) ve 0,10 $ altı hisseler yok.
- Neden yükseldiğini 1 web aramasıyla bul ve gerekçeyi YALNIZCA aramada gördüğün, tarihi bugüne/dünkü seansa uyan bir kaynaktan yaz;
  tek kaynakta bulamadığın veya çelişen gerekçeyi yazma.
  Bulamazsan "belirgin bir haber yokken" de, uydurma. Yeni halka arz / SPAC / çok düşük hacimli ise
  metne tek cümle risk notu ekle ("yeni halka açık, hacmi düşük, sert dalgalanır").

## 2. Görsel (gerçek veriden)
- FORMAT A: `python3 threads/tcard.py TICKER threads/img/TARIH-SLOT-TICKER.png`
- FORMAT B: aynı komut + `--tutar TUTAR` (TUTAR rastgele: 100000, 150000, 200000, 300000, 400000, 500000; asla 100.000'in altı; son 4 kayıttaki tutarı tekrar etme).
- Çıktının son satırı `OK TICKER PCT PRICE TARIH ETIKET SON_TL=... AD`. Yüzde, etiket (Bugün/Dün/gün adı/Bu hafta) ve SON_TL'yi metinde AYNEN bu satırdan kullan.
- Gerçek olmayan portföy/hesap bakiyesi/kâr ekran görüntüsü ÜRETME. Sadece bu kart.

## 3. Metin (Türkçe, kısa, vurucu; sohbet tonu; emoji az)
Thread'in 1. parçası (görselli) ve 2. parçası:
- FORMAT A: `ETIKET TICKER hissesi %PCT yükseldi. <neden, 1 cümle>. Kanalda her gün bu tarz hareketleri konuşuyoruz. 🚀`
  Örn. 2. satır: risk notu gerekiyorsa. Sonda: `Yatırım tavsiyesi değildir.`
  "Kanalda paylaşmıştık / girenler değerlendirdi" gibi ifadeleri ASLA yazma (doğrulanamaz).
- FORMAT B: `ETIKET TICKER %PCT yükseldi. Bir önceki kapanışta TUTAR TL'lik alsaydın, SON_TL TL'n olurdu 😳\n(yaklaşık hesap, kur farkı hariç, yatırım tavsiyesi değildir)`; ardından 1 cümle neden.
  Sayılar Türkçe: 100.000 TL, 580.900 TL.
- 2. parça HER ZAMAN: `Kanal link bioda :))`
- Viral ton: "kimse konuşmuyor", "tek günde", "bunu kaçıran ağlıyor" gibi ifadelerden her seferinde farklı birini serpiştir; aynı kalıbı üst üste tekrarlama.

## Viral kuralları (yukarıda çelişen bir şey varsa BUNLAR geçerli)
- İlk satır tek başına kanca: ≤ 60 karakter, merak uyandırsın (ör. "Bunu bugün kaç kişi gördü? 👀"), her seferinde farklı. Veri 2. satırdan başlar.
- 1. parça kısa olsun (en fazla 5 kısa satır, boş satırlarla). "Yatırım tavsiyesi değildir" ve gerekiyorsa risk notu kalır.
- 1. parçanın sonunda cevap yazdıracak GERÇEK bir soru (ör. "Sen girer miydin, uzak mı dururdun?"), her seferinde farklı.
- "Kanalda her gün bu tarz hareketleri konuşuyoruz" cümlesini 1. parçadan ÇIKAR (aşağıdaki FORMAT A şablonunda geçse de);
  kanala çağrı yalnızca 2. parçada: `Kanal link bioda :))`
- Konu etiketi her gönderide: `metadata.threads.topic: "Borsa"`. Metne # etiketi ekleme.

## HİKÂYE ANLATIMI (kullanıcı isteği, 12 Aralık 2026; aşağıdaki metin şablonlarından ve satır sınırlarından ÖNCELİKLİ)
Izlenme düşük: her gönderi haber satırı değil, küçük bir hikâye olsun. Thread 3-4 parça, her parça 500 karakterden kısa:
1. (görselli) Kanca: ilk satır ≤60 karakter, hisse kodu + yüzde, merak boşluğu ("ortada açıklama yok" gibi). 2-3 kısa satır sahne, sonu 👇.
2. Gelişme: ne oldu, neden konuşuluyor (yalnızca kaynakta görülen bilgi).
3. Dönüm noktası / risk + rakamlar (FORMAT B'de TL hesabı burada) + gerçek bir soru + "Yatırım tavsiyesi değildir."
4. `Kanal link bioda :))`
Uydurma kişi, "ben aldım/kazandım", takipçi hikâyesi veya kaynakta olmayan olay YAZMA. Her gönderide farklı hikâye kalıbı.
`metadata.threads.thread` bu parçaların tamamını içerir; `text` = 1. parça.

## 4. Yayınla
1. PNG'yi `threads/img/` altına koy, `threads/log.json`'a `{"date","slot","format","ticker","pct","tutar"}` ekle, commit + push (main). `threads/img`'de 40'tan fazla PNG varsa en eskileri `git rm`.
2. Adres: `https://cdn.jsdelivr.net/gh/osmanxxe/nasdaqmete-video@main/threads/img/DOSYA.png` — `curl -sI` ile `HTTP/2 200` ve `content-type: image/png` doğrula (5 kez 30 sn arayla dene).
3. Buffer `create_post`: channelId Threads, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` slot saati (+03:00),
   `text` = 1. parça metni, `assets: [{"image":{"url":ADRES,"metadata":{"altText":"TICKER hissesi grafiği"}}}]`,
   `metadata.threads: {"type":"post","thread":[{"text":<1. parça>,"assets":[{"image":{"url":ADRES,"metadata":{"altText":"TICKER hissesi grafiği"}}}]},{"text":"Kanal link bioda :))"}]}`.
4. `get_post` ile `status: scheduled` olduğunu doğrula.

## 5. Rapor
Hisse, yüzde, format, tutar, saat. Hata varsa ne olduğu, ne denendiği ve neyin paylaşılmadığı.

> GÖRSEL/VİDEO ADRESİ: jsDelivr 200 dönmezse (ör. 403; repo büyüdü) veya Buffer "could not be read" derse aynı dosya için `https://raw.githubusercontent.com/osmanxxe/nasdaqmete-video/<commit-sha>/<yol>` kullan.
