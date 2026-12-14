"""
Postur Analizi - Giris Noktasi
Uygulamayi baslatir ve ekranlar arasi gecisi yonetir.
"""
import tkinter as tk
from tkinter import messagebox
import sys
import os

# Proje kokunu path'e ekle
PROJE_KOKU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJE_KOKU)

# Windows gorev cubugunda Python yerine ozel uygulama ikonu gorunmesi icin
try:
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("postur.analizi.uygulama")
except Exception:
    pass

from assets.styles import (
    BG_KOYU, RENK_METIN, PENCERE_GENISLIK,
    PENCERE_YUKSEKLIK, PENCERE_BASLIK
)
from database.db_manager import db_baslat


class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()

        # Pencere ayarlari ve ozel ikon
        self.title(PENCERE_BASLIK)
        ikon_yolu = os.path.join(PROJE_KOKU, "assets", "ikon_postur.ico")
        if os.path.exists(ikon_yolu):
            try:
                self.iconbitmap(ikon_yolu)
            except Exception:
                pass
        self.geometry(f"{PENCERE_GENISLIK}x{PENCERE_YUKSEKLIK}")
        self.configure(bg=BG_KOYU)
        self.resizable(True, True)
        self.minsize(900, 600)

        # Ekrani ortala
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - PENCERE_GENISLIK) // 2
        y = (self.winfo_screenheight() - PENCERE_YUKSEKLIK) // 2
        self.geometry(f"{PENCERE_GENISLIK}x{PENCERE_YUKSEKLIK}+{x}+{y}")

        # Aktif ekrani tutan frame
        self.aktif_ekran = None

        # Veritabanini baslat
        db_baslat()

        # Ana ekrani goster
        self.ekran_goster("ana")

    def ekran_goster(self, ekran_adi, **kwargs):
        """Ekranlar arasi gecis yapar."""
        if self.aktif_ekran:
            self.aktif_ekran.destroy()

        if ekran_adi == "ana":
            from screens.ana_ekran import AnaEkran
            self.aktif_ekran = AnaEkran(self, self.ekran_goster, **kwargs)

        elif ekran_adi == "canli_analiz":
            from screens.canli_analiz import CanliAnalizEkrani
            self.aktif_ekran = CanliAnalizEkrani(
                self, self.ekran_goster, **kwargs)

        elif ekran_adi == "rapor":
            from screens.rapor_ekrani import RaporEkrani
            self.aktif_ekran = RaporEkrani(
                self, self.ekran_goster, **kwargs)

        elif ekran_adi == "gecmis":
            from screens.gecmis_ekrani import GecmisEkrani
            self.aktif_ekran = GecmisEkrani(
                self, self.ekran_goster, **kwargs)

        if self.aktif_ekran:
            self.aktif_ekran.pack(fill="both", expand=True)

    def cikis(self):
        if messagebox.askyesno("Cikis", "Uygulamadan cikmak istiyor musunuz?"):
            self.destroy()


if __name__ == "__main__":
    app = Uygulama()
    app.protocol("WM_DELETE_WINDOW", app.cikis)
    app.mainloop()
