# Postür Analizi

Uzman postür değerlendirme sistemi. Kamera görüntüsü üzerinden gerçek zamanlı
postür metrikleri hesaplar; hasta ve seans verilerini yerel veritabanında saklar.

## Kurulum

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python main.py
```

## Proje Yapısı

```
Postür Analizi/
├── main.py                  # Giriş noktası, ekranlar arası geçiş
├── requirements.txt         # Bağımlılıklar
├── assets/
│   └── styles.py            # Renk paleti ve UI sabitleri
├── core/
│   ├── pose_detector.py     # MediaPipe pose algılayıcı
│   ├── angle_calculator.py  # Açı ve sapma hesaplamaları
│   └── alert_system.py      # Eşik tablosu ve uyarı mantığı
├── database/
│   └── db_manager.py        # SQLite CRUD işlemleri
└── screens/
    ├── ana_ekran.py         # Ana ekran
    ├── canli_analiz.py      # Canlı analiz ekranı
    ├── rapor_ekrani.py      # Seans raporu ekranı
    └── gecmis_ekrani.py     # Geçmiş seanslar ekranı
```

## Ölçülen Metrikler

| Metrik | Görüntü Yönü | Normal Aralık |
|---|---|---|
| CVA (Kraniovertebal Açı) | Yan | ≥ 50° |
| Baş Öne Eğimi | Yan | < 2.5 cm |
| Diz Açısı | Yan | 168–180° |
| Omuz Seviye Farkı | Ön | < 1.0 cm |
| Kalça Seviye Farkı | Ön | < 1.0 cm |
| Omurga Lateral Sapması | Ön | < 2.0° |

## Teknik Notlar

- **Kalibrasyon:** Piksel/cm oranı, hastanın boyu ve MediaPipe omuz–kalça
  mesafesinden otomatik hesaplanır (govde ≈ boyun %52'si, Drillis & Contini 1966).
- **Görüntü yönü:** `tum_metrikleri_hesapla(yon="on"|"yan")` ile yalnızca
  ilgili metrikler hesaplanır; yanlış yön karışımı önlenir.
- **Veritabanı:** `database/postur.db` (SQLite). `db_manager.py`'yi doğrudan
  çalıştırmak veritabanını etkilemez (`:memory:` kullanır).
