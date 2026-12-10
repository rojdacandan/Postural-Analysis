"""
Sentetik MediaPipe Koordinatlari ile 5 Test Senaryosu (Yurt Disi Partner Calismasi)
Gercek hasta verisi icermez; kamera veya canli video olmadan calisir.

Calistirma:
    python test_sentetik_senaryolar.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.angle_calculator import tum_metrikleri_hesapla
from core.alert_system import tum_uyarilari_al, genel_durum


class SentetikAlgilayici:
    """
    PoseAlgilayici.landmark_al(idx) arayuzunu sentetik verilerle taklit eder.
    Gorunurlugu (visibility) 0.4 altindaki noktalari gercek algilayici gibi None doner.
    """

    # MediaPipe Pose landmark indeksleri (PoseAlgilayici ile birebir ayni)
    BURUN           = 0
    KULAK_SOL       = 7
    KULAK_SAG       = 8
    OMUZ_SOL        = 11
    OMUZ_SAG        = 12
    KALCA_SOL       = 23
    KALCA_SAG       = 24
    DIZ_SOL         = 25
    DIZ_SAG         = 26
    AYAK_BILEGI_SOL = 27
    AYAK_BILEGI_SAG = 28

    def __init__(self, noktalar, gorunurluk_esigi=0.4):
        """
        noktalar: {landmark_idx: (x_px, y_px, visibility)}
        """
        self.noktalar = noktalar
        self.gorunurluk_esigi = gorunurluk_esigi

    def landmark_al(self, idx):
        nokta = self.noktalar.get(idx)
        if nokta is None:
            return None
        x, y, vis = nokta
        if vis < self.gorunurluk_esigi:
            return None
        return (x, y, vis)


def senaryolari_olustur():
    """Rapor 05 & 06 kapsamindaki 5 sentetik test senaryosunu tanimlar."""
    SA = SentetikAlgilayici

    return [
        {
            "ad": "Senaryo 1: Normal On Gorunum (Simetrik)",
            "yon": "on",
            "boy_cm": 170.0,
            "kamera_yukseklik_cm": 136.0,  # 170 * 0.80 -> perspektif katsayi = 1.0
            "not": "Tum noktalar gorunur (vis >= 0.97), dengeli omuz/kalca/omurga.",
            "noktalar": {
                SA.OMUZ_SOL:  (340, 200, 0.98),
                SA.OMUZ_SAG:  (460, 200, 0.98),
                SA.KALCA_SOL: (355, 420, 0.97),
                SA.KALCA_SAG: (445, 420, 0.97),
            },
        },
        {
            "ad": "Senaryo 2: Yan Gorunum — Bas One Egimi & Diz 167.5° Sinir Testi",
            "yon": "yan",
            "boy_cm": 170.0,
            "kamera_yukseklik_cm": 136.0,
            "not": "CVA < 40 (kritik), bas one egim pozitif, diz acisi ~167.5° (orta / sinir testi).",
            "noktalar": {
                SA.BURUN:           (470, 165, 0.94),
                SA.KULAK_SAG:       (445, 165, 0.94),
                SA.OMUZ_SOL:        (400, 200, 0.95),
                SA.OMUZ_SAG:        (400, 200, 0.95),
                SA.KALCA_SOL:       (400, 420, 0.96),
                SA.KALCA_SAG:       (400, 420, 0.96),
                SA.DIZ_SAG:         (400, 580, 0.95),
                SA.AYAK_BILEGI_SAG: (364, 742, 0.93),
            },
        },
        {
            "ad": "Senaryo 3: Yan Gorunum — Bas Arkaya Kaymasi (G-06 Negatif Yon) & 180° Diz",
            "yon": "yan",
            "boy_cm": 170.0,
            "kamera_yukseklik_cm": 136.0,
            "not": "Kisi saga bakarken kulak omuzun arkasinda (bas_one_egim < 0 olmali), diz tam duz (180°).",
            "noktalar": {
                SA.BURUN:           (410, 130, 0.93),
                SA.KULAK_SAG:       (375, 130, 0.93),
                SA.OMUZ_SOL:        (400, 200, 0.95),
                SA.OMUZ_SAG:        (400, 200, 0.95),
                SA.KALCA_SOL:       (400, 420, 0.95),
                SA.KALCA_SAG:       (400, 420, 0.95),
                SA.DIZ_SAG:         (400, 580, 0.95),
                SA.AYAK_BILEGI_SAG: (400, 740, 0.95),
            },
        },
        {
            "ad": "Senaryo 4: Eksik / Dusuk Gorunurluklu Nokta (visibility < 0.4)",
            "yon": "yan",
            "boy_cm": 170.0,
            "kamera_yukseklik_cm": 136.0,
            "not": "Kulak (vis=0.25) ve diz (vis=0.30) esik altinda -> None donup cokmeden atlanmali.",
            "noktalar": {
                SA.BURUN:           (455, 150, 0.90),
                SA.KULAK_SAG:       (430, 150, 0.25),
                SA.OMUZ_SOL:        (400, 200, 0.95),
                SA.OMUZ_SAG:        (400, 200, 0.95),
                SA.KALCA_SOL:       (400, 420, 0.95),
                SA.KALCA_SAG:       (400, 420, 0.95),
                SA.DIZ_SAG:         (405, 580, 0.30),
                SA.AYAK_BILEGI_SAG: (400, 740, 0.90),
            },
        },
        {
            "ad": "Senaryo 5: On Gorunum Asimetrisi (160 cm vs 185 cm Kalibrasyon & Yon Ayrimi)",
            "yon": "on",
            "boy_cm": 160.0,
            "kamera_yukseklik_cm": 128.0,
            "not": "Ayni piksel farkinda boy_cm degisince cm degeri olceklenmeli; yan metrikler donmemeli.",
            "noktalar": {
                SA.BURUN:           (465, 150, 0.95),
                SA.KULAK_SAG:       (440, 150, 0.95),
                SA.OMUZ_SOL:        (340, 200, 0.96),
                SA.OMUZ_SAG:        (460, 212, 0.96),
                SA.KALCA_SOL:       (355, 420, 0.96),
                SA.KALCA_SAG:       (445, 420, 0.96),
                SA.DIZ_SAG:         (445, 580, 0.95),
                SA.AYAK_BILEGI_SAG: (440, 740, 0.95),
            },
        },
    ]


def senaryolari_calistir():
    print("=" * 72)
    print("  POSTUR ANALIZI — 5 SENTETIK TEST SENARYOSU")
    print("=" * 72)

    for i, s in enumerate(senaryolari_olustur(), start=1):
        alg = SentetikAlgilayici(s["noktalar"])
        metrikler = tum_metrikleri_hesapla(
            alg,
            boy_cm=s["boy_cm"],
            yon=s["yon"],
            kamera_yukseklik_cm=s["kamera_yukseklik_cm"],
        )
        uyarilar = tum_uyarilari_al(metrikler)

        print(f"\n[{i}] {s['ad']}")
        print(f"    Yon: {s['yon']} | Boy: {s['boy_cm']} cm | Not: {s['not']}")

        if not uyarilar:
            print("    -> Hicbir metrik uretilmedi (beklenen davranis: eksik noktalar guvenle atlandi).")
        else:
            for u in uyarilar:
                print(
                    f"    -> {u['metrik']:14} : {u['deger']:7} {u['birim']:7} | "
                    f"[{u['etiket']}] {u['kisa']}"
                )
            print(f"    -> Genel Durum   : {genel_durum(uyarilar).upper()}")

    # Senaryo 5 icin 185 cm karsilastirmasi
    s5 = senaryolari_olustur()[4]
    alg5 = SentetikAlgilayici(s5["noktalar"])
    m_160 = tum_metrikleri_hesapla(alg5, boy_cm=160.0, yon="on", kamera_yukseklik_cm=128.0)
    m_185 = tum_metrikleri_hesapla(alg5, boy_cm=185.0, yon="on", kamera_yukseklik_cm=148.0)
    print("\n--- Kalibrasyon Karsilastirmasi (Senaryo 5: 160 cm vs 185 cm) ---")
    print(f"    160 cm -> omuz_sapma: {m_160.get('omuz_sapma')} cm")
    print(f"    185 cm -> omuz_sapma: {m_185.get('omuz_sapma')} cm")
    print("=" * 72)


if __name__ == "__main__":
    senaryolari_calistir()
