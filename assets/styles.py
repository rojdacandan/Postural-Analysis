# Postür Analizi - Tasarim Sistemi (Pastel Fizyoterapi Yesili)
# Tum renkler, fontlar ve boyutlar burada tanimlanir.
# Diger dosyalar buradan import eder.

# ── Renkler (Pastel Saglik / Fizyoterapi Paleti) ─────
BG_KOYU        = "#F3F7F4"   # Ana arka plan (yumusak pastel adacayi)
BG_KART        = "#FFFFFF"   # Kart arka plani (temiz beyaz)
BG_PANEL       = "#E7EFE8"   # Yan panel ve giris alani (pastel nane/adacayi)
RENK_MAVI      = "#2F855A"   # Ana aksiyon butonu (sakin fizyoterapi yesili)
RENK_MAVI_KOY  = "#276749"   # Ana buton hover
RENK_VURGU     = "#319795"   # Ikincil vurgu (yumusak okaliptus/teal)
RENK_VURGU_KOY = "#2C7A7B"   # Ikincil vurgu hover
RENK_PASIF     = "#DCE7DD"   # Pasif buton arka plani
RENK_YESIL     = "#15803D"   # Iyi / normal durum
RENK_TURUNCU   = "#D97706"   # Dikkat / orta durum
RENK_KIRMIZI   = "#DC2626"   # Kritik / kotu durum
RENK_METIN     = "#1C3124"   # Ana metin (koyu orman yesili)
RENK_METIN_2   = "#526B5B"   # Ikincil metin (yumusak adacayi grisi)
RENK_CIZGI     = "#CFE0D1"   # Ince pastel cerceve / ayirici cizgi
RENK_BEYAZ     = "#FFFFFF"   # Koyu buton uzeri beyaz yazi

# ── Uyari Seviyeleri ─────────────────────────────────
UYARI_RENKLER = {
    "iyi":    RENK_YESIL,
    "orta":   RENK_TURUNCU,
    "kritik": RENK_KIRMIZI,
}

UYARI_IKONLAR = {
    "iyi":    "✓",
    "orta":   "⚠",
    "kritik": "✕",
}

UYARI_ETIKETLER = {
    "iyi":    "İYİ",
    "orta":   "DİKKAT",
    "kritik": "KRİTİK",
}

# ── Gorunum (Plan) Sabitleri ─────────────────────────
YON_SIRASI = ("on", "yan", "arka")
YON_ADLARI = {
    "on":   "Ön",
    "yan":  "Yan",
    "arka": "Arka",
}


def yon_sirala(yonler):
    """Gorunum anahtarlarini klinik sirayla (on, yan, arka) doner."""
    benzersiz = {y.strip().lower() for y in yonler if y and y.strip()}
    sirali = [y for y in YON_SIRASI if y in benzersiz]
    ekstra = sorted(y for y in benzersiz if y not in YON_SIRASI)
    return sirali + ekstra


def yon_listesi_metni(yonler):
    """Gorunum anahtarlarini okunur Turkce metne cevirir (or. 'Ön, Arka')."""
    return ", ".join(YON_ADLARI.get(y, y.upper()) for y in yon_sirala(yonler))

# ── Fontlar ──────────────────────────────────────────
FONT_BASLIK       = ("Segoe UI", 22, "bold")
FONT_ALT_BASLIK   = ("Segoe UI", 14, "bold")
FONT_KART_BASLIK  = ("Segoe UI", 11, "bold")
FONT_NORMAL       = ("Segoe UI", 11)
FONT_KUCUK        = ("Segoe UI", 9)
FONT_BUYUK_SAYI   = ("Segoe UI", 42, "bold")
FONT_ORTA_SAYI    = ("Segoe UI", 18, "bold")
FONT_BUTON        = ("Segoe UI", 11, "bold")

# ── Pencere Boyutlari ─────────────────────────────────
PENCERE_GENISLIK  = 1280
PENCERE_YUKSEKLIK = 780
PENCERE_BASLIK    = "Postür Analizi Sistemi"

# ── Boyutlar ─────────────────────────────────────────
KENAR_BOSLUK  = 16
KART_RADIUS   = 8
BUTON_Y       = 42       # Buton yuksekligi (px)
SOL_PANEL_G   = 220      # Sol navigasyon paneli genisligi
