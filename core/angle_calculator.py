"""
Postur Analizi - Aci ve Sapma Hesaplayici
Landmark koordinatlarindan postur metriklerini hesaplar.
"""
import numpy as np
import math


def iki_nokta_aci(A, B):
    """
    A ve B noktasi arasindaki vektor ile yatay eksen arasindaki acıyı doner.
    A, B: (x, y) tuple
    Donus: derece cinsinden aci (0-180)
    """
    dx = B[0] - A[0]
    dy = B[1] - A[1]
    aci = math.degrees(math.atan2(abs(dy), abs(dx)))
    return round(aci, 2)


def uc_nokta_aci(A, B, C):
    """
    B kosesindeki aci hesaplar (A-B-C ucgeni).
    A, B, C: (x, y) tuple
    Donus: derece cinsinden aci (0-180)
    """
    A = np.array(A[:2])
    B = np.array(B[:2])
    C = np.array(C[:2])

    BA = A - B
    BC = C - B

    cos_aci = np.dot(BA, BC) / (np.linalg.norm(BA) * np.linalg.norm(BC) + 1e-6)
    cos_aci = np.clip(cos_aci, -1.0, 1.0)
    aci = math.degrees(math.acos(cos_aci))
    return round(aci, 2)


def piksel_cm_hesapla(boy_cm, boyun_y, ayak_y):
    """
    Kalibrasyonu hesaplar: kac piksel 1 cm'e esit?
    boy_cm  : hastanin boyu (cm)
    boyun_y : boyun landmark'inin y koordinati (piksel)
    ayak_y  : ayak bilegi landmark'inin y koordinati (piksel)
    Donus: piksel / cm orani
    """
    piksel_boy = abs(ayak_y - boyun_y)
    if piksel_boy == 0 or boy_cm == 0:
        return 1.0
    return piksel_boy / boy_cm


def cva_hesapla(kulak, omuz):
    """
    CVA (Craniovertebral Angle) hesaplar.
    Kulak - omuz vektorunun yatay ile yaptigi aci.
    kulak, omuz: (x, y) tuple
    Normal: >= 50 derece
    Donus: derece
    """
    if kulak is None or omuz is None:
        return None
    dx = kulak[0] - omuz[0]
    dy = omuz[1] - kulak[1]   # y ekseni ters (piksel koordinati)
    aci = math.degrees(math.atan2(dy, abs(dx)))
    return round(aci, 2)


def omuz_sapma_hesapla(sol_omuz, sag_omuz, piksel_cm):
    """
    Omuz seviye farkini cm cinsinden hesaplar.
    sol_omuz, sag_omuz: (x, y) tuple
    piksel_cm: piksel/cm orani
    Pozitif: sol omuz daha yukarda, negatif: sag omuz daha yukarda
    Normal: abs(fark) < 1 cm
    """
    if sol_omuz is None or sag_omuz is None:
        return None
    fark_piksel = sag_omuz[1] - sol_omuz[1]   # y ekseni: asagi artar
    fark_cm = fark_piksel / piksel_cm
    return round(fark_cm, 2)


def kalca_sapma_hesapla(sol_kalca, sag_kalca, piksel_cm):
    """
    Kalca seviye farkini cm cinsinden hesaplar.
    Normal: abs(fark) < 1 cm
    """
    if sol_kalca is None or sag_kalca is None:
        return None
    fark_piksel = sag_kalca[1] - sol_kalca[1]
    fark_cm = fark_piksel / piksel_cm
    return round(fark_cm, 2)


def diz_acisi_hesapla(kalca, diz, ayak_bilegi):
    """
    Diz fleksiyon acisini hesaplar (kalca-diz-ayak bilegi ucgeni).
    Normal: 168-180 derece (tam uzanmis)
    """
    if kalca is None or diz is None or ayak_bilegi is None:
        return None
    return uc_nokta_aci(kalca, diz, ayak_bilegi)


