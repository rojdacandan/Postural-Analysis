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


def bas_one_egim_hesapla(kulak, omuz, piksel_cm, bakis_yonu=1):
    """
    Basin one egimini hesaplar (kulak ile omuzun yatay mesafesi).
    Normal: abs(deger) < 2.5 cm
    bakis_yonu: +1 (kisi saga bakiyorsa) veya -1 (kisi sola bakiyorsa)
    Pozitif: bas one egik, Negatif: bas arkada (yon bilgisi korunur, G-06).
    """
    if kulak is None or omuz is None:
        return None
    fark_piksel = (kulak[0] - omuz[0]) * bakis_yonu   # abs() yok: isaret korunur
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


def bas_yana_egim_hesapla(sol_kulak, sag_kulak):
    """
    Basin saga/sola yana egimini hesaplar (derece).
    On ve arka gorunumde kullanilir (tortikollis / lateral bas egimi).
    Normal: < 2 derece
    """
    if sol_kulak is None or sag_kulak is None:
        return None
    return iki_nokta_aci(sol_kulak, sag_kulak)


def diz_rekurvatum_kontrol(kalca, diz, ayak_bilegi, bakis_yonu=1):
    """
    Yan gorunumde dizin arkaya bukulme (genu rekurvatum) miktarini doner.
    Diz fleksiyon halindeyse 0.0 doner; arkaya esneme varsa derece cinsinden
    180 - ic_aci degerini doner (normal <= 10 derece, Hatice Agir s.192).
    """
    if kalca is None or diz is None or ayak_bilegi is None:
        return None
    ic_aci = uc_nokta_aci(kalca, diz, ayak_bilegi)
    capraz = (
        (diz[0] - kalca[0]) * (ayak_bilegi[1] - kalca[1])
        - (diz[1] - kalca[1]) * (ayak_bilegi[0] - kalca[0])
    ) * bakis_yonu
    # capraz < 0 ise diz anatomik olarak arkaya (hiperekstansiyona) esnemistir
    if capraz < 0 and (180.0 - ic_aci) > 1.0:
        return round(180.0 - ic_aci, 2)
    return 0.0


