"""
Postur Analizi - Rapor Ekrani
Seans sonuclari ve uzman notu burada gosterilir / duzenlenir.
"""
import tkinter as tk
from assets.styles import BG_KOYU, RENK_METIN, BG_KART
from database.db_manager import seans_getir, seans_olcumler, seans_guncelle


class RaporEkrani(tk.Frame):
    def __init__(self, parent, ekran_goster, seans_id=None, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self.seans_id = seans_id
        self._arayuz_olustur()
        if seans_id:
            self._verileri_yukle()

    def _arayuz_olustur(self):
        # Ust bar
        ust = tk.Frame(self, bg=BG_KART, height=50)
        ust.pack(fill="x")

        tk.Button(
            ust,
            text="← Geri",
            font=("Helvetica", 11),
            fg=RENK_METIN,
            bg=BG_KART,
            relief="flat",
            padx=16,
            pady=10,
            cursor="hand2",
            command=lambda: self.ekran_goster("gecmis"),
        ).pack(side="left")

        tk.Label(
            ust,
            text="Seans Raporu",
            font=("Helvetica", 14, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        ).pack(side="left", padx=20)

        # Icerik
        icerik = tk.Frame(self, bg=BG_KOYU)
        icerik.pack(fill="both", expand=True, padx=24, pady=20)

        # Olcum listesi
        tk.Label(
            icerik,
            text="Ölçüm Sonuçları",
            font=("Helvetica", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
        ).pack(anchor="w", pady=(0, 8))

        self.olcum_cerceve = tk.Frame(icerik, bg=BG_KART)
        self.olcum_cerceve.pack(fill="x", pady=(0, 20))

        # Uzman notu
        tk.Label(
            icerik,
            text="Uzman Notu",
            font=("Helvetica", 12, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
        ).pack(anchor="w", pady=(0, 4))

        self.uzman_notu = tk.Text(
            icerik,
            height=5,
            font=("Helvetica", 11),
            fg=RENK_METIN,
            bg=BG_KART,
            insertbackground=RENK_METIN,
            relief="flat",
            padx=10,
            pady=8,
        )
        self.uzman_notu.pack(fill="x")

        tk.Button(
            icerik,
            text="💾  Kaydet",
            font=("Helvetica", 12),
            fg=RENK_METIN,
            bg="#15803D",
            activebackground="#166534",
            activeforeground=RENK_METIN,
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
            command=self._kaydet,
        ).pack(anchor="e", pady=12)

    def _verileri_yukle(self):
        """Veritabanindan seans verilerini ceker ve gosterir."""
        olcumler = seans_olcumler(self.seans_id)
        for o in olcumler:
            satir = tk.Label(
                self.olcum_cerceve,
                text=f"  {o['yon'].upper():4}  |  {o['metrik']:15}  |  "
                     f"{o['deger']:7.2f} {o['birim']:7}  |  {o['uyari_seviyesi'].upper()}",
                font=("Courier", 11),
                fg=RENK_METIN,
                bg=BG_KART,
                anchor="w",
            )
            satir.pack(fill="x", padx=12, pady=2)

        seans = seans_getir(self.seans_id)
        if seans and seans["uzman_notu"]:
            self.uzman_notu.insert("1.0", seans["uzman_notu"])

    def _kaydet(self):
        """Uzman notunu veritabanina kaydeder."""
        if self.seans_id:
            not_metni = self.uzman_notu.get("1.0", "end").strip()
            seans_guncelle(self.seans_id, uzman_notu=not_metni)
