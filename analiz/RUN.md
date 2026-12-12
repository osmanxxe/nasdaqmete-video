# Analiz akışı (yalnızca nasdaqmete: Instagram + Threads)

Kısa çalış, soru sorma, arama yapma, ElevenLabs kredisi harcama, hiçbir şey paylaşma/silme.

1. Buffer `list_posts`: organizationId 6b1494829a5817de0a00fe97, status [sent, error], includeMetrics true, first 100,
   sort dueAt desc. Çıktı dosyaya kaydedilirse o dosyayı, kaydedilmezse JSON'u /tmp/posts.json'a yaz.
2. `python3 analiz/analiz.py <dosya>` → analiz/rapor.md.
3. Teşhis (rapor + log.json + threads/log.json):
   - İzlenme düşük ve ort. izlenme < 5 sn → açılış sorunu (ilk mesaj, ilk 3 sn).
   - Ort. izlenme iyi ama paylaşım/yorum yok → içerik/soru sorunu.
   - İzlenme var, etkileşim yok ve sürekli düşüyor → tekrar/sıklık sorunu (sıklığı DEĞİŞTİRME, raporda öner).
4. Her kanalda aynı anda TEK deney. Deneyi ancak başladıktan sonra en az 4 ölçülmüş gönderi varsa değerlendir:
   medyan izlenme veya ort. sn belirgin arttıysa kural olarak tut, yoksa kaldır ve sıradaki fikri dene.
Yeni deney seçerken analiz/cozum.md tablosunu kullan.
5. Yalnızca analiz/ig.md ve analiz/threads.md'yi güncelle (her biri en fazla 10 satır).
   Kullanıcının sabit kurallarını (sohbet formatı, ≤35 sn, son mesajdaki çağrı, kredi sınırı, paylaşım saatleri
   ve sayısı, hisse seçimi, risk notu, uydurmama) ve RUN.md dosyalarını DEĞİŞTİRME.
6. analiz/ klasörünü commit + push (main).
7. Rapor: en fazla 5 satır Türkçe (sorun, kanıt, yapılan değişiklik, güven düzeyi).