def tum_metrikleri_hesapla(algilayici, boy_cm=170.0, yon="on", kamera_yukseklik_cm=100.0):
    """
    PoseAlgilayici nesnesinden tum metrikleri hesaplar.

    boy_cm              : Hastanin boyu (cm). Kalibrasyon hesabinda kullanilir.
    yon                 : 'on'   -> omuz/kalca/omurga sapmalari (Anterior)
                          'yan'  -> CVA, bas one egim, diz acisi (Lateral)
                          'arka' -> omuz/kalca/omurga sapmalari (Posterior)
    kamera_yukseklik_cm : Kameranin yerden yuksekligi (cm). Kalibrasyon
                          duzeltmesinde kullanilir (B-10 duzeltmesi).

    Kalibrasyon (G-03):
      Sabit piksel_cm=5.0 yerine, omuz ortasi ile kalca ortasi
      arasindaki piksel mesafesi kullanilir. Omuz (akromiyon) ile kalca
      arasi mesafe insan boyunun yaklasik %29'una karsilik gelir
      (Drillis & Contini 1966: 0.818 - 0.530 = 0.288).
      MediaPipe'da ayri bir 'boyun' landmark'i yoktur; bu yuzden
      omuz noktasi en guvenilir ust referans noktasidir.

    Sozluk olarak doner: {metrik_adi: deger}
    """
    from core.pose_detector import PoseAlgilayici as PA

    def lm(idx):
        return algilayici.landmark_al(idx)

    # ── Kalibrasyon (G-03) ────────────────────────────────────────────────────
    # Govde piksel yuksekligini omuz -> kalca mesafesinden hesapla
    omuz_sol_lm  = lm(PA.OMUZ_SOL)
    omuz_sag_lm  = lm(PA.OMUZ_SAG)
    kalca_sol_lm = lm(PA.KALCA_SOL)
    kalca_sag_lm = lm(PA.KALCA_SAG)

    govde_piksel = None
    if all(x is not None for x in [omuz_sol_lm, omuz_sag_lm, kalca_sol_lm, kalca_sag_lm]):
        omuz_orta_y  = (omuz_sol_lm[1]  + omuz_sag_lm[1])  / 2
        kalca_orta_y = (kalca_sol_lm[1] + kalca_sag_lm[1]) / 2
        govde_piksel = abs(kalca_orta_y - omuz_orta_y)
    elif omuz_sag_lm is not None and kalca_sag_lm is not None:
        govde_piksel = abs(kalca_sag_lm[1] - omuz_sag_lm[1])
    elif omuz_sol_lm is not None and kalca_sol_lm is not None:
        govde_piksel = abs(kalca_sol_lm[1] - omuz_sol_lm[1])

    piksel_cm = 5.0  # Yedek deger (landmark gorunmuyorsa)
    if govde_piksel is not None and govde_piksel > 0 and boy_cm > 0:
        govde_cm = boy_cm * 0.29   # omuz-kalca arasi ≈ boyun %29'u
        # B-10: Kamera omuz hizasindan (boy*0.80) farkliysa hafif kisalma duzeltmesi
        yukseklik_farki = abs((boy_cm * 0.80) - kamera_yukseklik_cm)
        perspektif_katsayi = max(0.85, 1.0 - (yukseklik_farki / 400.0))
        govde_piksel_duzeltilmis = govde_piksel / perspektif_katsayi
        piksel_cm = govde_piksel_duzeltilmis / govde_cm

    sonuclar = {}

    # ── G-04: yon parametresine gore metrik secimi ────────────────────────────
    # 'on' / 'arka' -> omuz, kalca ve omurga simetri metrikleri
    # 'yan'         -> CVA, bas one egim, diz acisi
    # Her yon yalnizca kendi goruntusuyle anlamli sonuc verir.

    if yon in ("on", "arka", None):
        # Omuz sapma
        omuz = omuz_sapma_hesapla(omuz_sol_lm, omuz_sag_lm, piksel_cm)
        if omuz is not None:
            sonuclar["omuz_sapma"] = omuz

        # Kalca sapma
        kalca_s = kalca_sapma_hesapla(kalca_sol_lm, kalca_sag_lm, piksel_cm)
        if kalca_s is not None:
            sonuclar["kalca_sapma"] = kalca_s

        # Omurga sapma
        omurga = omurga_sapma_hesapla(
            omuz_sol_lm, omuz_sag_lm,
            kalca_sol_lm, kalca_sag_lm
        )
        if omurga is not None:
            sonuclar["omurga_sapma"] = omurga

        # Bas yana egim (kulaklar gorunuyorsa)
        bas_egim = bas_yana_egim_hesapla(lm(PA.KULAK_SOL), lm(PA.KULAK_SAG))
        if bas_egim is not None:
            sonuclar["bas_yana_egim"] = bas_egim

        # On / Arka diz hizasi (dizler ve ayak bilekleri kadrajda gorunuyorsa)
        sol_diz_aci = diz_acisi_hesapla(kalca_sol_lm, lm(PA.DIZ_SOL), lm(PA.AYAK_BILEGI_SOL))
        sag_diz_aci = diz_acisi_hesapla(kalca_sag_lm, lm(PA.DIZ_SAG), lm(PA.AYAK_BILEGI_SAG))
        mevcut_dizler = [a for a in (sol_diz_aci, sag_diz_aci) if a is not None]
        if mevcut_dizler:
            sonuclar["on_diz_acisi"] = min(mevcut_dizler)

    if yon in ("yan", None):
        # Kameraya hangi taraf donukse (sag veya sol) otomatik onu sec
        kulak_sag_lm = lm(PA.KULAK_SAG)
        kulak_sol_lm = lm(PA.KULAK_SOL)

        sag_skor = sum(p[2] for p in [kulak_sag_lm, omuz_sag_lm, kalca_sag_lm] if p is not None)
        sol_skor = sum(p[2] for p in [kulak_sol_lm, omuz_sol_lm, kalca_sol_lm] if p is not None)

        if sol_skor > sag_skor:
            kulak_yan = kulak_sol_lm
            omuz_yan  = omuz_sol_lm
            kalca_yan = kalca_sol_lm
            diz_yan   = lm(PA.DIZ_SOL)
            ayak_yan  = lm(PA.AYAK_BILEGI_SOL)
            varsayilan_bakis = -1
        else:
            kulak_yan = kulak_sag_lm
            omuz_yan  = omuz_sag_lm
            kalca_yan = kalca_sag_lm
            diz_yan   = lm(PA.DIZ_SAG)
            ayak_yan  = lm(PA.AYAK_BILEGI_SAG)
            varsayilan_bakis = 1

        # Bakis yonu: burun kulagin sagindaysa +1, solundaysa -1 (G-06)
        burun_lm = lm(PA.BURUN)
        if burun_lm is not None and kulak_yan is not None:
            bakis_yonu = 1 if burun_lm[0] >= kulak_yan[0] else -1
        else:
            bakis_yonu = varsayilan_bakis

        # CVA
        cva = cva_hesapla(kulak_yan, omuz_yan)
        if cva is not None:
            sonuclar["CVA"] = cva

        # Bas one egim
        bas = bas_one_egim_hesapla(kulak_yan, omuz_yan, piksel_cm, bakis_yonu=bakis_yonu)
        if bas is not None:
            sonuclar["bas_one_egim"] = bas

        # Diz acisi ve hiperekstansiyon (genu rekurvatum)
        diz = diz_acisi_hesapla(kalca_yan, diz_yan, ayak_yan)
        rekurvatum = diz_rekurvatum_kontrol(kalca_yan, diz_yan, ayak_yan, bakis_yonu=bakis_yonu)
        if diz is not None:
            # Rekurvatum varsa fleksiyon acisini 180 tutup rekurvatumu ayri goster
            sonuclar["diz_acisi"] = 180.0 if (rekurvatum and rekurvatum > 1.0) else diz
        if rekurvatum is not None:
            sonuclar["diz_rekurvatum"] = rekurvatum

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

    cva        = cva_hesapla(kulak, omuz)
    bas_one    = bas_one_egim_hesapla(kulak, omuz, piksel_cm)        # kulak omuzun onunde -> pozitif
    kulak_geri = (360, 100)                                           # kulak omuzun arkasinda -> negatif
    bas_geri   = bas_one_egim_hesapla(kulak_geri, omuz, piksel_cm)
    dizac      = diz_acisi_hesapla(kalca, diz, ayak)

    print(f"CVA                 : {cva} derece  (Normal >= 50)")
    print(f"Bas one egim (one)  : {bas_one} cm   (Pozitif = one egim)")
    print(f"Bas one egim (geri) : {bas_geri} cm  (Negatif = geri kayma)")
    print(f"Diz acisi           : {dizac} derece (Normal 168-180)")

    print("\nTam test icin: python core/pose_detector.py calistir")
    print("Aci hesaplayici hazir!")
