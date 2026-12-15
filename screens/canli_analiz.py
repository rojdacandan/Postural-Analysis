"""
Postur Analizi - Canli Analiz Ekrani
Kamera goruntusu ve gercek zamanli postur metrikleri burada gosterilir.
"""
import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk

from assets.styles import (
    BG_KOYU, RENK_METIN, RENK_METIN_2, BG_KART, BG_PANEL,
    RENK_MAVI, RENK_MAVI_KOY, RENK_VURGU, RENK_VURGU_KOY,
    RENK_PASIF, RENK_CIZGI, RENK_BEYAZ, RENK_YESIL, RENK_TURUNCU, RENK_KIRMIZI,
    UYARI_RENKLER, UYARI_IKONLAR, UYARI_ETIKETLER,
    YON_SIRASI, YON_ADLARI, yon_sirala, yon_listesi_metni
)
from core.pose_detector import PoseAlgilayici
from core.angle_calculator import tum_metrikleri_hesapla
from core.alert_system import tum_uyarilari_al
from database.db_manager import (
    hasta_getir, hasta_listele, seans_ekle, olcum_ekle, hasta_ekle
)
from utils.ui_helpers import kaydirilabilir_cerceve_olustur


class CanliAnalizEkrani(tk.Frame):
    def __init__(self, parent, ekran_goster, hasta_id=None, seans_id=None, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self.hasta_id = hasta_id
        self.seans_id = seans_id

        # Hasta adi ve boy bilgisi (varsayilan 170.0 cm)
        self.hasta_ad = "Genel Hasta"
        self.boy_cm = 170.0
        if self.hasta_id:
            h = hasta_getir(self.hasta_id)
            if h:
                if h["ad_soyad"]:
                    self.hasta_ad = h["ad_soyad"]
                if h["boy_cm"]:
                    self.boy_cm = float(h["boy_cm"])

        self.secili_yon = "on"  # 'on' veya 'yan'
        self.dondurme_adimlari = [
            (None, "Yatay (Normal)"),
            (cv2.ROTATE_90_CLOCKWISE, "Dikey (90° Sağ)"),
            (cv2.ROTATE_90_COUNTERCLOCKWISE, "Dikey (90° Sol)"),
        ]
        self.dondurme_indeksi = 0
        self.genis_aci_4_3 = True   # 4:3 mod bircok Logitech kamerada ust-alt kirpmayi kaldirir
        self._metrik_gecmis = {}    # Anlik titremeyi yumusatmak icin son 5 olcum
        self.son_uyarilar = []
        self.alinan_olcumler = {}   # Tek seansta birlestirilecek gorunum olcumleri ('on', 'yan', 'arka')
        self.seans_rozetleri = {}
        self._calisiyor = False
        self.cap = None
        self.algilayici = None
        self._frame_sayaci = 0
        self.kamera_yukseklik_cm = 100.0  # B-10: varsayilan 100 cm, seans kaydinda guncellenir

        self._arayuz_olustur()
        self._kamera_baslat()

    def _arayuz_olustur(self):
        # ── Ust Bar ──────────────────────────────────────────────────────────
        ust = tk.Frame(
            self, bg=BG_KART, height=52,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        ust.pack(fill="x")

        geri_btn = tk.Button(
            ust,
            text="← Geri",
            font=("Segoe UI", 11, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
            activebackground=RENK_PASIF,
            activeforeground=RENK_METIN,
            relief="flat",
            padx=16,
            pady=10,
            cursor="hand2",
            command=self._geri_don,
        )
        geri_btn.pack(side="left")

        baslik = tk.Label(
            ust,
            text=f"Canlı Analiz — {self.hasta_ad} ({int(self.boy_cm)} cm)",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        )
        baslik.pack(side="left", padx=16)

        # Yon Secim Butonlari (G-04 Entegrasyonu)
        yon_cerceve = tk.Frame(ust, bg=BG_KART)
        yon_cerceve.pack(side="right", padx=20)

        tk.Label(
            yon_cerceve,
            text="Görünüm:",
            font=("Segoe UI", 10),
            fg=RENK_METIN_2,
            bg=BG_KART
        ).pack(side="left", padx=(0, 8))

        self.btn_on = tk.Button(
            yon_cerceve,
            text="Ön",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_MAVI,
            activebackground=RENK_MAVI_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=11,
            pady=4,
            cursor="hand2",
            command=lambda: self._yon_degistir("on")
        )
        self.btn_on.pack(side="left", padx=2)

        self.btn_yan = tk.Button(
            yon_cerceve,
            text="Yan",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_METIN_2,
            bg=RENK_PASIF,
            activebackground=RENK_CIZGI,
            activeforeground=RENK_METIN,
            relief="flat",
            padx=11,
            pady=4,
            cursor="hand2",
            command=lambda: self._yon_degistir("yan")
        )
        self.btn_yan.pack(side="left", padx=2)

        self.btn_arka = tk.Button(
            yon_cerceve,
            text="Arka",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_METIN_2,
            bg=RENK_PASIF,
            activebackground=RENK_CIZGI,
            activeforeground=RENK_METIN,
            relief="flat",
            padx=11,
            pady=4,
            cursor="hand2",
            command=lambda: self._yon_degistir("arka")
        )
        self.btn_arka.pack(side="left", padx=2)

        # Dikey / Yatay Kamera Dondurme Butonu (dar alanlarda tam boy icin)
        self.btn_dondur = tk.Button(
            yon_cerceve,
            text="↻ Yatay (Normal)",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_METIN,
            bg=RENK_PASIF,
            activebackground=RENK_CIZGI,
            activeforeground=RENK_METIN,
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self._dondurme_degistir
        )
        self.btn_dondur.pack(side="left", padx=(14, 0))

        self.btn_oran = tk.Button(
            yon_cerceve,
            text="📐 4:3 Tam Açı",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self._oran_degistir
        )
        self.btn_oran.pack(side="left", padx=(6, 0))

        # ── Ana Govde ────────────────────────────────────────────────────────
        govde = tk.Frame(self, bg=BG_KOYU)
        govde.pack(fill="both", expand=True, padx=16, pady=12)

        # Sol: Kamera ve Durum Alani
        sol_alan = tk.Frame(govde, bg=BG_KOYU)
        sol_alan.pack(side="left", fill="both", expand=True)

        # Kamera Cercevesi
        self.kamera_cerceve = tk.Frame(
            sol_alan, bg="#111815", width=720, height=540,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        self.kamera_cerceve.pack(fill="both", expand=True)
        self.kamera_cerceve.pack_propagate(False)

        self.kamera_etiket = tk.Label(
            self.kamera_cerceve,
            text="Kamera başlatılıyor...\nLütfen bekleyin.",
            fg="#CBD5E1",
            bg="#111815",
            font=("Segoe UI", 12),
        )
        self.kamera_etiket.pack(expand=True)

        # Durum Cubugu (Hareketsizlik ve Uyari - Pastel tonlar)
        self.durum_etiket = tk.Label(
            sol_alan,
            text="Pose Algılayıcı Başlatılıyor...",
            font=("Segoe UI", 11, "bold"),
            fg=RENK_METIN_2,
            bg=BG_PANEL,
            highlightbackground=RENK_CIZGI,
            highlightthickness=1,
            pady=8
        )
        self.durum_etiket.pack(fill="x", pady=(8, 0))

        # Sag: Canli Metrik Paneli
        sag_panel = tk.Frame(
            govde, bg=BG_PANEL, width=340,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        sag_panel.pack(side="right", fill="y", padx=(16, 0))
        sag_panel.pack_propagate(False)

        tk.Label(
            sag_panel,
            text="Anlık Ölçüm Değerleri",
            font=("Segoe UI", 12, "bold"),
            fg=RENK_METIN,
            bg=BG_PANEL,
        ).pack(pady=(12, 2))

        self.yon_bilgi_etiket = tk.Label(
            sag_panel,
            text="Ön: Omuz, Kalça, Omurga, Baş, Diz",
            font=("Segoe UI", 9),
            fg=RENK_METIN_2,
            bg=BG_PANEL,
        )
        self.yon_bilgi_etiket.pack(pady=(0, 8))

        # Alt kontroller (altta sabit kalmasi icin orta alandan once side='bottom' ile yerlestirilir)
        self.rapor_btn = tk.Button(
            sag_panel,
            text="💾  Seansı Raporla & Kaydet",
            font=("Segoe UI", 11, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_MAVI,
            activebackground=RENK_MAVI_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=12,
            pady=9,
            cursor="hand2",
            command=self._raporu_kaydet,
        )
        self.rapor_btn.pack(side="bottom", pady=(4, 12), padx=12, fill="x")

        seans_kart = tk.Frame(
            sag_panel,
            bg=BG_KART,
            padx=8,
            pady=6,
            highlightbackground=RENK_CIZGI,
            highlightthickness=1,
        )
        seans_kart.pack(side="bottom", fill="x", padx=12, pady=(4, 4))

        seans_ust = tk.Frame(seans_kart, bg=BG_KART)
        seans_ust.pack(fill="x", pady=(0, 4))

        tk.Label(
            seans_ust,
            text="Bu Seansa Eklenenler",
            font=("Segoe UI", 8, "bold"),
            fg=RENK_METIN_2,
            bg=BG_KART,
        ).pack(side="left")

        tk.Button(
            seans_ust,
            text="Temizle",
            font=("Segoe UI", 8, "bold"),
            fg=RENK_KIRMIZI,
            bg=BG_KART,
            activebackground="#FEE2E2",
            activeforeground=RENK_KIRMIZI,
            relief="flat",
            padx=4,
            cursor="hand2",
            command=self._seans_temizle,
        ).pack(side="right")

        rozet_satir = tk.Frame(seans_kart, bg=BG_KART)
        rozet_satir.pack(fill="x")
        for yon_adi in YON_SIRASI:
            rozet = tk.Button(
                rozet_satir,
                text=f"• {YON_ADLARI[yon_adi]}",
                font=("Segoe UI", 9, "bold"),
                fg=RENK_METIN_2,
                bg=BG_PANEL,
                activebackground=RENK_PASIF,
                activeforeground=RENK_METIN,
                relief="flat",
                pady=3,
                cursor="hand2",
                command=lambda y=yon_adi: self._yon_degistir(y),
            )
            rozet.pack(side="left", fill="x", expand=True, padx=2)
            self.seans_rozetleri[yon_adi] = rozet

        self.yakala_btn = tk.Button(
            sag_panel,
            text="📸  Ön Görünümü Seansa Ekle",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=10,
            pady=7,
            cursor="hand2",
            command=self._gorunumu_seansa_ekle,
        )
        self.yakala_btn.pack(side="bottom", padx=12, pady=(6, 2), fill="x")

        # Metriklerin listelenecegi kaydirilabilir orta cerceve
        liste_kapsayici, self.metrik_kart_kapsayici = kaydirilabilir_cerceve_olustur(
            sag_panel, bg=BG_PANEL
        )
        liste_kapsayici.pack(fill="both", expand=True, padx=8)
        self._seans_durumunu_guncelle()

    def _yon_degistir(self, yeni_yon):
        self.secili_yon = yeni_yon
        butonlar = {
            "on":   (self.btn_on,   "Ön: Omuz, Kalça, Omurga, Baş, Diz"),
            "yan":  (self.btn_yan,  "Yan: CVA, Baş, Diz & Rekurvatum"),
            "arka": (self.btn_arka, "Arka: Omuz, Kalça, Omurga, Baş, Diz"),
        }
        for yon_adi, (btn, aciklama) in butonlar.items():
            if yon_adi == yeni_yon:
                btn.config(bg=RENK_MAVI, fg=RENK_BEYAZ)
                self.yon_bilgi_etiket.config(text=aciklama)
            else:
                btn.config(bg=RENK_PASIF, fg=RENK_METIN_2)
        self._metrik_gecmis.clear()
        self.son_uyarilar = []
        self._metrik_paneli_guncelle([])
        self._seans_durumunu_guncelle()

    def _dondurme_degistir(self):
        self.dondurme_indeksi = (self.dondurme_indeksi + 1) % len(self.dondurme_adimlari)
        kod, etiket = self.dondurme_adimlari[self.dondurme_indeksi]
        if kod is not None:
            self.btn_dondur.config(text=f"↻ {etiket}", bg=RENK_VURGU, fg=RENK_BEYAZ)
        else:
            self.btn_dondur.config(text=f"↻ {etiket}", bg=RENK_PASIF, fg=RENK_METIN)
        # Kamera yonu degistigi icin onceki hareket gecmisini sifirla
        if self.algilayici:
            self.algilayici._gecmis.clear()
        self._metrik_gecmis.clear()

    def _cozunurluk_uygula(self):
        if not self.cap or not self.cap.isOpened():
            return
        if self.genis_aci_4_3:
            # 4:3 tam sensor yuksekligi (Logitech C270/C310/C920 ust-alt kirpmayi onler)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            gw = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            gh = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            # Kamera 960x720 kabul etmezse 640x480'e dus
            if gw == 0 or gh == 0 or abs((gw / gh) - (4 / 3)) > 0.1:
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                gw = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                gh = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.btn_oran.config(text=f"📐 4:3 ({gw}x{gh})", bg=RENK_VURGU, fg=RENK_BEYAZ)
        else:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            gw = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            gh = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.btn_oran.config(text=f"📐 16:9 ({gw}x{gh})", bg=RENK_PASIF, fg=RENK_METIN)

    def _oran_degistir(self):
        self.genis_aci_4_3 = not self.genis_aci_4_3
        self._cozunurluk_uygula()
        if self.algilayici:
            self.algilayici._gecmis.clear()
        self._metrik_gecmis.clear()

    def _kamera_baslat(self):
        try:
            self.algilayici = PoseAlgilayici()
            # Windows'ta hizli acilmasi icin DirectShow dene
            self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self.cap.isOpened():
                self.cap = cv2.VideoCapture(0)

            if not self.cap.isOpened():
                self.kamera_etiket.config(
                    text="HATA: Kamera bulunamadı veya açılamadı!\n"
                         "Lütfen kameranızın başka bir program tarafından\n"
                         "kullanılmadığından emin olun."
                )
                return

            self._cozunurluk_uygula()
            self._calisiyor = True
            self._kare_dongusu()
        except Exception as e:
            self.kamera_etiket.config(text=f"Kamera Başlatma Hatası:\n{e}")

    def _kare_dongusu(self):
        if not self._calisiyor or not self.cap or not self.cap.isOpened():
            return

        ret, frame = self.cap.read()
        if ret:
            self._frame_sayaci += 1

            # Dikey mod seciliyse MediaPipe oncesi dondur (iskelet dikey algilansin)
            dondurme_kodu, _ = self.dondurme_adimlari[self.dondurme_indeksi]
            if dondurme_kodu is not None:
                frame = cv2.rotate(frame, dondurme_kodu)

            # Pose tespiti
            bulundu = self.algilayici.isle(frame)
            cizili_frame = self.algilayici.gorsel_ciz(frame)

            # En-boy oranini koruyarak cerceveye sigdir (dikeyde basik gorunmesin)
            alan_w = max(self.kamera_cerceve.winfo_width(), 640)
            alan_h = max(self.kamera_cerceve.winfo_height(), 480)
            fh, fw = cizili_frame.shape[:2]
            olcek = min(alan_w / fw, alan_h / fh)
            yeni_w = max(1, int(fw * olcek))
            yeni_h = max(1, int(fh * olcek))
            cizili_frame = cv2.resize(cizili_frame, (yeni_w, yeni_h))

            # BGR -> RGB cevirimi ve PhotoImage
            rgb = cv2.cvtColor(cizili_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            img_tk = ImageTk.PhotoImage(image=img)
            self.kamera_etiket.config(image=img_tk, text="")
            self.kamera_etiket.image = img_tk

            # Durum ve Metrik hesaplama (her 3 frame'de bir)
            if self._frame_sayaci % 3 == 0:
                if bulundu:
                    hareketsiz = self.algilayici.hareketsiz_mi()
                    if hareketsiz:
                        self.durum_etiket.config(
                            text="✓ HAREKETSİZ (Ölçüme Uygun)",
                            fg="#166534",
                            bg="#DCFCE7"
                        )
                    else:
                        self.durum_etiket.config(
                            text="⚠ Hareket Algılandı — Lütfen sabit durun...",
                            fg="#92400E",
                            bg="#FEF3C7"
                        )

                    # Metrikleri hesapla (G-03 kalibrasyon, G-04 yon filtreli, B-10 kamera yuksekligi)
                    metrikler = tum_metrikleri_hesapla(
                        self.algilayici,
                        boy_cm=self.boy_cm,
                        yon=self.secili_yon,
                        kamera_yukseklik_cm=self.kamera_yukseklik_cm
                    )
                    # Anlik MediaPipe titresimini azaltmak icin son 5 olcumun ortalamasi
                    yumusak_metrikler = {}
                    for k, v in metrikler.items():
                        gecmis = self._metrik_gecmis.setdefault(k, [])
                        gecmis.append(v)
                        if len(gecmis) > 5:
                            gecmis.pop(0)
                        yumusak_metrikler[k] = round(sum(gecmis) / len(gecmis), 2)

                    self.son_uyarilar = tum_uyarilari_al(yumusak_metrikler)
                    self._metrik_paneli_guncelle(self.son_uyarilar)
                else:
                    self.durum_etiket.config(
                        text="Poz Algılanamadı — Lütfen tam vücut görünecek şekilde durun",
                        fg="#991B1B",
                        bg="#FEE2E2"
                    )

        # Bir sonraki frame
        self.after(25, self._kare_dongusu)

    def _metrik_paneli_guncelle(self, uyarilar):
        for w in self.metrik_kart_kapsayici.winfo_children():
            w.destroy()

        if not uyarilar:
            tk.Label(
                self.metrik_kart_kapsayici,
                text="Bu görünüm için henüz\nölçüm hesaplanamadı.",
                font=("Segoe UI", 10),
                fg=RENK_METIN_2,
                bg=BG_PANEL,
            ).pack(pady=16)
        else:
            for u in uyarilar:
                kart = tk.Frame(
                    self.metrik_kart_kapsayici, bg=BG_KART, pady=5, padx=9,
                    highlightbackground=RENK_CIZGI, highlightthickness=1
                )
                kart.pack(fill="x", pady=3)

                # Ust satir: Ad ve ikon
                ust_satir = tk.Frame(kart, bg=BG_KART)
                ust_satir.pack(fill="x")

                tk.Label(
                    ust_satir,
                    text=u["tam_ad"],
                    font=("Segoe UI", 10, "bold"),
                    fg=RENK_METIN,
                    bg=BG_KART,
                ).pack(side="left")

                tk.Label(
                    ust_satir,
                    text=f"{u['ikon']} {u['etiket']}",
                    font=("Segoe UI", 9, "bold"),
                    fg=u["renk"],
                    bg=BG_KART,
                ).pack(side="right")

                # Deger ve kisa yorum
                deger_metin = f"{u['deger']} {u['birim']}  —  {u['kisa']}"
                tk.Label(
                    kart,
                    text=deger_metin,
                    font=("Segoe UI", 9),
                    fg=RENK_METIN_2,
                    bg=BG_KART,
                ).pack(anchor="w", pady=(2, 0))

        # Her gorunum icin kamera disi uzman gozlemi hatirlatma kutusu
        gozlem_metinleri = {
            "on": (
                "Uzman Gözlemi (Ön Plan)",
                "• Göğüs kafesi deformitesi (pektus vb.)\n"
                "• Bacak boyu eşitsizliği (SIAS ölçümü)\n"
                "• Ayak deformitesi (hallux, pes planus)"
            ),
            "yan": (
                "Uzman Gözlemi (Yan Plan)",
                "• Torakal kifoz & lomber lordoz eğriliği\n"
                "• Pelvik tilt (anterior / posterior)\n"
                "• Ayak longitudinal arkı (pes planus/kavus)"
            ),
            "arka": (
                "Uzman Gözlemi (Arka Plan)",
                "• Skapula (kürek kemiği) simetrisi\n"
                "• Gluteal kıvrım seviyesi\n"
                "• Kalkaneus (topuk) valgus/varus"
            ),
        }
        baslik_g, icerik_g = gozlem_metinleri.get(self.secili_yon, (None, None))
        if baslik_g:
            not_kart = tk.Frame(
                self.metrik_kart_kapsayici, bg=BG_KART, pady=7, padx=10,
                highlightbackground=RENK_CIZGI, highlightthickness=1
            )
            not_kart.pack(fill="x", pady=(8, 4))
            tk.Label(
                not_kart,
                text=baslik_g,
                font=("Segoe UI", 9, "bold"),
                fg=RENK_MAVI,
                bg=BG_KART,
            ).pack(anchor="w")
            tk.Label(
                not_kart,
                text=icerik_g + "\n(Bulguları Uzman Notu'na ekleyin)",
                font=("Segoe UI", 8),
                fg=RENK_METIN_2,
                bg=BG_KART,
                justify="left",
            ).pack(anchor="w", pady=(2, 0))

    def _seans_durumunu_guncelle(self):
        """Seansa alinan gorunum rozetlerini ve yakala butonunu gunceller."""
        secili_ad = YON_ADLARI.get(self.secili_yon, self.secili_yon.upper())
        if self.secili_yon in self.alinan_olcumler:
            self.yakala_btn.config(text=f"↻  {secili_ad} Görünümünü Güncelle")
        else:
            self.yakala_btn.config(text=f"📸  {secili_ad} Görünümü Seansa Ekle")

        for yon_adi, rozet in self.seans_rozetleri.items():
            etiket = YON_ADLARI.get(yon_adi, yon_adi.upper())
            if yon_adi in self.alinan_olcumler:
                rozet.config(
                    text=f"✓ {etiket}",
                    fg="#166534",
                    bg="#DCFCE7",
                    activebackground="#BBF7D0",
                    activeforeground="#166534",
                )
            else:
                rozet.config(
                    text=f"• {etiket}",
                    fg=RENK_METIN_2,
                    bg=BG_PANEL,
                    activebackground=RENK_PASIF,
                    activeforeground=RENK_METIN,
                )

    def _gorunumu_seansa_ekle(self):
        if not self.son_uyarilar:
            messagebox.showwarning(
                "Uyarı",
                "Henüz geçerli bir ölçüm alınamadı.\n"
                "Lütfen vücudunuz tam görünecek şekilde sabit durun.",
                parent=self,
            )
            return
        self.alinan_olcumler[self.secili_yon] = [dict(u) for u in self.son_uyarilar]
        self._seans_durumunu_guncelle()

    def _seans_temizle(self):
        self.alinan_olcumler.clear()
        self._seans_durumunu_guncelle()

    def _kaydedilecek_olcumleri_hazirla(self):
        """Seans kaydina dahil edilecek gorunum olcumlerini hazirlar."""
        if not self.alinan_olcumler:
            if not self.son_uyarilar:
                messagebox.showwarning(
                    "Uyarı",
                    "Henüz geçerli bir ölçüm alınamadı.\n"
                    "Lütfen vücudunuz tam görünecek şekilde sabit durun.",
                    parent=self,
                )
                return None
            return {self.secili_yon: [dict(u) for u in self.son_uyarilar]}

        kaydedilecek = {yon: list(olcumler) for yon, olcumler in self.alinan_olcumler.items()}
        if self.secili_yon not in kaydedilecek and self.son_uyarilar:
            eklenen_metin = yon_listesi_metni(kaydedilecek.keys())
            mevcut_ad = YON_ADLARI.get(self.secili_yon, self.secili_yon.upper())
            cevap = messagebox.askyesnocancel(
                "Ekrandaki Ölçümü Ekle",
                f"Şu an ekrandaki {mevcut_ad} ölçümü henüz listeye eklenmedi.\n\n"
                f"• Evet: {mevcut_ad} ölçümünü de seansa dahil et ({eklenen_metin} + {mevcut_ad})\n"
                f"• Hayır: Yalnızca eklenenleri ({eklenen_metin}) kaydet",
                parent=self,
            )
            if cevap is None:
                return None
            if cevap:
                kaydedilecek[self.secili_yon] = [dict(u) for u in self.son_uyarilar]
        return kaydedilecek

    def _raporu_kaydet(self):
        kaydedilecek = self._kaydedilecek_olcumleri_hazirla()
        if not kaydedilecek:
            return

        # Hasta ID yoksa varsayilan bir hasta bul veya olustur
        if not self.hasta_id:
            hastalar = hasta_listele()
            if hastalar:
                self.hasta_id = hastalar[0]["id"]
            else:
                self.hasta_id = hasta_ekle("Genel Hasta", 30, "Belirtilmedi", 170.0)

        # Tek yeni seans olustur ve yakalanan tum gorunumleri bu seansa kaydet
        seans_id = seans_ekle(self.hasta_id, kamera_yukseklik_cm=self.kamera_yukseklik_cm)
        sirali_yonler = yon_sirala(kaydedilecek.keys())
        for yon_adi in sirali_yonler:
            for u in kaydedilecek[yon_adi]:
                olcum_ekle(
                    seans_id=seans_id,
                    yon=yon_adi,
                    metrik=u["metrik"],
                    deger=u["deger"],
                    birim=u["birim"],
                    uyari_seviyesi=u["seviye"]
                )

        ozet = yon_listesi_metni(sirali_yonler)
        messagebox.showinfo(
            "Başarılı",
            f"{ozet} ölçümleri tek seansta kaydedildi! Rapor ekranına geçiliyor.",
            parent=self,
        )
        self._durdur()
        self.ekran_goster("rapor", seans_id=seans_id)

    def _durdur(self):
        self._calisiyor = False
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None
        if self.algilayici:
            try:
                self.algilayici.kapat()
            except Exception:
                pass
            self.algilayici = None

    def _geri_don(self):
        self._durdur()
        self.ekran_goster("ana", hasta_id=self.hasta_id)

    def _on_destroy(self, event):
        if event.widget == self:
            self._durdur()