def bas_one_egim_hesapla(kulak, omuz, piksel_cm):
    """
    Basin one egimini hesaplar (kulak ile omuzun yatay mesafesi).
    Normal: abs(deger) < 2.5 cm
    Pozitif: kulak omuzun onunde (one egim)
    Negatif: kulak omuzun arkasindan (geri egim - nadir)
    abs() KULLANILMAZ — yon bilgisi korunur (G-06).
    """
    if kulak is None or omuz is None:
        return None
    fark_piksel = kulak[0] - omuz[0]   # abs() yok: isaret korunur
    fark_cm = fark_piksel / piksel_cm
    return round(fark_cm, 2)


def omurga_sapma_hesapla(omuz_sol, omuz_sag, kalca_sol, kalca_sag):
    """
    Omuz ortasi ile kalca ortasinin yatay sapmasini hesaplar (derece).
    Lateral skolyoz gostergesi.
    Normal: < 2 derece
    """
    if any(x is None for x in [omuz_sol, omuz_sag, kalca_sol, kalca_sag]):
        return None

    omuz_orta_x = (omuz_sol[0] + omuz_sag[0]) / 2
    omuz_orta_y = (omuz_sol[1] + omuz_sag[1]) / 2
    kalca_orta_x = (kalca_sol[0] + kalca_sag[0]) / 2
    kalca_orta_y = (kalca_sol[1] + kalca_sag[1]) / 2

    dx = omuz_orta_x - kalca_orta_x
    dy = omuz_orta_y - kalca_orta_y

    if dy == 0:
        return 90.0  # Tamamen yatay hizalama = 90 derece sapma (B-10 duzeltmesi)

    aci = math.degrees(math.atan2(abs(dx), abs(dy)))
    return round(aci, 2)


