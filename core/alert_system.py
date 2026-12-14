"""
Postur Analizi - Uyari Sistemi
Her metrik degerini alir, renk + yorum doner.
Yesil / Turuncu / Kirmizi karar mantigi burada.
"""
# Renk/ikon/etiket sozlukleri styles.py'den geliyor (B-08 / O-05 duzeltmesi)
from assets.styles import UYARI_RENKLER as RENKLER, UYARI_IKONLAR as IKONLAR, UYARI_ETIKETLER as ETIKETLER

# ── Esik Tablosu ──────────────────────────────────────────────────────────────
# Her metrik icin (iyi, orta, kritik) sinirlari ve yorumlari

ESIKLER = {

    "CVA": {
        "birim": "derece",
        "yon": "yukari_iyi",   # yuksek deger daha iyi
        "sinirlar": {
            "iyi":    50,      # >= 50 iyi
            "orta":   40,      # 40-50 orta
                               # < 40  kritik
        },
        "yorumlar": {
            "iyi":    "Baş pozisyonu normal aralıkta.",
            "orta":   "Hafif baş öne çıkması gözlemleniyor.",
            "kritik": "Belirgin baş öne çıkması — dikkat!",
        },
        "kisa": {
            "iyi":    "Normal",
            "orta":   "Hafif öne eğim",
            "kritik": "Belirgin öne eğim",
        },
        "tam_ad": "CVA (Kraniovertebal Açı)",
    },

    "omuz_sapma": {
        "birim": "cm",
        "yon": "asagi_iyi",    # dusuk deger daha iyi (sapma az)
        "sinirlar": {
            "iyi":    1.0,     # abs < 1 iyi
            "orta":   2.5,     # abs 1-2.5 orta
                               # abs > 2.5 kritik
        },
        "yorumlar": {
            "iyi":    "Omuz seviyeleri dengeli.",
            "orta":   "Hafif omuz seviye farkı mevcut.",
            "kritik": "Belirgin omuz seviye farkı — değerlendirme gerekli.",
        },
        "kisa": {
            "iyi":    "Dengeli",
            "orta":   "Hafif fark",
            "kritik": "Belirgin fark",
        },
        "tam_ad": "Omuz Seviye Farkı",
    },

    "kalca_sapma": {
        "birim": "cm",
        "yon": "asagi_iyi",
        "sinirlar": {
            "iyi":    1.0,
            "orta":   2.0,
        },
        "yorumlar": {
            "iyi":    "Kalça seviyeleri dengeli.",
            "orta":   "Hafif kalça seviye farkı mevcut.",
            "kritik": "Belirgin kalça seviye farkı — değerlendirme gerekli.",
        },
        "kisa": {
            "iyi":    "Dengeli",
            "orta":   "Hafif fark",
            "kritik": "Belirgin fark",
        },
        "tam_ad": "Kalça Seviye Farkı",
    },

    "diz_acisi": {
        "birim": "derece",
        "yon": "aralik",       # belirli aralikta iyi
        "sinirlar": {
            "iyi_min":  168.0,
            "iyi_max":  180.0,
            "orta_min": 155.0,
            "orta_max": 168.0, # 155 <= aci < 168 orta, 168 <= aci <= 180 iyi
                               # < 155 kritik
        },
        "yorumlar": {
            "iyi":    "Diz açısı normal aralıkta.",
            "orta":   "Hafif diz fleksiyonu mevcut.",
            "kritik": "Belirgin diz fleksiyonu — dikkat!",
        },
        "kisa": {
            "iyi":    "Normal",
            "orta":   "Hafif fleksiyon",
            "kritik": "Belirgin fleksiyon",
        },
        "tam_ad": "Diz Açısı",
    },

    "bas_one_egim": {
        "birim": "cm",
        "yon": "asagi_iyi",
        "sinirlar": {
            "iyi":  2.5,
            "orta": 4.0,
        },
        "yorumlar": {
            "iyi":    "Baş öne eğimi normal sınırda.",
            "orta":   "Orta düzey baş öne eğimi.",
            "kritik": "Belirgin baş öne eğimi — postür bozukluğu.",
        },
        "kisa": {
            "iyi":    "Normal",
            "orta":   "Orta eğim",
            "kritik": "Belirgin eğim",
        },
        "tam_ad": "Baş Öne Eğimi",
    },

    "omurga_sapma": {
        "birim": "derece",
        "yon": "asagi_iyi",
        "sinirlar": {
            "iyi":  2.0,
            "orta": 4.0,
        },
        "yorumlar": {
            "iyi":    "Omurga lateral hizalaması normal.",
            "orta":   "Hafif lateral sapma mevcut.",
            "kritik": "Belirgin lateral sapma — değerlendirme gerekli.",
        },
        "kisa": {
            "iyi":    "Normal",
            "orta":   "Hafif sapma",
            "kritik": "Belirgin sapma",
        },
        "tam_ad": "Omurga Lateral Sapması",
    },

    "bas_yana_egim": {
        "birim": "derece",
        "yon": "asagi_iyi",
        "sinirlar": {
            "iyi":  2.0,
            "orta": 4.0,
        },
        "yorumlar": {
            "iyi":    "Baş sağa-sola dengeli (eğim yok).",
            "orta":   "Hafif baş yana eğimi mevcut.",
            "kritik": "Belirgin baş yana eğimi — değerlendirme gerekli.",
        },
        "kisa": {
            "iyi":    "Dengeli",
            "orta":   "Hafif eğim",
            "kritik": "Belirgin eğim",
        },
        "tam_ad": "Baş Yana Eğimi",
    },

    "on_diz_acisi": {
        "birim": "derece",
        "yon": "aralik",
        "sinirlar": {
            "iyi_min":  170.0,
            "iyi_max":  180.0,
            "orta_min": 164.0,
            "orta_max": 170.0,
        },
        "yorumlar": {
            "iyi":    "Önden diz hizalaması normal aralıkta.",
            "orta":   "Hafif diz hiza sapması (varus/valgus şüphesi).",
            "kritik": "Belirgin diz hiza sapması — değerlendirme gerekli.",
        },
        "kisa": {
            "iyi":    "Normal",
            "orta":   "Hafif sapma",
            "kritik": "Belirgin sapma",
        },
        "tam_ad": "Ön Diz Hizası",
    },

    "diz_rekurvatum": {
        "birim": "derece",
        "yon": "asagi_iyi",
        "sinirlar": {
            "iyi":  10.1,   # <= 10 derece normal (Agir s.192)
            "orta": 15.0,
        },
        "yorumlar": {
            "iyi":    "Diz hiperekstansiyonu normal sınırda (≤ 10°).",
            "orta":   "Hafif genu rekurvatum (10–15°) gözlemleniyor.",
            "kritik": "Belirgin genu rekurvatum (> 15°) — dikkat!",
        },
        "kisa": {
            "iyi":    "Normal",
            "orta":   "Hafif rekurvatum",
            "kritik": "Belirgin rekurvatum",
        },
        "tam_ad": "Diz Hiperekstansiyonu",
    },
}



