# Postür Analizi - Tasarim Sistemi
# Tum renkler, fontlar ve boyutlar burada tanimlanir.
# Diger dosyalar buradan import eder.

# ── Renkler ──────────────────────────────────────────
BG_KOYU       = "#0F1117"   # Ana arka plan (koyu lacivert)
BG_KART       = "#1E2130"   # Kart arka plani
BG_PANEL      = "#161824"   # Yan panel arka plani
RENK_MAVI     = "#4F8EF7"   # Vurgu / buton rengi
RENK_MAVI_KOY = "#3A6FD8"   # Buton hover
RENK_YESIL    = "#22C55E"   # Iyi / normal durum
RENK_TURUNCU  = "#F59E0B"   # Dikkat / orta durum
RENK_KIRMIZI  = "#EF4444"   # Kritik / kotu durum
RENK_METIN    = "#E2E8F0"   # Ana metin
RENK_METIN_2  = "#94A3B8"   # Ikincil metin (gri)
RENK_CIZGI    = "#2D3148"   # Ayirici cizgi rengi
RENK_BEYAZ    = "#FFFFFF"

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
