"""
Postur Analizi - Rapor Ekrani (Pastel Fizyoterapi Yesili)
Seans sonuclari ve uzman notu burada gosterilir / duzenlenir.
"""
import tkinter as tk
from tkinter import messagebox
from assets.styles import (
    BG_KOYU, BG_KART, BG_PANEL, RENK_METIN, RENK_METIN_2,
    RENK_MAVI, RENK_MAVI_KOY, RENK_PASIF, RENK_CIZGI, RENK_BEYAZ, RENK_KIRMIZI,
    UYARI_RENKLER, UYARI_IKONLAR, UYARI_ETIKETLER,
    YON_ADLARI, yon_sirala, yon_listesi_metni
)
from core.alert_system import ESIKLER
from database.db_manager import (
    seans_getir, seans_olcumler, seans_guncelle, hasta_getir, seans_sil
)
from utils.ui_helpers import kaydirilabilir_cerceve_olustur


class RaporEkrani(tk.Frame):
    def __init__(self, parent, ekran_goster, seans_id=None, **kwargs):
        super().__init__(parent, bg=BG_KOYU, **kwargs)
        self.ekran_goster = ekran_goster
        self.seans_id = seans_id
        # Geri tusu ayni kisinin seans listesine donsun diye hasta_id'yi baslangicta al
        self.hasta_id = None
        if seans_id:
            seans = seans_getir(seans_id)
            if seans:
                self.hasta_id = seans["hasta_id"]
        self._arayuz_olustur()
        if seans_id:
            self._verileri_yukle()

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
            command=self._geri_don,
        ).pack(side="left")

        tk.Label(
            ust,
            text="Seans Raporu",
            font=("Segoe UI", 14, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        ).pack(side="left", padx=20)

        tk.Button(
            ust,
            text="🗑️  Raporu Sil",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_KIRMIZI,
            bg="#FEE2E2",
            activebackground="#FECACA",
            activeforeground=RENK_KIRMIZI,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=self._raporu_sil,
        ).pack(side="right", padx=16)

        # Icerik (alt kisim once side='bottom' ile sabitlenir, olcumler ortada esnek kayar)
        icerik = tk.Frame(self, bg=BG_KOYU)
        icerik.pack(fill="both", expand=True, padx=32, pady=18)

        self.bilgi_etiket = tk.Label(
            icerik,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg=RENK_MAVI,
            bg=BG_KOYU,
        )
        self.bilgi_etiket.pack(side="top", anchor="w", pady=(0, 10))

        # Uzman notu alani (altta sabit)
        not_alani = tk.Frame(icerik, bg=BG_KOYU)
        not_alani.pack(side="bottom", fill="x", pady=(12, 0))

        tk.Label(
            not_alani,
            text="Uzman Notu",
            font=("Segoe UI", 12, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
        ).pack(anchor="w", pady=(0, 4))

        self.uzman_notu = tk.Text(
            not_alani,
            height=4,
            font=("Segoe UI", 11),
            fg=RENK_METIN,
            bg=BG_KART,
            insertbackground=RENK_METIN,
            relief="flat",
            highlightthickness=1,
            highlightbackground=RENK_CIZGI,
            padx=12,
            pady=8,
        )
        self.uzman_notu.pack(fill="x")

        tk.Button(
            not_alani,
            text="💾  Kaydet",
            font=("Segoe UI", 12, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_MAVI,
            activebackground=RENK_MAVI_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=20,
            pady=9,
            cursor="hand2",
            command=self._kaydet,
        ).pack(anchor="e", pady=(10, 0))

        # Olcum listesi (gorunumlere gore gruplu ve kaydirilabilir)
        tk.Label(
            icerik,
            text="Ölçüm Sonuçları",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KOYU,
        ).pack(side="top", anchor="w", pady=(0, 6))

        olcum_dis = tk.Frame(
            icerik, bg=BG_KART,
            highlightbackground=RENK_CIZGI, highlightthickness=1
        )
        olcum_dis.pack(fill="both", expand=True)

        olcum_scroll, self.olcum_cerceve = kaydirilabilir_cerceve_olustur(
            olcum_dis, bg=BG_KART
        )
        olcum_scroll.pack(fill="both", expand=True, padx=10, pady=8)

    def _verileri_yukle(self):
        """Veritabanindan seans verilerini ceker ve gorunum bazli gruplayarak gosterir."""
        olcumler = seans_olcumler(self.seans_id)
        gruplar = {}
        for o in olcumler:
            gruplar.setdefault(o["yon"], []).append(o)

        sirali_yonler = yon_sirala(gruplar.keys())
        if not sirali_yonler:
            tk.Label(
                self.olcum_cerceve,
                text="Bu seansa ait ölçüm kaydı bulunamadı.",
                font=("Segoe UI", 11),
                fg=RENK_METIN_2,
                bg=BG_KART,
            ).pack(anchor="w", pady=8)
        else:
            for idx, yon_adi in enumerate(sirali_yonler):
                yon_baslik = f"{YON_ADLARI.get(yon_adi, yon_adi.upper())} Görünüm"
                baslik_kutu = tk.Frame(self.olcum_cerceve, bg=BG_PANEL, padx=8, pady=4)
                baslik_kutu.pack(fill="x", pady=(0 if idx == 0 else 10, 4))

                tk.Label(
                    baslik_kutu,
                    text=yon_baslik,
                    font=("Segoe UI", 10, "bold"),
                    fg=RENK_MAVI,
                    bg=BG_PANEL,
                ).pack(anchor="w")

                for o in gruplar[yon_adi]:
                    sev = o["uyari_seviyesi"]
                    renk = UYARI_RENKLER.get(sev, RENK_METIN)
                    ikon = UYARI_IKONLAR.get(sev, "•")
                    etiket = UYARI_ETIKETLER.get(sev, sev.upper())
                    tam_ad = ESIKLER.get(o["metrik"], {}).get("tam_ad", o["metrik"])

                    satir = tk.Frame(self.olcum_cerceve, bg=BG_KART)
                    satir.pack(fill="x", padx=6, pady=3)

                    tk.Label(
                        satir,
                        text=tam_ad,
                        font=("Segoe UI", 10, "bold"),
                        fg=RENK_METIN,
                        bg=BG_KART,
                        width=24,
                        anchor="w",
                    ).pack(side="left")

                    tk.Label(
                        satir,
                        text=f"{o['deger']:7.2f} {o['birim']}",
                        font=("Consolas", 10),
                        fg=RENK_METIN_2,
                        bg=BG_KART,
                        anchor="w",
                    ).pack(side="left", padx=(8, 0))

                    tk.Label(
                        satir,
                        text=f"{ikon} {etiket}",
                        font=("Segoe UI", 10, "bold"),
                        fg=renk,
                        bg=BG_KART,
                    ).pack(side="right", padx=6)

        seans = seans_getir(self.seans_id)
        if seans:
            h = hasta_getir(seans["hasta_id"])
            if h:
                boy_metni = f"{int(h['boy_cm'])} cm" if h["boy_cm"] else "Boy belirtilmedi"
                hasta_bilgi = f"{h['ad_soyad']} ({boy_metni})"
            else:
                hasta_bilgi = "Bilinmeyen Kişi"
            yon_ek = f"   |   Görünümler: {yon_listesi_metni(sirali_yonler)}" if sirali_yonler else ""
            self.bilgi_etiket.config(
                text=f"Kişi: {hasta_bilgi}   |   Tarih: {seans['tarih']}{yon_ek}"
            )
            if seans["uzman_notu"]:
                self.uzman_notu.insert("1.0", seans["uzman_notu"])

    def _geri_don(self):
        """Ayni kisinin secili oldugu Gecmis Seanslar ekranina doner."""
        self.ekran_goster("gecmis", hasta_id=self.hasta_id)

    def _raporu_sil(self):
        if not self.seans_id:
            return
        onay = messagebox.askyesno(
            "Raporu Sil",
            "Bu rapor ve tüm ölçümleri kalıcı olarak silinsin mi?"
        )
        if onay:
            seans_sil(self.seans_id)
            self.ekran_goster("gecmis", hasta_id=self.hasta_id)

    def _kaydet(self):
        """Uzman notunu veritabanina kaydeder."""
        if self.seans_id:
            not_metni = self.uzman_notu.get("1.0", "end").strip()
            seans_guncelle(self.seans_id, uzman_notu=not_metni)
            messagebox.showinfo("Başarılı", "Uzman notu kaydedildi.")
