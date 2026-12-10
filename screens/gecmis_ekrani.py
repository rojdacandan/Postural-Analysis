"""
Postur Analizi - Gecmis Seanslar Ekrani (Pastel Fizyoterapi Yesili)
Hasta listesi ve gecmis seans kayitlari burada gosterilir.
"""
import tkinter as tk
from assets.styles import (
    BG_KOYU, BG_KART, BG_PANEL, RENK_METIN, RENK_METIN_2,
    RENK_MAVI, RENK_MAVI_KOY, RENK_PASIF, RENK_CIZGI, RENK_BEYAZ
)
from database.db_manager import hasta_listele, hasta_seanslar


class GecmisEkrani(tk.Frame):
    def __init__(self, parent, ekran_goster, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self.secili_hasta = None
        self._arayuz_olustur()
        self._hastalari_yukle()

    def _arayuz_olustur(self):
        # Ust bar
        ust = tk.Frame(
            self, bg=BG_KART, height=52,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        ust.pack(fill="x")

        tk.Button(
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
            command=lambda: self.ekran_goster("ana"),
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
            icerik, bg=BG_KART, width=280,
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
        )
        self.hasta_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 12))
        self.hasta_listbox.bind("<<ListboxSelect>>", self._hasta_secildi)

        # Sag: seans listesi
        sag = tk.Frame(icerik, bg=BG_KOYU)
        sag.pack(side="right", fill="both", expand=True, padx=(20, 0))

        tk.Label(
            sag,
            text="Seanslar",
            font=("Segoe UI", 12, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
        ).pack(anchor="w", pady=(0, 8))

        self.seans_cerceve = tk.Frame(sag, bg=BG_KOYU)
        self.seans_cerceve.pack(fill="both", expand=True)

    def _hastalari_yukle(self):
        """Veritabanindan hastalari ceker ve listeler."""
        self._hastalar = hasta_listele()
        self.hasta_listbox.delete(0, "end")
        for h in self._hastalar:
            boy = int(h["boy_cm"]) if h["boy_cm"] else 170
            self.hasta_listbox.insert("end", f"  {h['ad_soyad']} ({boy} cm)")

    def _hasta_secildi(self, event):
        """Secili hastanin seanslarini gosterir."""
        sec = self.hasta_listbox.curselection()
        if not sec:
            return
        hasta = self._hastalar[sec[0]]
        self.secili_hasta = hasta["id"]

        # Eski seans satirlarini temizle
        for w in self.seans_cerceve.winfo_children():
            w.destroy()

        seanslar = hasta_seanslar(hasta["id"])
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

            tk.Label(
                satir,
                text=f"  📅 {s['tarih']}",
                font=("Segoe UI", 11),
                fg=RENK_METIN,
                bg=BG_KART,
            ).pack(side="left", padx=8)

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
            ).pack(side="right", padx=8)
