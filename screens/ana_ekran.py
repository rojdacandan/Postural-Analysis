"""
Postur Analizi - Ana Ekran (Pastel Fizyoterapi Yesili)
Uygulamanin giris ekrani. Hasta secimi, yeni hasta ekleme, kisi guncelleme ve navigasyon buradan yapilir.
"""
import tkinter as tk
from tkinter import messagebox
from assets.styles import (
    BG_KOYU, BG_KART, BG_PANEL, RENK_METIN, RENK_METIN_2,
    RENK_MAVI, RENK_MAVI_KOY, RENK_VURGU, RENK_VURGU_KOY,
    RENK_PASIF, RENK_CIZGI, RENK_BEYAZ, RENK_KIRMIZI
)
from database.db_manager import hasta_listele, hasta_ekle
from screens.kisi_yonetimi import (
    arama_cubugu_olustur,
    boy_metni_formatla,
    hastalari_filtrele,
    kisi_duzenleme_ac,
    kisi_form_dogrula,
    kisi_form_olustur,
    kisi_ozet_metni,
    kisi_silme_uygula,
    secili_hastayi_bul,
    secim_icin_arama_kontrol,
)


class AnaEkran(tk.Frame):
    def __init__(self, parent, ekran_goster, hasta_id=None, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self._hastalar = []
        self._gorunen_hastalar = []
        self.secili_hasta_id = None
        self._filtre_guncelleniyor = False
        self._arama_var = tk.StringVar()
        self._arama_var.trace_add("write", self._arama_degisti)
        self._arayuz_olustur()
        self._hastalari_yukle(secilecek_id=hasta_id)

    def _arayuz_olustur(self):
        # Baslik
        tk.Label(
            self,
            text="Postür Analizi",
            font=("Segoe UI", 26, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
        ).pack(pady=(32, 4))

        tk.Label(
            self,
            text="Uzman Postür Değerlendirme Sistemi",
            font=("Segoe UI", 12),
            fg=RENK_METIN_2,
            bg=BG_KOYU,
        ).pack(pady=(0, 24))

        # Orta alan: Sol (Kisi Sec), Sag (Yeni Kisi Ekle)
        govde = tk.Frame(self, bg=BG_KOYU)
        govde.pack(fill="both", expand=True, padx=60, pady=8)

        # ── Sol Kart: Kayitli Kisi Sec ───────────────────────────────────────
        sol = tk.Frame(
            govde, bg=BG_KART, padx=20, pady=18,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        sol.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(
            sol,
            text="Kayıtlı Kişiler",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        ).pack(anchor="w", pady=(0, 8))

        arama_cubugu_olustur(sol, self._arama_var, bg=BG_KART).pack(
            fill="x", pady=(0, 8)
        )

        self.hasta_listbox = tk.Listbox(
            sol,
            font=("Segoe UI", 11),
            fg=RENK_METIN,
            bg=BG_PANEL,
            selectbackground=RENK_MAVI,
            selectforeground=RENK_BEYAZ,
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=RENK_CIZGI,
            exportselection=False,
            height=9,
        )
        self.hasta_listbox.pack(fill="both", expand=True, pady=(0, 10))
        self.hasta_listbox.bind("<<ListboxSelect>>", self._hasta_secildi)
        self.hasta_listbox.bind("<Double-Button-1>", lambda _e: self._kisi_guncelle())

        self.secili_etiket = tk.Label(
            sol,
            text="Seçili kişi: Henüz seçilmedi",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_MAVI,
            bg=BG_KART,
            anchor="w",
        )
        self.secili_etiket.pack(fill="x", pady=(0, 8))

        sol_butonlar = tk.Frame(sol, bg=BG_KART)
        sol_butonlar.pack(fill="x")

        tk.Button(
            sol_butonlar,
            text="✏️  Seçili Kişiyi Güncelle",
            font=("Segoe UI", 9, "bold"),
            fg=RENK_MAVI,
            bg=BG_PANEL,
            activebackground=RENK_PASIF,
            activeforeground=RENK_MAVI_KOY,
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._kisi_guncelle,
        ).pack(side="left")

        tk.Button(
            sol_butonlar,
            text="🗑️  Seçili Kişiyi Sil",
            font=("Segoe UI", 9, "bold"),
            fg=RENK_KIRMIZI,
            bg="#FEE2E2",
            activebackground="#FECACA",
            activeforeground=RENK_KIRMIZI,
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._kisi_sil,
        ).pack(side="right")

        # ── Sag Kart: Yeni Kisi Ekle ─────────────────────────────────────────
        sag = tk.Frame(
            govde, bg=BG_KART, padx=20, pady=18, width=360,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        sag.pack(side="right", fill="y", padx=(12, 0))
        sag.pack_propagate(False)

        tk.Label(
            sag,
            text="Yeni Kişi Ekle",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        ).pack(anchor="w", pady=(0, 12))

        self.yeni_form = kisi_form_olustur(sag, bg=BG_KART, varsayilan_boy="170")

        tk.Button(
            sag,
            text="➕  Kişiyi Ekle ve Seç",
            font=("Segoe UI", 11, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_VURGU,
            activebackground=RENK_VURGU_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self._kisi_ekle,
        ).pack(fill="x", pady=(6, 0))

        # ── Alt Butonlar ─────────────────────────────────────────────────────
        alt = tk.Frame(self, bg=BG_KOYU)
        alt.pack(pady=24)

        tk.Button(
            alt,
            text="🎥  Seçili Kişiyle Canlı Analiz Başlat",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_MAVI,
            activebackground=RENK_MAVI_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=24,
            pady=12,
            cursor="hand2",
            command=self._analizi_baslat,
        ).pack(side="left", padx=10)

        tk.Button(
            alt,
            text="📋  Geçmiş Seanslar",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
            activebackground=RENK_PASIF,
            activeforeground=RENK_METIN,
            relief="flat",
            highlightthickness=1,
            highlightbackground=RENK_CIZGI,
            padx=24,
            pady=12,
            cursor="hand2",
            command=lambda: self.ekran_goster("gecmis", hasta_id=self.secili_hasta_id),
        ).pack(side="left", padx=10)

    def _filtre_kilidi_ayarla(self, durum):
        self._filtre_guncelleniyor = durum

    def _hastalari_yukle(self, secilecek_id=None):
        self._hastalar = hasta_listele()
        secim_icin_arama_kontrol(
            self._hastalar, secilecek_id, self._arama_var, self._filtre_kilidi_ayarla
        )
        self._listeyi_yenile(secilecek_id=secilecek_id)

    def _arama_degisti(self, *_args):
        if self._filtre_guncelleniyor:
            return
        self._listeyi_yenile(secilecek_id=self.secili_hasta_id)

    def _listeyi_yenile(self, secilecek_id=None):
        self._gorunen_hastalar = hastalari_filtrele(self._hastalar, self._arama_var.get())
        self.hasta_listbox.delete(0, "end")
        secilecek_indeks = None

        for i, h in enumerate(self._gorunen_hastalar):
            self.hasta_listbox.insert(
                "end", f"  {h['ad_soyad']}  ({boy_metni_formatla(h['boy_cm'])} cm)"
            )
            if secilecek_id is not None and h["id"] == secilecek_id:
                secilecek_indeks = i

        if secilecek_indeks is None and self._gorunen_hastalar:
            secilecek_indeks = 0

        if secilecek_indeks is not None:
            self.hasta_listbox.selection_set(secilecek_indeks)
            self.hasta_listbox.see(secilecek_indeks)
            self._secimi_guncelle(secilecek_indeks)
        else:
            self.secili_hasta_id = None
            if self._hastalar:
                self.secili_etiket.config(text="Seçili kişi: Aramayla eşleşen kişi yok")
            else:
                self.secili_etiket.config(text="Seçili kişi: Henüz kayıtlı kişi yok (sağdan ekleyin)")

    def _hasta_secildi(self, _event):
        sec = self.hasta_listbox.curselection()
        if sec:
            self._secimi_guncelle(sec[0])

    def _secimi_guncelle(self, indeks):
        h = self._gorunen_hastalar[indeks]
        self.secili_hasta_id = h["id"]
        self.secili_etiket.config(text=f"Seçili kişi: {h['ad_soyad']}  ·  {kisi_ozet_metni(h)}")

    def _secili_hasta_bul(self):
        return secili_hastayi_bul(
            self._hastalar, self._gorunen_hastalar, self.secili_hasta_id, self.hasta_listbox
        )

    def _kisi_ekle(self):
        sonuc = kisi_form_dogrula(
            self.yeni_form["ad"].get(),
            self.yeni_form["boy"].get(),
            self.yeni_form["yas"].get(),
            parent=self,
        )
        if not sonuc:
            return
        ad, yas, boy_cm = sonuc
        yeni_id = hasta_ekle(ad, yas, self.yeni_form["cinsiyet"].get(), boy_cm)
        self.yeni_form["ad"].delete(0, "end")
        self.yeni_form["yas"].delete(0, "end")
        self._hastalari_yukle(secilecek_id=yeni_id)

    def _kisi_guncelle(self):
        kisi_duzenleme_ac(
            self,
            self._secili_hasta_bul(),
            on_kaydet=lambda hid: self._hastalari_yukle(secilecek_id=hid),
        )

    def _kisi_sil(self):
        kisi_silme_uygula(self, self._secili_hasta_bul(), on_silindi=self._hastalari_yukle)

    def _analizi_baslat(self):
        if not self.secili_hasta_id:
            messagebox.showwarning(
                "Kişi Seçilmedi",
                "Lütfen önce listeden bir kişi seçin veya sağ taraftan yeni kişi ekleyin.",
                parent=self,
            )
            return
        self.ekran_goster("canli_analiz", hasta_id=self.secili_hasta_id)