# ── Seviye Belirleyici ────────────────────────────────────────────────────────

def seviye_belirle(metrik_adi, deger):
    """
    Metrik adı ve değerden seviye belirler.
    Donus: 'iyi' | 'orta' | 'kritik'
    """
    if metrik_adi not in ESIKLER:
        return "orta"

    esik = ESIKLER[metrik_adi]
    yon  = esik["yon"]
    s    = esik["sinirlar"]
    abs_deger = abs(deger)  # sapma metrikleri negatif olabilir

    if yon == "yukari_iyi":
        if deger >= s["iyi"]:
            return "iyi"
        elif deger >= s["orta"]:
            return "orta"
        else:
            return "kritik"

    elif yon == "asagi_iyi":
        if abs_deger < s["iyi"]:
            return "iyi"
        elif abs_deger < s["orta"]:
            return "orta"
        else:
            return "kritik"

    elif yon == "aralik":
        if s["iyi_min"] <= deger <= s["iyi_max"]:
            return "iyi"
        elif s["orta_min"] <= deger < s["iyi_min"]:
            return "orta"
        else:
            return "kritik"

    return "orta"


def uyari_al(metrik_adi, deger):
    """
    Metrik adı ve değerden tam uyarı bilgisi doner.

    Donus sozlugu:
    {
        "metrik":    "CVA",
        "tam_ad":    "CVA (Kraniovertebal Açı)",
        "deger":     43.2,
        "birim":     "derece",
        "seviye":    "orta",
        "renk":      "#F59E0B",
        "ikon":      "⚠",
        "etiket":    "DİKKAT",
        "kisa":      "Hafif öne eğim",
        "yorum":     "Hafif baş öne çıkması gözlemleniyor.",
    }
    """
    if metrik_adi not in ESIKLER:
        return None

    esik   = ESIKLER[metrik_adi]
    seviye = seviye_belirle(metrik_adi, deger)

    return {
        "metrik":  metrik_adi,
        "tam_ad":  esik["tam_ad"],
        "deger":   deger,
        "birim":   esik["birim"],
        "seviye":  seviye,
        "renk":    RENKLER[seviye],
        "ikon":    IKONLAR[seviye],
        "etiket":  ETIKETLER[seviye],
        "kisa":    esik["kisa"][seviye],
        "yorum":   esik["yorumlar"][seviye],
    }


