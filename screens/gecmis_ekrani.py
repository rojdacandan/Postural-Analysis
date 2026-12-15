"""
Postur Analizi - Gecmis Seanslar Ekrani (Pastel Fizyoterapi Yesili)
Hasta listesi ve gecmis seans kayitlari burada gosterilir.
Kisi guncelleme, kisi silme ve rapor (seans) silme islemleri de buradan yapilabilir.
"""
import tkinter as tk
from tkinter import messagebox
from assets.styles import (
    BG_KOYU, BG_KART, BG_PANEL, RENK_METIN, RENK_METIN_2,
    RENK_MAVI, RENK_MAVI_KOY, RENK_PASIF, RENK_CIZGI, RENK_BEYAZ, RENK_KIRMIZI,
    yon_listesi_metni
)
from database.db_manager import hasta_listele, hasta_seanslar, seans_sil
from utils.ui_helpers import kaydirilabilir_cerceve_olustur
from screens.kisi_yonetimi import (
    arama_cubugu_olustur,
    boy_metni_formatla,
    hastalari_filtrele,
    kisi_duzenleme_ac,
    kisi_ozet_metni,
    kisi_silme_uygula,
    secili_hastayi_bul,
    secim_icin_arama_kontrol,
)


class GecmisEkrani(tk.Frame):
    def __init__(self, parent, ekran_goster, hasta_id=None, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self._hastalar = []
        self._gorunen_hastalar = []
        self.secili_hasta = None
        self._filtre_guncelleniyor = False
        self._arama_var = tk.StringVar()
        self._arama_var.trace_add("write", self._arama_degisti)
        self._arayuz_olustur()
        self._hastalari_yukle(secilecek_id=hasta_id)

    def _arayuz_olustur(self):
        # Ust bar
        ust = tk.Frame(
            self, bg=BG_KART, height=52,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        ust.pack(fill="x")

        tk.Button(
            ust,
            text="← Ana Ekran",
            font=("Segoe UI", 11, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
            activebackground=RENK_PASIF,
            activeforeground=RENK_METIN,
            relief="flat",
            padx=16,
            pady=10,
            cursor="hand2",
            command=lambda: self.ekran_goster("ana", hasta_id=self.secili_hasta),
        ).pack(side="left")

        tk.Label(
            ust,
            text="Geçmiş Seanslar",
            font=("Segoe UI", 14, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        ).pack(side="left", padx=20)

        # Icerik: sol hasta listesi, sag seans listesi
        icerik = tk.Frame(self, bg=BG_KOYU)
        icerik.pack(fill="both", expand=True, padx=24, pady=20)

        # Sol: hasta listesi
        sol = tk.Frame(
            icerik, bg=BG_KART, width=290,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        sol.pack(side="left", fill="y")
        sol.pack_propagate(False)

        tk.Label(
            sol,
            text="Kayıtlı Kişiler",
            font=("Segoe UI", 12, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        ).pack(pady=(16, 8))

        arama_cubugu_olustur(sol, self._arama_var, bg=BG_KART).pack(
            fill="x", padx=10, pady=(0, 8)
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
        )
        self.hasta_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.hasta_listbox.bind("<<ListboxSelect>>", self._hasta_secildi)
        self.hasta_listbox.bind("<Double-Button-1>", lambda _e: self._kisi_guncelle())

        sol_butonlar = tk.Frame(sol, bg=BG_KART)
        sol_butonlar.pack(fill="x", padx=10, pady=(0, 12))

        tk.Button(
            sol_butonlar,
            text="✏️  Güncelle",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_MAVI,
            bg=BG_PANEL,
            activebackground=RENK_PASIF,
            activeforeground=RENK_MAVI_KOY,
            relief="flat",
            pady=6,
            cursor="hand2",
            command=self._kisi_guncelle,
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))

        tk.Button(
            sol_butonlar,
            text="🗑️  Sil",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_KIRMIZI,
            bg="#FEE2E2",
            activebackground="#FECACA",
            activeforeground=RENK_KIRMIZI,
            relief="flat",
            pady=6,
            cursor="hand2",
            command=self._kisi_sil,
        ).pack(side="right", fill="x", expand=True, padx=(4, 0))

        # Sag: seans listesi
        sag = tk.Frame(icerik, bg=BG_KOYU)
        sag.pack(side="right", fill="both", expand=True, padx=(20, 0))

        sag_ust = tk.Frame(sag, bg=BG_KOYU)
        sag_ust.pack(fill="x", pady=(0, 10))

        sag_baslik_grup = tk.Frame(sag_ust, bg=BG_KOYU)
        sag_baslik_grup.pack(side="left", fill="x", expand=True)

        self.seans_baslik = tk.Label(
            sag_baslik_grup,
            text="Seanslar",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
            anchor="w",
        )
        self.seans_baslik.pack(anchor="w")

        self.hasta_ozet_etiket = tk.Label(
            sag_baslik_grup,
            text="",
            font=("Segoe UI", 10),
            fg=RENK_METIN_2,
            bg=BG_KOYU,
            anchor="w",
        )
        self.hasta_ozet_etiket.pack(anchor="w")

        self.yeni_analiz_btn = tk.Button(
            sag_ust,
            text="🎥  Yeni Analiz",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_MAVI,
            activebackground=RENK_MAVI_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self._analizi_baslat,
        )

        seans_scroll, self.seans_cerceve = kaydirilabilir_cerceve_olustur(sag, bg=BG_KOYU)
        seans_scroll.pack(fill="both", expand=True)

    def _filtre_kilidi_ayarla(self, durum):
        self._filtre_guncelleniyor = durum

    def _hastalari_yukle(self, secilecek_id=None):
        """Veritabanindan hastalari ceker ve listeler."""
        self._hastalar = hasta_listele()
        secim_icin_arama_kontrol(
            self._hastalar, secilecek_id, self._arama_var, self._filtre_kilidi_ayarla
        )
        self._listeyi_yenile(secilecek_id=secilecek_id)

    def _arama_degisti(self, *_args):
        if self._filtre_guncelleniyor:
            return
        self._listeyi_yenile(secilecek_id=self.secili_hasta)

    def _listeyi_yenile(self, secilecek_id=None):
        self._gorunen_hastalar = hastalari_filtrele(self._hastalar, self._arama_var.get())
        self.hasta_listbox.delete(0, "end")
        secilecek_indeks = None
        for i, h in enumerate(self._gorunen_hastalar):
            self.hasta_listbox.insert(
                "end", f"  {h['ad_soyad']} ({boy_metni_formatla(h['boy_cm'])} cm)"
            )
            if secilecek_id is not None and h["id"] == secilecek_id:
                secilecek_indeks = i

        self._seanslari_temizle()
        self.secili_hasta = None
        self.seans_baslik.config(text="Seanslar")
        self.hasta_ozet_etiket.config(text="")
        self.yeni_analiz_btn.pack_forget()

        if secilecek_indeks is not None:
            self.hasta_listbox.selection_set(secilecek_indeks)
            self.hasta_listbox.see(secilecek_indeks)
            self._seanslari_goster(self._gorunen_hastalar[secilecek_indeks])
        else:
            bos_mesaj = (
                "Aramayla eşleşen kişi bulunamadı."
                if self._hastalar and self._arama_var.get().strip()
                else "Seanslarını görmek için soldan bir kişi seçin."
            )
            tk.Label(
                self.seans_cerceve,
                text=bos_mesaj,
                fg=RENK_METIN_2,
                bg=BG_KOYU,
                font=("Segoe UI", 11),
            ).pack(anchor="w", pady=8)

    def _hasta_secildi(self, _event):
        """Secili hastanin seanslarini gosterir."""
        sec = self.hasta_listbox.curselection()
        if not sec:
            return
        self._seanslari_goster(self._gorunen_hastalar[sec[0]])

    def _secili_hasta_bul(self):
        return secili_hastayi_bul(
            self._hastalar, self._gorunen_hastalar, self.secili_hasta, self.hasta_listbox
        )

    def _seanslari_temizle(self):
        for w in self.seans_cerceve.winfo_children():
            w.destroy()

    def _seanslari_goster(self, hasta):
        self.secili_hasta = hasta["id"]
        seanslar = hasta_seanslar(hasta["id"])
        self.seans_baslik.config(text=f"Seanslar — {hasta['ad_soyad']}")
        self.hasta_ozet_etiket.config(
            text=f"{kisi_ozet_metni(hasta)}  ·  {len(seanslar)} kayıt"
        )
        if self.yeni_analiz_btn.winfo_manager() != "pack":
            self.yeni_analiz_btn.pack(side="right")
        self._seanslari_temizle()

        if not seanslar:
            tk.Label(
                self.seans_cerceve,
                text="Bu kişiye ait seans kaydı yok.",
                fg=RENK_METIN_2,
                bg=BG_KOYU,
                font=("Segoe UI", 11),
            ).pack(anchor="w", pady=8)
            return

        for s in seanslar:
            satir = tk.Frame(
                self.seans_cerceve, bg=BG_KART, pady=6, padx=8,
                highlightbackground=RENK_CIZGI, highlightthickness=1
            )
            satir.pack(fill="x", pady=4)

            ham_yonler = s["yonler"].split(",") if "yonler" in s.keys() and s["yonler"] else []
            yon_metni = yon_listesi_metni(ham_yonler)
            baslik_metni = f"  📅 {s['tarih']}   ·   {yon_metni}" if yon_metni else f"  📅 {s['tarih']}"

            tk.Label(
                satir,
                text=baslik_metni,
                font=("Segoe UI", 11),
                fg=RENK_METIN,
                bg=BG_KART,
            ).pack(side="left", padx=8)

            tk.Button(
                satir,
                text="🗑️ Sil",
                font=("Segoe UI", 10, "bold"),
                fg=RENK_KIRMIZI,
                bg="#FEE2E2",
                activebackground="#FECACA",
                activeforeground=RENK_KIRMIZI,
                relief="flat",
                padx=10,
                pady=5,
                cursor="hand2",
                command=lambda sid=s["id"], t=s["tarih"]: self._seans_sil(sid, t),
            ).pack(side="right", padx=(4, 8))

            tk.Button(
                satir,
                text="Raporu Gör →",
                font=("Segoe UI", 10, "bold"),
                fg=RENK_BEYAZ,
                bg=RENK_MAVI,
                activebackground=RENK_MAVI_KOY,
                activeforeground=RENK_BEYAZ,
                relief="flat",
                padx=12,
                pady=5,
                cursor="hand2",
                command=lambda sid=s["id"]: self.ekran_goster("rapor", seans_id=sid),
            ).pack(side="right", padx=4)

    def _analizi_baslat(self):
        if self.secili_hasta:
            self.ekran_goster("canli_analiz", hasta_id=self.secili_hasta)

    def _seans_sil(self, seans_id, tarih):
        onay = messagebox.askyesno(
            "Raporu Sil",
            f"{tarih} tarihli rapor ve ölçümleri kalıcı olarak silinsin mi?",
            parent=self,
        )
        if onay:
            hasta_id = self.secili_hasta
            seans_sil(seans_id)
            self._hastalari_yukle(secilecek_id=hasta_id)

    def _kisi_guncelle(self):
        kisi_duzenleme_ac(
            self,
            self._secili_hasta_bul(),
            on_kaydet=lambda hid: self._hastalari_yukle(secilecek_id=hid),
        )

    def _kisi_sil(self):
        kisi_silme_uygula(self, self._secili_hasta_bul(), on_silindi=self._hastalari_yukle)
