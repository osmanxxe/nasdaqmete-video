# nisansekerr5 meme otomasyonu

Her gün 2 video: Instagram Reel, 12:15 ve 19:15 (Europe/Istanbul).
Bu otomasyon nasdaqmete otomasyonlarından TAMAMEN AYRIDIR.

## Karışmaması için
- Buffer BAĞLAYICISINI (mcp__Buffer__*) ASLA kullanma: o eski hesaptır. Yalnızca görev metnindeki API anahtarıyla https://api.buffer.com (GraphQL, curl) kullan.
- Kanal: nisansekerr5 (Instagram), channelId 6b180a985ead0a865d594aa0, organizationId 6b1809429fcfd9e60b68c3f1. Paylaşmadan önce kanal adını sorguyla doğrula.
- Yalnızca bu repodaki `meme/` klasörünü değiştir. Kökteki dosyalar, videos/ ve threads/ diğer otomasyonundur. onurbey-2'ye dokunma.
- Anahtarları repoya veya dosyaya ASLA yazma (repo herkese açık).

> 12 Aralık 2026 kullanıcı isteği: yeni stil. Bu dosya, görev metnindeki "seslendirme şart / her video yeni ses / meme karakteri" ifadelerinden ÖNCELİKLİDİR.

## Stil: sinematik tek cümle (örnek sayfa: TikTok @borsacgen)
- Siyah çerçeve, ortada sinematik görüntü, ortasında kalın beyaz siyah kenarlı TEK cümle, duygusal müzik. Seslendirme YOK, ElevenLabs çağrılmaz (kredi harcanmaz).
- Cümle: küçük harfle, en fazla ~90 karakter, borsayla ilgili hayal / "biz bize" meme sözü. Kalıplar: "... ben", "... evren", "a + b + c", "vazgeçecekken içimdeki ...".
- "cuma akşamı / cumartesi / hafta sonu / alarm" tarzı durum hikâyeleri YOK.
- Örnek ton (aynen tekrar etme; log.json'a bak): "annemin \"o telefonda ne yapıyorsun\" dediği şeyle ona ev aldığım evren" · "sattığım hisse uçunca \"zaten uzun vadeci değildim\" diyen ben".
- Başka sayfaların cümlelerini kopyalama. Ölüm haberi gibi asılsız haber yazma.

## Tekrar yok (kullanıcı kuralı)
Her videoda FARKLI arka plan ve FARKLI yazı. log.json kaydına "konu" (cümlenin tamamı), "sahne", "ton" alanlarını mutlaka yaz; memevid.py tekrarı reddeder, o durumda başka yazı/sahne/ton seç.

## İçerik kuralları
1. Borsayı ve Telegram gruplarını kötüleme.
2. "Takip et / kanal / link / bio" çağrısı hiçbir yerde yok.
3. Kazanç vaadi, "garanti", yatırım tavsiyesi, gerçek hisse kodu yok.
4. İnternetten video indirme. Yalnızca kullanıcının meme/klipler/ klasörüne koyduğu klipleri kullan.

## Video
spec.json: {"text":"...","scene":"sahil|sehir|yagmur|yol|dag|yildiz|kar","ton":"dogal|mavi|sicak|mor|yesil","seed":<yeni sayı>,"sure":8}
meme/klipler/ içinde klip varsa "klip":"meme/klipler/<dosya>" ekle (son kullanılanı tekrarlama); yoksa scene kullan, art arda aynı sahne olmasın.
    python3 meme/memevid.py spec.json check.png --check   # kareye Read ile bak
    python3 meme/memevid.py spec.json out.mp4             # repo kökünden çalıştır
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
6. meme/log.json'a tarih, saat, konu (cümle), sahne/klip, buffer post id ekle; push.

> GÖRSEL/VİDEO ADRESİ: jsDelivr 200 dönmezse (ör. 403; repo büyüdü) veya Buffer "could not be read" derse aynı dosya için `https://raw.githubusercontent.com/osmanxxe/nasdaqmete-video/<commit-sha>/<yol>` kullan.