def tum_uyarilari_al(metrik_sozlugu):
    """
    {metrik_adi: deger} sozlugundan tum uyarilari hesaplar.
    Donus: [uyari_sozlugu, ...]
    """
    sonuclar = []
    for metrik, deger in metrik_sozlugu.items():
        if deger is not None:
            uyari = uyari_al(metrik, deger)
            if uyari:
                sonuclar.append(uyari)
    return sonuclar


def genel_durum(uyarilar):
    """
    Tum uyarilardan genel durum ozetini cikarir.
    Donus: 'iyi' | 'orta' | 'kritik'
    """
    if not uyarilar:
        return "orta"
    seviyeler = [u["seviye"] for u in uyarilar]
    if "kritik" in seviyeler:
        return "kritik"
    elif "orta" in seviyeler:
        return "orta"
    return "iyi"


# ── TEST ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("  UYARI SİSTEMİ TESTİ")
    print("=" * 55)

    test_verileri = {
        "CVA":          43.2,
        "omuz_sapma":   2.8,
        "kalca_sapma":  0.4,
        "diz_acisi":    174.0,
        "bas_one_egim": 3.1,
        "omurga_sapma": 1.2,
    }

    uyarilar = tum_uyarilari_al(test_verileri)

    for u in uyarilar:
        print(f"\n{u['ikon']}  {u['tam_ad']}")
        print(f"   Deger  : {u['deger']} {u['birim']}")
        print(f"   Durum  : [{u['etiket']}]  {u['kisa']}")
        print(f"   Yorum  : {u['yorum']}")
        print(f"   Renk   : {u['renk']}")

    durum = genel_durum(uyarilar)
    print(f"\n{'=' * 55}")
    print(f"  GENEL DURUM: [{durum.upper()}]  {RENKLER[durum]}")
    print(f"{'=' * 55}")

    # G-02 Sinir Degerleri Testi (Diz Acisi)
    print("\n--- G-02 DIZ ACISI SINIR TESTLERI ---")
    diz_testleri = [154.9, 155.0, 167.0, 167.5, 168.0, 180.0]
    beklenenler = ["kritik", "orta", "orta", "orta", "iyi", "iyi"]
    for val, exp in zip(diz_testleri, beklenenler):
        gercek = seviye_belirle("diz_acisi", val)
        durum_ikon = "✓ BASARILI" if gercek == exp else "✕ HATA"
        print(f"  Diz acisi: {val:5.1f}° -> Seviye: {gercek:7} (Beklenen: {exp:7}) {durum_ikon}")
