# StudyAI Canlı Demo Rehberi (5-7 dakika)

## Sunumdan önce

1. İnternet bağlantısını ve `.env` dosyasında API anahtarının bulunduğunu kontrol edin.
   **Bu dosyayı sunum sırasında açmayın.**
2. Proje klasöründe PowerShell açıp uygulamayı başlatın:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

3. Tarayıcıda http://localhost:8501 adresini açın.
4. Home sayfasında **Test AI Connection** düğmesine basın. Sol tarafta "Connected"
   yazmalı.
5. Yedek olarak `docs/evidence` ve `docs/screenshots` klasörlerini açık tutun.

Demo toplam **7 Gemini isteği** kullanır (bağlantı testi hariç). Kotanız azsa provayı bir
kez yapın. Kaydedilen denemelerde bir istek yaklaşık 2-7 saniye sürdü.

## Demo akışı

### 1. Home (30 saniye)

- Dört özellik kartını ve üç tekniğin kısa açıklamasını gösterin.
- **Söyleyin:** "StudyAI hem bir çalışma asistanı hem de prompt tekniklerini
  karşılaştırdığımız bir laboratuvar."

### 2. Topic Explanation (1 dakika, 1 istek)

- Konu: `Yerçekimi`
- Ayarlar: Beginner, Turkish, Few-shot
- **Generate Explanation** düğmesine basın.
- **View Generated Prompt** bölümünü açıp gönderilen prompt'u gösterin.

### 3. Smart Summarizer (1 dakika, 1 istek)

- **Enter text** seçin ve şu notu yapıştırın:

  > Mitoz, bir hücrenin bölünerek iki özdeş hücre oluşturmasıdır. Bölünmeden önce DNA
  > kendini eşler. Mitoz büyümeyi ve yaraların onarılmasını sağlar. Profaz, metafaz,
  > anafaz ve telofaz evrelerinden oluşur.

- Ayarlar: Short, Beginner, Turkish, Zero-shot
- Başlıkların Türkçe geldiğini gösterin. PDF ve TXT yüklenebildiğini belirtin.

### 4. Quiz Generator ve geri bildirim (1,5 dakika, 2 istek)

- Konu: `Fotosentez`
- Ayarlar: 3 soru, Beginner, Turkish, Few-shot
- **Generate Quiz** düğmesine basın. Doğru cevapların henüz görünmediğini belirtin.
- Bir soruyu **bilerek yanlış** cevaplayın ve **Submit Quiz** düğmesine basın.
- Puanı ve açıklamaları gösterin.
- **Generate AI Feedback** düğmesine basın. Geri bildirimin yanlış cevaba göre
  hazırlandığını gösterin.
- **Söyleyin:** "Puanı Gemini değil, Python hesaplıyor. Gemini yalnızca yorum yapıyor."

### 5. Prompt Engineering Lab (2 dakika, 3 istek)

- Konu: `Binary Search Algorithm`
- Ayarlar: Topic Explanation, Beginner, English
- Önce **Preview a prompt** sekmesinde üç tekniği sırayla seçin:
  - Zero-shot: yalnızca görev var.
  - Few-shot: görevden önce iki örnek var.
  - Role-based: görevden önce öğretmen rolü var.
- **Compare techniques** sekmesinde **Compare All Three Techniques** düğmesine basın.
- Beklerken açıklayın: "Model, konu, zorluk, dil ve çıktı biçimi aynı. Yalnızca prompt'un
  başlangıcı değişiyor."
- Yanıtları, tabloyu ve grafikleri gösterin. İsterseniz bir yanıta puan verin.

## Sonuçları nasıl açıklamalısınız?

Canlı sonuçlar kayıtlı sonuçlardan farklı olabilir, bu normaldir. Kayıtlı deneyimiz:

| Teknik | Süre | Prompt kelime | Yanıt kelime |
| --- | --- | --- | --- |
| Zero-shot | 7,03 sn | 108 | 315 |
| Few-shot | 7,05 sn | 322 | 173 |
| Role-based | 6,30 sn | 141 | 358 |

- **Söyleyebilirsiniz:** "Bu denemede few-shot en uzun prompt'a, ama en kısa yanıta
  sahipti. Model kısa örneklerimizin tarzını izlemiş olabilir."
- **Söylemeyin:** "Role-based en iyi tekniktir" veya "En hızlı olan en iyisidir." Tek bir
  deneme bunu kanıtlamaz.
- Puanlar kullanıcının kişisel görüşüdür, yapay zekânın doğruluğunu ölçmez.

## Gemini yanıt vermezse

1. Ekrandaki hata mesajını okuyun. Bir dakika bekleyip **bir kez** tekrar deneyin.
2. Lab'da yalnızca bir teknik başarısız olursa **Retry** düğmesini kullanın. Diğer
   sonuçlar korunur.
3. Kota hatası varsa tekrar tekrar denemeyin, kayıtlı sonuçlara geçin.
4. İnternet gerektirmeyen bölümleri gösterin: **Preview a prompt** ve dosya yükleyip
   **Preview Extracted Text**.

### Kayıtlı gerçek sonuçları kullanma

| Dosya | İçerik |
| --- | --- |
| `docs/evidence/comparison_binary_search.md` | Üç tekniğin gerçek prompt'ları, yanıtları ve ölçümleri |
| `docs/evidence/other_real_responses.md` | Gerçek özet, quiz ve geri bildirim yanıtları |
| `docs/screenshots/` | Bu kayıtlı yanıtlarla alınmış ekran görüntüleri |

**Açıkça belirtin:** "Bunlar daha önce Gemini'den alınmış ve kaydedilmiş gerçek yanıtlar,
şu anda canlı üretilmiyor."

## Süre azsa

Smart Summarizer bölümünü atlayın. Demo 5 dakikaya yaklaşır ve en önemli bölüm olan Lab'a
zaman kalır.
