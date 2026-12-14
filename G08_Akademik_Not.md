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

### Baş Yana Eğimi (`bas_yana_egim`) — Eşik: < 2°

Ön ve arka görünümde sağ–sol kulak hizasının yataydan eğimi.

- **Kaynak:** Ferreira E.A. ve ark. (2011). "Quantitative assessment of postural
  alignment in young adults based on photographs of anterior, posterior, and
  lateral views." *Journal of Manipulative and Physiological Therapeutics*, 34(6), 371–380.
- 2° altı baş deviasyonu normal kabul edilmektedir; belirgin eğim tortikollis veya
  servikal asimetri şüphesi olarak değerlendirilir.

### Ön Diz Hizası (`on_diz_acisi`) — Normal Aralık: 170°–180°

Anterior/posterior düzlemde kalça–diz–ayak bileği açısı (genu varum/valgum taraması).

- **Kaynak:** Ağır H., *Postür Muayenesi*, s. 192; Kendall F.P. ve ark. (2005).
- Fizyolojik diz açısı varyasyonu nedeniyle 170°–180° arası normal kabul edilir;
  belirgin sapmalarda varus/valgus klinik muayenesi önerilir.

### Diz Hiperekstansiyonu (`diz_rekurvatum`) — Eşik: ≤ 10°

Yan görünümde dizin anatomik olarak arkaya esneme miktarı (*genu rekurvatum*).

- **Kaynak:** Ağır H., *Postür Muayenesi*, s. 192: "Dizin hiperekstansiyonda
  olmasına genu rekurvatum denilir. Bu durum 10 dereceye kadar normal kabul edilir."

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

- Piksel/cm oranı, omuz (akromiyon) ile kalça arasındaki gövde uzunluğunun boyun
  %29'u olduğu varsayımıyla (Drillis & Contini 1966: 0.818 - 0.530 = 0.288)
  hesaplanmaktadır. Bu oran ortalama yetişkin için geçerlidir; çocuk ve obez
  bireyler için hata payı artabilir.

- Kamera yüksekliği ve açısı sabit tutulmazsa kalibrasyon seans içinde
  geçersizleşebilir.

### 2.3 CVA Hesaplamasındaki Sınırlılık (B-06)

- Gerçek CVA ölçümünde C7 vertebrası referans alınır. MediaPipe'da C7'ye
  karşılık gelen özel bir landmark yoktur. Sistem akromiyon (omuz) noktasını
  C7 yaklaşımı olarak kullanmaktadır.
- Bu durum danışman tarafından bilinen sınırlılık (B-06) olarak belgelenmiştir
  ve bir hata değil, mevcut teknik kısıtlamanın kabul edilmiş sonucudur.

### 2.4 Düzlem ve Derinlik Sınırlılıkları (Ön, Yan, Arka)

- **Genu rekurvatum yön ayrımı:** Sistem, diz ekleminin bakış yönüne göre öne
  (fleksiyon) veya arkaya (hiperekstansiyon) bükülmesini vektör çarpımıyla ayırır;
  ancak kıyafet altındaki küçük eklem kaymalarında uzman gözlemi esastır.
- **2D kamerayla ölçülemeyen klinik bulgular:** Klinik muayenede (Ağır,
  s. 188–193; Otman ve ark., 1995; Kendall ve ark., 2005; Magee & Manske, 2020)
  bakılan **torakal kifoz / lomber lordoz eğrilikleri, pelvik tilt (SIAS/SIPS
  palpasyonu), göğüs kafesi deformiteleri, skapula simetrisi, bacak boyu
  eşitsizliği, ayak arkları (pes planus/kavus) ve kalkaneal valgus/varus**
  MediaPipe 2D eklem noktalarıyla ölçülemez. Bu bulgular ekrandaki
  *Uzman Gözlemi* hatırlatması eşliğinde rapordaki *Uzman Notu* alanına
  kaydedilir; ayrıca arka görünümde yüz gizlendiğinde sağ/sol omuz etiketleri
  yer değiştirebileceğinden işaret yerine mutlak sapma dikkate alınmalıdır.

### 2.5 Hareketsizlik Tespiti

- Hareketsizlik son 30 karedeki sol ve sağ omuz orta noktasına bakılarak
  tespit edilmektedir. Gövde sabit iken baş veya kol hareketi bu tespit
  tarafından yakalanamamaktadır.

### 2.6 Klinik Kullanım Uyarısı

Bu sistem bir karar destek aracıdır. Hesaplanan değerler yalnızca eğitimli bir
sağlık profesyoneli tarafından, diğer klinik bulgularla birlikte değerlendirilmelidir.
Sistem, tıbbi tanı veya tedavi kararını tek başına belirleyemez.

---

## 3. Ek Klinik Kaynaklar

- Ağır H. "Bölüm 24: Postür Muayenesi." *İç Hastalıklarında Temel Semiyoloji*, s. 187–194.
- Otman A.S., Demirel H., Sade A. (1995). *Tedavi Hareketlerinde Temel Değerlendirme Prensipleri*. Hacettepe Yayınları, Ankara.
- Magee D.J., Manske R.C. (2020). *Orthopedic Physical Assessment*. Elsevier Health Sciences.
