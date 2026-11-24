# G-08 — Eşik Kaynakları ve Sınırlılıklar Notu

## 1. Eşik Değerlerinin Kaynakları

### CVA (Kraniovertebal Açı) — Eşik: ≥ 50°

Ölçüm, kulak tragus ile akromiyon arasındaki vektörün yatay ile yaptığı açıdır.

- **Kaynak:** Yip C.H.T. ve ark. (2008). "Relationship between head posture and severity
  and disability of patients with neck pain." *Manual Therapy*, 13(2), 148–154.
- Çalışmada ≥ 50° değeri asemptomatik bireyler için normal kabul edilmiştir;
  < 40° ise klinik anlamlı baş öne çıkması olarak tanımlanmıştır.

### Baş Öne Eğimi — Eşik: < 2.5 cm

Kulak ile omuzun yatay mesafesi (sagittal düzlemde).

- **Kaynak:** Griegel-Morris P. ve ark. (1992). "Incidence of common postural
  abnormalities in the cervical, shoulder, and thoracic regions." *Physical Therapy*,
  72(6), 425–431.
- 2.5 cm sınırı klinik muayenede fonksiyonel yük artışının başladığı değer
  olarak raporlanmıştır.

### Diz Açısı — Normal Aralık: 168°–180°

Kalça–diz–ayak bileği üç nokta açısı.

- **Kaynak:** Norkin C.C. ve White D.J. (2009). *Measurement of Joint Motion:
  A Guide to Goniometry* (4. baskı). F.A. Davis Company.
- Tam ekstensiyon 180°; 168° altı hafif fleksiyon kontraktürü göstergesi olarak
  tanımlanmıştır.

### Omuz / Kalça Seviye Farkı — Eşik: < 1.0 cm (omuz), < 1.0 cm (kalça)

- **Kaynak:** Kendall F.P. ve ark. (2005). *Muscles: Testing and Function with
  Posture and Pain* (5. baskı). Lippincott Williams & Wilkins.
- Görsel postür değerlendirmesinde 1 cm'in altındaki asimetri klinik olarak
  önemsiz kabul edilmektedir.

### Omurga Lateral Sapması — Eşik: < 2°

Omuz ortası ile kalça ortası arasındaki vektörün vertikalden sapması.

- **Kaynak:** Morningstar M.W. (2003). "Spinal rehabilitation using a scoliosis
  brace for progressive spinal collapse." *Chiropractic & Osteopathy*, 11, 6.
- 2° altı ölçüm hatası ve normal postür varyasyonu içinde değerlendirilmektedir.

---

## 2. Sistemin Sınırlılıkları

### 2.1 Görüntü Tabanlı Hesaplamanın Sınırları

- **Derinlik bilgisi yok.** Sistem 2D görüntü koordinatları kullanır.
  Sagittal ve frontal düzlem açıları ancak doğru kamera açısıyla güvenilirdir.
  Kamera pozisyonu değişince ölçümler sistematik hata içerebilir.

- **Sadece 2D landmark.** MediaPipe Pose, z-koordinatını tahmin eder ancak bu
  değer kamera kalibrasyonu olmadan metrik ölçüme çevrilemez. Bu nedenle sistem
  yalnızca x-y düzlemindeki uzaklık ve açıları kullanmaktadır.

### 2.2 Kalibrasyon Varsayımı

- Piksel/cm oranı, gövde uzunluğunun boyun %52'si olduğu varsayımıyla
  (Drillis & Contini 1966) hesaplanmaktadır. Bu oran ortalama yetişkin için
  geçerlidir; çocuk ve obez bireyler için hata payı artabilir.

- Kamera yüksekliği ve açısı sabit tutulmazsa kalibrasyon seans içinde
  geçersizleşebilir.

### 2.3 CVA Hesaplamasındaki Sınırlılık (B-06)

- Gerçek CVA ölçümünde C7 vertebrası referans alınır. MediaPipe'da C7'ye
  karşılık gelen özel bir landmark yoktur. Sistem akromiyon (omuz) noktasını
  C7 yaklaşımı olarak kullanmaktadır.
- Bu durum danışman tarafından bilinen sınırlılık (B-06) olarak belgelenmiştir
  ve bir hata değil, mevcut teknik kısıtlamanın kabul edilmiş sonucudur.

### 2.4 Hareketsizlik Tespiti

- Hareketsizlik yalnızca sol omuz koordinatına bakılarak tespit edilmektedir.
  Gövde sabit iken baş veya kol hareketi bu tespit tarafından yakalanamamaktadır.

### 2.5 Klinik Kullanım Uyarısı

Bu sistem bir karar destek aracıdır. Hesaplanan değerler yalnızca eğitimli bir
sağlık profesyoneli tarafından, diğer klinik bulgularla birlikte değerlendirilmelidir.
Sistem, tıbbi tanı veya tedavi kararını tek başına belirleyemez.
