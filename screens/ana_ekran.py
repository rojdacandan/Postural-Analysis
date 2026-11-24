"""
Postur Analizi - Ana Ekran
Uygulamanin giris ekrani. Hasta secimi ve navigasyon buradan yapilir.
"""
import tkinter as tk
from tkinter import font as tkfont
from assets.styles import BG_KOYU, RENK_METIN, BG_KART


class AnaEkran(tk.Frame):
    def __init__(self, parent, ekran_goster, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self._arayuz_olustur()

    def _arayuz_olustur(self):
        # Baslik
        baslik = tk.Label(
            self,
            text="Postür Analizi",
            font=("Helvetica", 28, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
        )
        baslik.pack(pady=(60, 10))

        alt_baslik = tk.Label(
            self,
            text="Uzman Postür Değerlendirme Sistemi",
            font=("Helvetica", 13),
            fg="#94A3B8",
            bg=BG_KOYU,
        )
        alt_baslik.pack(pady=(0, 50))

        # Butonlar
        buton_bilgi = [
            ("🎥  Canlı Analiz Başlat",   "canli_analiz"),
            ("📋  Geçmiş Seanslar",        "gecmis"),
        ]

        for metin, hedef in buton_bilgi:
            btn = tk.Button(
                self,
                text=metin,
                font=("Helvetica", 14),
                fg=RENK_METIN,
                bg=BG_KART,
                activebackground="#334155",
                activeforeground=RENK_METIN,
                relief="flat",
                padx=30,
                pady=14,
                cursor="hand2",
                command=lambda h=hedef: self.ekran_goster(h),
            )
            btn.pack(pady=8, ipadx=20)
