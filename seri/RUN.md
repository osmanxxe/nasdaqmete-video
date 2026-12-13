# Mehmet serisi (nasdaqmete Instagram, hafta içi 19:00 Europe/Istanbul)

Kurgu karakter Mehmet: borç 500.000 TL, sanal kasa 25.000 TL, 30 gün. Her bölüm: önceki hamlenin GERÇEK sonucu (kâr da zarar da)
+ günün yükselenlerinden yeni hamle. Kök RUN.md, threads/ ve meme/ başka işlere aittir; onlara dokunma. `onurbey-2`'ye ASLA dokunma.

## Sabit kurallar
- Rakam, sonuç, fiyat uydurma ya da elle değiştirme: hepsi `gun.py`'den gelir. Zarar günü atlanmaz, saklanmaz.
- "Kanalda paylaşmıştık", "girenler kazandı" gibi ifadeler yazma. "Kurgu karakter · sanal para · yatırım tavsiyesi değildir" kalır.
- Video en fazla 35 sn, ses akışı şart. Kontrol başarısızsa paylaşma.

## Adımlar (repo kökünden)
1. `git pull`; `python3 seri/gun.py veri`. Çıktı `ATLA:` ile başlıyorsa dur ve sadece onu raporla (arama yok). `HATA:` ise sorun olarak ele al.
2. Buffer `list_posts` (kanal `6b1496888541f09ecb5daea3`, org `6b1494829a5817de0a00fe97`): bugün 18:45-19:15 arasında scheduled/sent gönderi varsa dur.
3. Ses: ElevenLabs `creative_generate_speech`, `voice_id: djCrLiIhRk9t9j1Zxmy4` (Semih Bal), `model_id: eleven_v3`, `generations_count: 1`,
   `prompt` = `SES METNI` aynen (seri/work/day.json -> prompt). Bir kez üret. ~20 sn sonra `creative_get_flow_run_status`;
   `media[].url` -> `curl -s -o seri/work/vo.mp3`. Dönen kelime zamanlarını `seri/work/words.json` olarak
   `[["kelime",başlangıç,bitiş],...]` biçiminde yaz (yoksa bu dosyayı hiç yazma).
4. `python3 seri/gun.py video` (yaklaşık 2-4 dk; komuta 600000 ms süre ver). Son satır `OK seri/videos/...mp4 N sn` olmalı.
5. O videoyu `git add`, commit, push (main). Adres: `https://raw.githubusercontent.com/osmanxxe/nasdaqmete-video/<commit-sha>/seri/videos/DOSYA.mp4`
   (`curl -sI` 200 olmalı).
6. Buffer: varlığı `upload_asset` ile yükle (ya da araç URL kabul ediyorsa URL ver), `create_post`: Instagram, `schedulingType: automatic`,
   `mode: customScheduled`, `dueAt` bugün `19:00:00+03:00` (saat geçtiyse şimdiden 5 dk sonrası),
   `metadata.instagram: {"type":"reel","shouldShareToFeed":true}`, `text` = `seri/work/caption.txt` aynen.
7. Gönderi `scheduled` olduktan SONRA: `python3 seri/gun.py kaydet`; `git add seri/state.json`, commit, push.
8. Rapor (en fazla 5 satır): gün, dünkü sonuç, kasa, yeni hamle, saat; ayrıca kullanıcının kanala yapıştırabileceği tek satır:
   `Mehmet hamlesi (sanal): TICKER, saat HH:MM fiyatı $X. Yatırım tavsiyesi değildir.`
