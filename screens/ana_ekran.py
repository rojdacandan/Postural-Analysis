"""
Postur Analizi - Ana Ekran (Pastel Fizyoterapi Yesili)
Uygulamanin giris ekrani. Hasta secimi, yeni hasta ekleme ve navigasyon buradan yapilir.
"""
import tkinter as tk
from tkinter import messagebox
from assets.styles import (
    BG_KOYU, BG_KART, BG_PANEL, RENK_METIN, RENK_METIN_2,
    RENK_MAVI, RENK_MAVI_KOY, RENK_VURGU, RENK_VURGU_KOY,
    RENK_PASIF, RENK_CIZGI, RENK_BEYAZ, RENK_KIRMIZI
)
from database.db_manager import hasta_listele, hasta_ekle, hasta_sil


class AnaEkran(tk.Frame):
    def __init__(self, parent, ekran_goster, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self._hastalar = []
        self.secili_hasta_id = None
        self._arayuz_olustur()
        self._hastalari_yukle()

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
            height=10,
        )
        self.hasta_listbox.pack(fill="both", expand=True, pady=(0, 10))
        self.hasta_listbox.bind("<<ListboxSelect>>", self._hasta_secildi)

        sol_alt = tk.Frame(sol, bg=BG_KART)
        sol_alt.pack(fill="x")

        self.secili_etiket = tk.Label(
            sol_alt,
            text="Seçili kişi: Henüz seçilmedi",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_MAVI,
            bg=BG_KART,
        )
        self.secili_etiket.pack(side="left")

        tk.Button(
            sol_alt,
            text="🗑️ Seçili Kişiyi Sil",
            font=("Segoe UI", 9, "bold"),
            fg=RENK_KIRMIZI,
            bg="#FEE2E2",
            activebackground="#FECACA",
            activeforeground=RENK_KIRMIZI,
            relief="flat",
            padx=10,
            pady=4,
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

        # Ad Soyad
        tk.Label(sag, text="Ad Soyad *", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=BG_KART).pack(anchor="w")
        self.giris_ad = tk.Entry(
            sag, font=("Segoe UI", 11), fg=RENK_METIN, bg=BG_PANEL,
            insertbackground=RENK_METIN, relief="flat",
            highlightthickness=1, highlightbackground=RENK_CIZGI
        )
        self.giris_ad.pack(fill="x", ipady=6, pady=(2, 10))

        # Boy (cm)
        tk.Label(sag, text="Boy (cm) *", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=BG_KART).pack(anchor="w")
        self.giris_boy = tk.Entry(
            sag, font=("Segoe UI", 11), fg=RENK_METIN, bg=BG_PANEL,
            insertbackground=RENK_METIN, relief="flat",
            highlightthickness=1, highlightbackground=RENK_CIZGI
        )
        self.giris_boy.insert(0, "170")
        self.giris_boy.pack(fill="x", ipady=6, pady=(2, 10))

        # Yas
        tk.Label(sag, text="Yaş (isteğe bağlı)", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=BG_KART).pack(anchor="w")
        self.giris_yas = tk.Entry(
            sag, font=("Segoe UI", 11), fg=RENK_METIN, bg=BG_PANEL,
            insertbackground=RENK_METIN, relief="flat",
            highlightthickness=1, highlightbackground=RENK_CIZGI
        )
        self.giris_yas.pack(fill="x", ipady=6, pady=(2, 10))

        # Cinsiyet
        tk.Label(sag, text="Cinsiyet", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=BG_KART).pack(anchor="w")
        self.cinsiyet_var = tk.StringVar(value="Kadın")
        cins_cerceve = tk.Frame(sag, bg=BG_KART)
        cins_cerceve.pack(fill="x", pady=(4, 14))
        for secenek in ("Kadın", "Erkek", "Belirtilmedi"):
            tk.Radiobutton(
                cins_cerceve,
                text=secenek,
                variable=self.cinsiyet_var,
                value=secenek,
                font=("Segoe UI", 10),
                fg=RENK_METIN,
                bg=BG_KART,
                selectcolor=BG_PANEL,
                activebackground=BG_KART,
                activeforeground=RENK_METIN,
            ).pack(side="left", padx=(0, 10))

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
            command=lambda: self.ekran_goster("gecmis"),
        ).pack(side="left", padx=10)

    def _hastalari_yukle(self, secilecek_id=None):
        self._hastalar = hasta_listele()
        self.hasta_listbox.delete(0, "end")
        secilecek_indeks = None

        for i, h in enumerate(self._hastalar):
            boy = int(h["boy_cm"]) if h["boy_cm"] else 170
            self.hasta_listbox.insert("end", f"  {h['ad_soyad']}  ({boy} cm)")
            if secilecek_id and h["id"] == secilecek_id:
                secilecek_indeks = i

        if secilecek_indeks is None and self._hastalar:
            secilecek_indeks = 0

        if secilecek_indeks is not None:
            self.hasta_listbox.selection_set(secilecek_indeks)
            self._secimi_guncelle(secilecek_indeks)
        else:
            self.secili_hasta_id = None
            self.secili_etiket.config(text="Seçili kişi: Henüz kayıtlı kişi yok (sağdan ekleyin)")

    def _hasta_secildi(self, event):
        sec = self.hasta_listbox.curselection()
        if sec:
            self._secimi_guncelle(sec[0])

    def _secimi_guncelle(self, indeks):
        h = self._hastalar[indeks]
        self.secili_hasta_id = h["id"]
        boy = int(h["boy_cm"]) if h["boy_cm"] else 170
        self.secili_etiket.config(text=f"Seçili kişi: {h['ad_soyad']} ({boy} cm)")

    def _kisi_ekle(self):
        ad = self.giris_ad.get().strip()
        if not ad:
            messagebox.showwarning("Eksik Bilgi", "Lütfen kişinin Ad Soyad bilgisini girin.")
            return

        boy_metin = self.giris_boy.get().strip().replace(",", ".")
        try:
            boy_cm = float(boy_metin)
            if not (80 <= boy_cm <= 240):
                raise ValueError
        except ValueError:
            messagebox.showwarning("Geçersiz Boy", "Lütfen boyu cm olarak girin (ör. 165).")
            return

        yas_metin = self.giris_yas.get().strip()
        yas = None
        if yas_metin:
            try:
                yas = int(yas_metin)
            except ValueError:
                messagebox.showwarning("Geçersiz Yaş", "Yaş alanı sayı olmalıdır.")
                return

        yeni_id = hasta_ekle(ad, yas, self.cinsiyet_var.get(), boy_cm)
        self.giris_ad.delete(0, "end")
        self.giris_yas.delete(0, "end")
        self._hastalari_yukle(secilecek_id=yeni_id)

    def _kisi_sil(self):
        if not self.secili_hasta_id:
            messagebox.showwarning("Kişi Seçilmedi", "Lütfen silmek için listeden bir kişi seçin.")
            return
        sec = self.hasta_listbox.curselection()
        ad = self._hastalar[sec[0]]["ad_soyad"] if sec else "Seçili kişi"
        onay = messagebox.askyesno(
            "Kişiyi Sil",
            f"'{ad}' ve bu kişiye ait tüm seans/rapor kayıtları kalıcı olarak silinsin mi?"
        )
        if onay:
            hasta_sil(self.secili_hasta_id)
            self._hastalari_yukle()

    def _analizi_baslat(self):
        if not self.secili_hasta_id:
            messagebox.showwarning(
                "Kişi Seçilmedi",
                "Lütfen önce listeden bir kişi seçin veya sağ taraftan yeni kişi ekleyin."
            )
            return
        self.ekran_goster("canli_analiz", hasta_id=self.secili_hasta_id)
