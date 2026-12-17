# Olası Sorular ve Cevaplar

## Prompt mühendisliği

### 1. Üç teknik arasındaki temel fark nedir?

Zero-shot yalnızca görevi verir. Few-shot görevden önce iki girdi-çıktı örneği gösterir.
Role-based modele bir uzman rolü ve öğretim talimatları verir. Kodumuzda prompt'un geri
kalanı üç teknikte birebir aynıdır.

### 2. Karşılaştırmanın adil olmasını nasıl sağladınız?

Model, konu, görev, zorluk, dil, çıktı biçimi ve üretim ayarları aynıdır. Yalnızca
prompt'un başlangıcı değişir. Otomatik testler, few-shot ve role-based prompt'ların
zero-shot prompt'uyla aynı şekilde bittiğini doğrular.

### 3. Neden iki örnek kullandınız?

Yapıyı göstermek için birden fazla örnek istedik, ama prompt'u da uzatmak istemedik. Daha
fazla örnek daha çok token harcar ve modelin örnekleri fazla taklit etmesine yol açabilir.
Farklı örnek sayılarını deneysel olarak karşılaştırmadık.

### 4. Hangi teknik en iyisi?

Bunu söyleyemeyiz. Tek bir keşif deneyi yaptık. Sonuç göreve, konuya, modele ve örneklere
göre değişebilir. Güvenilir bir sonuç için çok sayıda tekrar ve birden fazla
değerlendirici gerekir.

### 5. Few-shot neden en kısa yanıtı verdi?

Olası bir neden, modelin kısa örneklerimizin uzunluğunu ve tarzını izlemesidir. Bunu ayrı
bir deneyle doğrulamadık, yani bu bir yorumdur.

### 6. Neden chain-of-thought gibi başka teknikler yok?

Proje kapsamını üç teknikle sınırladık. Teknik bölümü ayrı tutulduğu için yeni bir teknik
`prompts.py` dosyasına eklenebilir. Bunu gelecek çalışma olarak planladık.

### 7. Öğrenci metnindeki zararlı talimatlara karşı ne yaptınız?

Öğrenci metnini `<study_material>` gibi etiketlerin içine koyuyoruz ve modele içindeki
talimatları uygulamamasını söylüyoruz. Metin bu etiketleri içerirse etkisiz hale
getiriyoruz. Bu, prompt injection riskini azaltır ama tamamen yok etmez.

## Gemini entegrasyonu

### 8. Hangi modeli neden seçtiniz?

`gemini-3.5-flash-lite` kullanıyoruz. Seçtiğimizde API anahtarımızla erişilebilen, kararlı
ve düşük maliyetli bir modeldi. Model, `.env` dosyasındaki `GEMINI_MODEL` ile
değiştirilebilir.

### 9. API anahtarını nasıl koruyorsunuz?

Anahtar yalnızca `.env` dosyasında bulunur. Bu dosya `.gitignore` listesindedir ve teslim
paketinde yoktur. Uygulama anahtarı ekranda, kayıtlarda veya raporlarda göstermez.

### 10. API hatalarında ne oluyor?

Geçersiz anahtar, olmayan model, kota, zaman aşımı ve ağ hataları için anlaşılır mesajlar
gösteriyoruz. Hata kodu terminale yazılır. Otomatik tekrar deneme yoktur, kullanıcı
isterse yeniden dener.

### 11. Aynı isteğin yanlışlıkla iki kez gönderilmesini nasıl önlediniz?

Streamlit her etkileşimde sayfayı yeniden çalıştırır. Bu yüzden sonuçları `session_state`
içinde tutuyoruz ve isteği yalnızca düğmeye basılınca gönderiyoruz. İstek sırasında düğme
devre dışıdır.

### 12. Temperature gibi ayarları neden değiştirmediniz?

Üç teknik için de Gemini'nin varsayılan ayarlarını kullandık. Koşullar eşit kaldı. Ancak
varsayılan ayarlarda yanıtlar her istekte değişebilir, bu da bir sınırlamadır.

## Uygulama

### 13. Quiz puanını Gemini mi hesaplıyor?

Hayır. Puanı `quiz_service.py` içinde Python hesaplar. Gemini yalnızca soruları üretir ve
istenirse yazılı geri bildirim verir.

### 14. Gemini hatalı bir quiz üretirse ne olur?

JSON yapısını, soru sayısını, dört farklı seçeneği, doğru cevap numarasını ve boş alanları
kontrol ediyoruz. Hatalı quiz reddedilir ve eksikler uydurulmaz. Ancak **bilgi hatalarını**
otomatik olarak tespit edemeyiz.

### 15. PDF'ler nasıl işleniyor?

`pypdf` ile metin çıkarıyoruz. OCR olmadığı için taranmış PDF'ler desteklenmez. Metin
bulunamayan sayfaların numaraları kullanıcıya gösterilir. Sınır 5 MB ve 100 sayfadır.

### 16. Neden Streamlit kullandınız?

Yalnızca Python ile hızlıca arayüz geliştirmemizi sağladı. Böylece zamanımızı prompt
mühendisliğine ayırdık. Streamlit ayrıca sayfaları otomatik test etmek için bir araç sunar.

### 17. Kullanıcı verileri saklanıyor mu?

Uygulamanın veritabanı yoktur ve sonuçlar sekme yenilenince silinir. Ancak girilen metin
Google Gemini'ye gönderilir. Bu yüzden gizli belgeler kullanılmamalıdır.

## Test ve deney

### 18. Projeyi nasıl test ettiniz?

88 otomatik testimiz var ve son çalıştırmada hepsi geçti. Bu testler Gemini yerine sahte
(mock) yanıtlar kullanır. Ana özellikleri ayrıca gerçek Gemini istekleriyle ve tarayıcıda
kontrol ettik.

### 19. Neden otomatik testlerde gerçek API kullanmadınız?

Gerçek yanıtlar değişkendir, kota harcar ve internet gerektirir. Mock testler hızlı ve
tekrarlanabilirdir. Ancak Gemini'nin yanıt kalitesini ölçmezler.

### 20. Neyi gerçek API ile test etmediniz?

10 ve 15 soruluk quizleri ve Lab'da özet, quiz ve geri bildirim görevlerinin
karşılaştırmasını yalnızca mock yanıtlarla test ettik.

### 21. Yanıt süresi neyi ölçüyor?

`time.perf_counter` ile isteğin tamamını ölçüyoruz. Buna ağ ve sunucu süresi de dahildir.
Bu yüzden süre farkı yalnızca teknikten kaynaklanmayabilir.

### 22. Kullanıcı puanlarınızın sonucu nedir?

Uygulamada 1-5 arası puanlama var, ancak bu deney için puan toplamadık. Bu nedenle raporda
puan sonucu yoktur. Puanlar zaten kişisel görüşü gösterir, doğruluğu ölçmez.

### 23. Deneyi nasıl geliştirirdiniz?

Çok sayıda konu, her teknik için birden fazla tekrar ve rastgele sıra kullanırdık.
Öğrenciler tekniği bilmeden puan verirdi. Ardından sonuçları istatistiksel olarak analiz
ederdik.

### 24. Geliştirme sırasında hangi sorunla karşılaştınız?

Gemini, Türkçe yanıtlarda bazen başlıkları İngilizce bıraktı. Modelden çeviri istemek
güvenilir olmadı. Türkçe başlıkları doğrudan prompt'a yazdık. Sonraki gerçek özet ve geri
bildirim isteklerinde başlıklar doğru geldi.
