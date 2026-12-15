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
├── screens/
│   ├── ana_ekran.py         # Ana ekran
│   ├── kisi_yonetimi.py     # Ortak kişi formu, arama ve güncelleme penceresi
│   ├── canli_analiz.py      # Canlı analiz ekranı
│   ├── rapor_ekrani.py      # Seans raporu ekranı
│   └── gecmis_ekrani.py     # Geçmiş seanslar ekranı
└── utils/
    └── ui_helpers.py        # Kaydırılabilir arayüz yardımcıları
```

## Ölçülen Metrikler

| Metrik | Görüntü Yönü | Normal Aralık |
|---|---|---|
| CVA (Kraniovertebal Açı) | Yan | ≥ 50° |
| Baş Öne Eğimi | Yan | < 2.5 cm |
| Diz Açısı | Yan | 168–180° |
| Diz Hiperekstansiyonu (Rekurvatum) | Yan | ≤ 10° |
| Omuz Seviye Farkı | Ön / Arka | < 1.0 cm |
| Kalça Seviye Farkı | Ön / Arka | < 1.0 cm |
| Omurga Lateral Sapması | Ön / Arka | < 2.0° |
| Baş Yana Eğimi | Ön / Arka | < 2.0° |
| Ön Diz Hizası | Ön / Arka | 170–180° |

## Teknik Notlar

- **Kalibrasyon:** Piksel/cm oranı, hastanın boyu ve MediaPipe omuz–kalça
  mesafesinden otomatik hesaplanır (gövde omuz–kalça arası ≈ boyun %29'u, Drillis & Contini 1966).
- **Görüntü yönü:** `tum_metrikleri_hesapla(yon="on"|"yan"|"arka")` ile yalnızca
  ilgili metrikler hesaplanır; yanlış yön karışımı önlenir.
- **Veritabanı:** `database/postur.db` (SQLite). `db_manager.py`'yi doğrudan
  çalıştırmak veritabanını etkilemez (`:memory:` kullanır).
- **Sentetik Testler:** Gerçek hasta verisi veya kamera olmadan 5 örnek durum
  `python test_sentetik_senaryolar.py` komutuyla çalıştırılabilir.

---

## English Summary (Overview & Collaboration)

**Postural Analysis System** is a Windows/Python desktop prototype built with **OpenCV**, **MediaPipe Pose**, and **Tkinter** to evaluate basic frontal and lateral posture metrics from a single 2D webcam stream and log sessions locally in SQLite.

### Current Working Features
- Live webcam feed rendered inside the Tkinter UI with MediaPipe skeleton & plumb-line overlay, `4:3` / `16:9` aspect toggle, `90°` vertical camera rotation, and combined single-session capture across front, side, and posterior views (`screens/canli_analiz.py`).
- View separation (`yon="on"` / `yon="arka"` for shoulder, hip, head tilt, lateral spine, and frontal knee alignment; `yon="yan"` for CVA, forward head shift, knee flexion, and recurvatum) with automatic camera-facing left/right side selection.
- Height-based pixel-to-cm calibration using shoulder-to-hip torso length (~29% of body height) and camera height perspective adjustment.
- Threshold evaluation (`core/alert_system.py`) and local SQLite session storage (`database/db_manager.py`; excluded from Git via `.gitignore`).
- Reproducible camera-free test script with 5 synthetic coordinate scenarios (`python test_sentetik_senaryolar.py`).

### Known Limitations
- **Single-camera 2D estimation:** No depth calibration; lateral and frontal angles depend on camera alignment.
- **C7 approximation:** MediaPipe Pose does not provide a C7 cervical landmark, so the shoulder (acromion) landmark is used as an approximation for CVA.
- **Low-visibility & out-of-frame landmarks:** Keypoints with MediaPipe visibility `< 0.4` or outside the camera frame are returned as `None` and skipped rather than interpolated.
- **Decision-support only:** Not clinically validated; intended as an educational/assistive prototype.

### Collaboration Interest
We welcome small technical discussions and test comparisons around:
1. Handling missing / low-visibility MediaPipe keypoints (`None` vs interpolation or `unknown` state).
2. 2D joint angle definitions and front/side camera plane assumptions.
3. Pixel-to-cm scaling sensitivity in single-camera setups.

To run the camera-free synthetic test cases:
```bash
pip install -r requirements.txt
python test_sentetik_senaryolar.py
```