def tum_metrikleri_hesapla(algilayici, boy_cm=170.0, yon="on", kamera_yukseklik_cm=100.0):
    """
    PoseAlgilayici nesnesinden tum metrikleri hesaplar.

    boy_cm              : Hastanin boyu (cm). Kalibrasyon hesabinda kullanilir.
    yon                 : 'on' -> omuz/kalca/omurga sapmalari
                          'yan' -> CVA, bas one egim, diz acisi
    kamera_yukseklik_cm : Kameranin yerden yuksekligi (cm). Kalibrasyon
                          duzeltmesinde kullanilir. Kamera omuz hizasindaysa
                          (~120 cm) daha dogru sonuc verir (B-10 duzeltmesi).

    Kalibrasyon (G-03):
      Sabit piksel_cm=5.0 yerine, omuz ortasi ile kalca ortasi
      arasindaki piksel mesafesi kullanilir. Bu mesafe insan govdesinin
      yaklasik %52'sine karsilik gelir (anatomi referansi: Drillis & Contini 1966).
      MediaPipe'da ayri bir 'boyun' landmark'i yoktur; bu yuzden
      omuz ortasi en guveniilir ust referans noktasidir.
      Kamera yuksekligine gore perspektif duzeltmesi de uygulanir.

    Sozluk olarak doner: {metrik_adi: deger}
    """
    from core.pose_detector import PoseAlgilayici as PA

    def lm(idx):
        return algilayici.landmark_al(idx)

    # ── Kalibrasyon (G-03) ────────────────────────────────────────────────────
    # Govde piksel yuksekligini omuz ortasi -> kalca ortasi mesafesinden hesapla
    omuz_sol_lm  = lm(PA.OMUZ_SOL)
    omuz_sag_lm  = lm(PA.OMUZ_SAG)
    kalca_sol_lm = lm(PA.KALCA_SOL)
    kalca_sag_lm = lm(PA.KALCA_SAG)

    piksel_cm = 5.0  # Yedek deger (landmark gorunmuyorsa)
    if all(x is not None for x in [omuz_sol_lm, omuz_sag_lm, kalca_sol_lm, kalca_sag_lm]):
        omuz_orta_y  = (omuz_sol_lm[1]  + omuz_sag_lm[1])  / 2
        kalca_orta_y = (kalca_sol_lm[1] + kalca_sag_lm[1]) / 2
        govde_piksel = abs(kalca_orta_y - omuz_orta_y)
        govde_cm     = boy_cm * 0.52   # govde ≈ boyun %52'si

        # B-10: Kamera yuksekligine gore perspektif duzeltmesi
        # Kamera omuz hizasindaysa (boy*0.8 cm) goruntu daha dogru olur.
        # Sapma: kamera cok asagida veya yukardaysa govde pikseli kucuk gorunur.
        # Duzeltme: boy * 0.8 / kamera_yukseklik_cm orani ile olceklenir.
        omuz_yukseklik_tahmini = boy_cm * 0.80  # cm
        perspektif_duzeltme = omuz_yukseklik_tahmini / max(kamera_yukseklik_cm, 1.0)
        # Duzeltmeyi %30 ile sinirla — cok kucuk/buyuk kamera farkini yumusatir
        perspektif_duzeltme = max(0.70, min(perspektif_duzeltme, 1.30))
        govde_cm_duzeltilmis = govde_cm * perspektif_duzeltme

        if govde_piksel > 0 and govde_cm_duzeltilmis > 0:
            piksel_cm = govde_piksel / govde_cm_duzeltilmis

    sonuclar = {}

    # ── G-04: yon parametresine gore metrik secimi ────────────────────────────
    # 'on'  -> one gore cekilen goruntuler: omuz/kalca/omurga (simetri metrikleri)
    # 'yan' -> yandan cekilen goruntuler:  CVA, bas one egim, diz acisi
    # Her yon yalnizca kendi goruntusuyle anlamli sonuc verir.

    if yon in ("on", None):
        # Omuz sapma
        omuz = omuz_sapma_hesapla(lm(PA.OMUZ_SOL), lm(PA.OMUZ_SAG), piksel_cm)
        if omuz is not None:
            sonuclar["omuz_sapma"] = omuz

        # Kalca sapma
        kalca_s = kalca_sapma_hesapla(lm(PA.KALCA_SOL), lm(PA.KALCA_SAG), piksel_cm)
        if kalca_s is not None:
            sonuclar["kalca_sapma"] = kalca_s

        # Omurga sapma
        omurga = omurga_sapma_hesapla(
            lm(PA.OMUZ_SOL), lm(PA.OMUZ_SAG),
            lm(PA.KALCA_SOL), lm(PA.KALCA_SAG)
        )
        if omurga is not None:
            sonuclar["omurga_sapma"] = omurga

    if yon in ("yan", None):
        # CVA
        cva = cva_hesapla(lm(PA.KULAK_SAG), lm(PA.OMUZ_SAG))
        if cva is not None:
            sonuclar["CVA"] = cva

        # Bas one egim
        bas = bas_one_egim_hesapla(lm(PA.KULAK_SAG), lm(PA.OMUZ_SAG), piksel_cm)
        if bas is not None:
            sonuclar["bas_one_egim"] = bas

        # Diz acisi (sag diz)
        diz = diz_acisi_hesapla(lm(PA.KALCA_SAG), lm(PA.DIZ_SAG), lm(PA.AYAK_BILEGI_SAG))
        if diz is not None:
            sonuclar["diz_acisi"] = diz

    return sonuclar


# ── TEST ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Aci hesaplayici testi (sabit koordinatlarla):\n")

    # Sabit test koordinatlari
    kulak  = (400, 100)
    omuz   = (380, 200)
    kalca  = (370, 380)
    diz    = (375, 560)
    ayak   = (378, 720)

    piksel_cm = 5.2   # ornek kalibrasyon

    cva   = cva_hesapla(kulak, omuz)
    bas   = bas_one_egim_hesapla(kulak, omuz, piksel_cm)
    dizac = diz_acisi_hesapla(kalca, diz, ayak)

    print(f"CVA            : {cva} derece  (Normal >= 50)")
    print(f"Bas one egim   : {bas} cm      (Normal < 2.5 cm)")
    print(f"Diz acisi      : {dizac} derece (Normal 168-180)")

    print("\nTam test icin: python core/pose_detector.py calistir")
    print("Aci hesaplayici hazir!")
