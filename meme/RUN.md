# nisansekerr5 meme otomasyonu

Her gün 2 video: Instagram Reel, 12:15 ve 19:15 (Europe/Istanbul).
Bu otomasyon nasdaqmete otomasyonlarından TAMAMEN AYRIDIR.

## Karışmaması için
- Buffer BAĞLAYICISINI (mcp__Buffer__*) ASLA kullanma: o eski hesaptır. Yalnızca görev metnindeki API anahtarıyla https://api.buffer.com (GraphQL, curl) kullan.
- Kanal: nisansekerr5 (Instagram), channelId 6b180a985ead0a865d594aa0, organizationId 6b1809429fcfd9e60b68c3f1. Paylaşmadan önce kanal adını sorguyla doğrula.
- Yalnızca bu repodaki `meme/` klasörünü değiştir. Kökteki dosyalar, videos/ ve threads/ diğer otomasyonundur. onurbey-2'ye dokunma.
- Anahtarları repoya veya dosyaya ASLA yazma (repo herkese açık).

## İçerik kuralları (kullanıcının önceliği)
1. Borsayı kötüleme. Telegram/gruplarla dalga geçme, dolandırıcılık çağrışımı yok.
2. "Takip et", "kanal", "link", "bio" çağrısı YOK: ne videoda, ne seste, ne açıklamada.
3. Kazanç vaadi, "garanti", yatırım tavsiyesi, gerçek hisse kodu yok.
4. Meme tarzı: POV / durum esprisi, yatırımcının tatlı halleri. Espriyle biter, mantıklı olsun.
5. Her video yeni bir espri (log.json'a bak). Aynı ana karakter. Hedef 10-15 sn, asla 35'i geçme.
6. Başkasının videosunu/film/maç klibini indirme veya kullanma.
7. Her videoda seslendirme şart. Art arda aynı sesi kullanma.

## Ses (ElevenLabs bağlayıcısı, model eleven_v3, generations_count 1)
Havuz: lxZLq5dcyw12UangGJgN (Cavit), 7VqWGAWwo2HMrylfKrcm (Fatih), IuRRIAcbQK5AQk1XevPj (Doga),
c9eIhSvMHBxtYhLX4oBt (Orcun), djCrLiIhRk9t9j1Zxmy4 (Semih, seyrek).
Sahne başına bir üretim (2-3 sahne, kısa cümleler). Duygu etiketi kullanılabilir.
creative_get_flow_run_status ile mp3 adresini ve kelime zamanlarını al, curl ile indir.
Üretimi asla ikinci kez tetikleme (kredi harcar).
KREDİ SINIRI (4 Ocak 2027'ye kadar): bir videodaki tüm ses metinlerinin toplamı (etiketler dahil) en fazla 100 karakter, 2 sahne.

## Video
spec.json (geçici klasörde, mp3'lerle birlikte):
{"bpm":112,"scenes":[{"head":["POV: ...","..."],"bg":[40,54,100],"mood":"sleep",
 "prop":{"type":"clock","text":"09:59","good":true},"voice":"1.mp3",
 "words":[["Ama",0.14],["seans",0.24]],"hits":[1.8]}]}
mood: happy, sleep, tired, shock, cool, cry. prop: clock(text,good), panel(title,text,good), chart, chat(messages), veya boş.
Gerekirse memevid.py'ye yeni görsel öğe eklenebilir.
    python3 meme/memevid.py spec.json check.png --check   # kareye Read ile bak
    python3 meme/memevid.py spec.json out.mp4
ffprobe ile video VE ses akışını doğrula. Ses eksikse paylaşma.

## Paylaşım
1. Önce Buffer'da bugünün gönderilerini sorgula (posts, bu organizationId). O saat doluysa o videoyu ÜRETME.
2. Videoyu meme/videos/<tarih>-<saat>-<konu>.mp4 olarak commit + push (main).
3. Adres: https://cdn.jsdelivr.net/gh/osmanxxe/nasdaqmete-video@<commit-sha>/meme/videos/<dosya> (200 döndüğünü kontrol et).
4. createPost: {channelId, schedulingType: automatic, mode: customScheduled, dueAt: "YYYY-MM-DDTHH:MM:00+03:00",
   needsApproval: false, text, assets: [{video:{url}}],
   metadata:{instagram:{type: reel, shouldShareToFeed: true, isAiGenerated: true}}}
   Saat geçmişse ve 3 saatten az gecikme varsa 10 dakika sonrasına planla; daha fazlaysa atla.
5. Açıklama: 1-2 kısa komik satır + 5-8 hashtag. Çağrı yok.
6. meme/log.json'a tarih, saat, konu, ses, buffer post id ekle; push.
