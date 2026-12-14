"""
Postur Analizi - Ortak Kisi Yonetimi Yardimcilari
AnaEkran ve GecmisEkrani tarafindan paylasilan kisi formu, arama filtresi,
dogrulama, silme onayi ve Kisi Duzenleme penceresi.
"""
import os
import tkinter as tk
from tkinter import messagebox
from assets.styles import (
    BG_KOYU, BG_KART, BG_PANEL, RENK_METIN, RENK_METIN_2,
    RENK_MAVI, RENK_MAVI_KOY, RENK_PASIF, RENK_CIZGI, RENK_BEYAZ
)
from database.db_manager import hasta_guncelle, hasta_sil

CINSIYET_SECENEKLERI = ("Kadın", "Erkek", "Belirtilmedi")
_IKON_YOLU = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets", "ikon_postur.ico"
)
_TR_KUCUK_TABLO = str.maketrans("İIĞÜŞÖÇ", "iığüşöç")


def _alan_al(kayit, alan, varsayilan=None):
    """sqlite3.Row ve dict nesnelerinden guvenle alan okur."""
    try:
        deger = kayit[alan]
        return varsayilan if deger is None else deger
    except (KeyError, IndexError, TypeError):
        return varsayilan


def _tr_kucuk(metin):
    """Turkce karakterleri koruyarak metni kucuk harfe cevirir."""
    return (metin or "").translate(_TR_KUCUK_TABLO).lower()


def boy_metni_formatla(boy_cm):
    """Boy degerini tam sayiysa ondaliksiz, degilse tek ondalikla gosterir."""
    if not boy_cm or boy_cm <= 0:
        return "170"
    deger = float(boy_cm)
    return str(int(deger)) if deger.is_integer() else f"{deger:.1f}"


def kisi_ozet_metni(hasta):
    """Hastanin boy, yas ve cinsiyet bilgilerini tek satirlik ozete cevirir."""
    parcalar = [f"{boy_metni_formatla(_alan_al(hasta, 'boy_cm', 170))} cm"]
    yas = _alan_al(hasta, "yas")
    if yas is not None:
        parcalar.append(f"{yas} yaş")
    cinsiyet = _alan_al(hasta, "cinsiyet", "")
    if cinsiyet:
        parcalar.append(cinsiyet)
    return " · ".join(parcalar)


def hastalari_filtrele(hastalar, arama_metni):
    """Verilen hasta listesini Turkce karakter uyumlu olarak filtreler."""
    sorgu = _tr_kucuk(arama_metni.strip())
    if not sorgu:
        return list(hastalar)
    return [h for h in hastalar if sorgu in _tr_kucuk(_alan_al(h, "ad_soyad", ""))]


def secili_hastayi_bul(tum_hastalar, gorunen_hastalar, secili_id, listbox):
    """Once secili ID ile, yoksa listbox secimiyle aktif hastayi doner."""
    if secili_id is not None:
        for h in tum_hastalar:
            if h["id"] == secili_id:
                return h
    sec = listbox.curselection()
    if sec and sec[0] < len(gorunen_hastalar):
        return gorunen_hastalar[sec[0]]
    return None


def secim_icin_arama_kontrol(tum_hastalar, secilecek_id, arama_var, filtre_kilidi_ayarla):
    """Secilecek kisi aktif arama filtresi disindaysa aramayi temizler."""
    if secilecek_id is None or not arama_var.get().strip():
        return
    filtreli_idler = {
        h["id"] for h in hastalari_filtrele(tum_hastalar, arama_var.get())
    }
    if secilecek_id not in filtreli_idler:
        filtre_kilidi_ayarla(True)
        try:
            arama_var.set("")
        finally:
            filtre_kilidi_ayarla(False)


def kisi_form_dogrula(ad_metin, boy_metin, yas_metin, parent=None):
    """Kisi ekleme ve guncelleme formlari icin ortak girdi dogrulamasi."""
    ad = (ad_metin or "").strip()
    if not ad:
        messagebox.showwarning(
            "Eksik Bilgi",
            "Lütfen kişinin Ad Soyad bilgisini girin.",
            parent=parent,
        )
        return None

    try:
        boy_cm = float((boy_metin or "").strip().replace(",", "."))
        if not (80 <= boy_cm <= 240):
            raise ValueError
    except ValueError:
        messagebox.showwarning(
            "Geçersiz Boy",
            "Lütfen boyu 80–240 cm aralığında girin (ör. 165).",
            parent=parent,
        )
        return None

    yas_temiz = (yas_metin or "").strip()
    yas = None
    if yas_temiz:
        try:
            yas = int(yas_temiz)
            if not (1 <= yas <= 120):
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Geçersiz Yaş",
                "Yaş alanı 1–120 arasında tam sayı olmalıdır.",
                parent=parent,
            )
            return None

    return ad, yas, boy_cm


def kisi_form_olustur(parent, bg=BG_KART, varsayilan_boy="170"):
    """Ad, boy, yas ve cinsiyet alanlarini olusturup widget sozlugu doner."""
    entry_ayar = dict(
        font=("Segoe UI", 11),
        fg=RENK_METIN,
        bg=BG_PANEL,
        insertbackground=RENK_METIN,
        relief="flat",
        highlightthickness=1,
        highlightbackground=RENK_CIZGI,
    )

    tk.Label(parent, text="Ad Soyad *", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=bg).pack(anchor="w")
    giris_ad = tk.Entry(parent, **entry_ayar)
    giris_ad.pack(fill="x", ipady=6, pady=(2, 10))

    tk.Label(parent, text="Boy (cm) *", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=bg).pack(anchor="w")
    giris_boy = tk.Entry(parent, **entry_ayar)
    if varsayilan_boy:
        giris_boy.insert(0, varsayilan_boy)
    giris_boy.pack(fill="x", ipady=6, pady=(2, 10))

    tk.Label(parent, text="Yaş (isteğe bağlı)", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=bg).pack(anchor="w")
    giris_yas = tk.Entry(parent, **entry_ayar)
    giris_yas.pack(fill="x", ipady=6, pady=(2, 10))

    tk.Label(parent, text="Cinsiyet", font=("Segoe UI", 10), fg=RENK_METIN_2, bg=bg).pack(anchor="w")
    cinsiyet_var = tk.StringVar(value=CINSIYET_SECENEKLERI[0])
    cins_cerceve = tk.Frame(parent, bg=bg)
    cins_cerceve.pack(fill="x", pady=(4, 14))
    for secenek in CINSIYET_SECENEKLERI:
        tk.Radiobutton(
            cins_cerceve,
            text=secenek,
            variable=cinsiyet_var,
            value=secenek,
            font=("Segoe UI", 10),
            fg=RENK_METIN,
            bg=bg,
            selectcolor=BG_PANEL,
            activebackground=bg,
            activeforeground=RENK_METIN,
        ).pack(side="left", padx=(0, 10))

    return {
        "ad": giris_ad,
        "boy": giris_boy,
        "yas": giris_yas,
        "cinsiyet": cinsiyet_var,
    }


def arama_cubugu_olustur(parent, arama_var, bg=BG_KART):
    """Kisi listesi uzerine canli arama kutusu ve temizle butonu yerlestirir."""
    cerceve = tk.Frame(
        parent,
        bg=BG_PANEL,
        highlightthickness=1,
        highlightbackground=RENK_CIZGI,
    )
    tk.Label(
        cerceve,
        text="🔍",
        font=("Segoe UI", 10),
        fg=RENK_METIN_2,
        bg=BG_PANEL,
        padx=6,
    ).pack(side="left")

    giris = tk.Entry(
        cerceve,
        textvariable=arama_var,
        font=("Segoe UI", 10),
        fg=RENK_METIN,
        bg=BG_PANEL,
        insertbackground=RENK_METIN,
        relief="flat",
        borderwidth=0,
    )
    giris.pack(side="left", fill="x", expand=True, ipady=4)

    temizle_btn = tk.Button(
        cerceve,
        text="✕",
        font=("Segoe UI", 9, "bold"),
        fg=RENK_METIN_2,
        bg=BG_PANEL,
        activebackground=RENK_PASIF,
        activeforeground=RENK_METIN,
        relief="flat",
        padx=6,
        cursor="hand2",
        command=lambda: arama_var.set(""),
    )
    temizle_btn.pack(side="right")
    return cerceve


def kisi_sil_onayla(hasta, parent=None):
    """Kullanicidan onay alir ve onaylanirsa kisi ile tum seanslarini siler."""
    ad = _alan_al(hasta, "ad_soyad", "Seçili kişi")
    onay = messagebox.askyesno(
        "Kişiyi Sil",
        f"'{ad}' ve bu kişiye ait tüm seans/rapor kayıtları kalıcı olarak silinsin mi?",
        parent=parent,
    )
    if not onay:
        return False
    hasta_sil(hasta["id"])
    return True


def kisi_duzenleme_ac(parent, hasta, on_kaydet):
    """Secili kisi yoksa uyarir, varsa guncelleme penceresini acar."""
    if not hasta:
        messagebox.showwarning(
            "Kişi Seçilmedi",
            "Lütfen güncellemek için listeden bir kişi seçin.",
            parent=parent,
        )
        return
    KisiDuzenlePenceresi(parent, hasta, on_kaydet=on_kaydet)


def kisi_silme_uygula(parent, hasta, on_silindi):
    """Secili kisi yoksa uyarir, onaylanirsa silip geri cagirimi tetikler."""
    if not hasta:
        messagebox.showwarning(
            "Kişi Seçilmedi",
            "Lütfen silmek için listeden bir kişi seçin.",
            parent=parent,
        )
        return
    if kisi_sil_onayla(hasta, parent=parent):
        on_silindi()


class KisiDuzenlePenceresi(tk.Toplevel):
    """Secili kisinin ad, boy, yas ve cinsiyet bilgilerini guncelleyen modal pencere."""

    def __init__(self, parent, hasta, on_kaydet=None):
        super().__init__(parent)
        self.hasta_id = hasta["id"]
        self.on_kaydet = on_kaydet

        self.title("Seçili Kişiyi Güncelle")
        self.configure(bg=BG_KOYU)
        self.resizable(False, False)
        if os.path.exists(_IKON_YOLU):
            try:
                self.iconbitmap(_IKON_YOLU)
            except Exception:
                pass

        ana_pencere = parent.winfo_toplevel()
        self.transient(ana_pencere)

        kart = tk.Frame(
            self,
            bg=BG_KART,
            padx=22,
            pady=18,
            highlightbackground=RENK_CIZGI,
            highlightthickness=1,
        )
        kart.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(
            kart,
            text="Kişi Bilgilerini Güncelle",
            font=("Segoe UI", 13, "bold"),
            fg=RENK_METIN,
            bg=BG_KART,
        ).pack(anchor="w", pady=(0, 12))

        self.form = kisi_form_olustur(kart, bg=BG_KART, varsayilan_boy="")
        self._mevcut_degerleri_doldur(hasta)

        butonlar = tk.Frame(kart, bg=BG_KART)
        butonlar.pack(fill="x", pady=(6, 0))

        tk.Button(
            butonlar,
            text="İptal",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_METIN,
            bg=RENK_PASIF,
            activebackground=RENK_CIZGI,
            activeforeground=RENK_METIN,
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            butonlar,
            text="💾  Değişiklikleri Kaydet",
            font=("Segoe UI", 10, "bold"),
            fg=RENK_BEYAZ,
            bg=RENK_MAVI,
            activebackground=RENK_MAVI_KOY,
            activeforeground=RENK_BEYAZ,
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
            command=self._kaydet,
        ).pack(side="right")

        self.bind("<Return>", lambda _e: self._kaydet())
        self.bind("<Escape>", lambda _e: self.destroy())
        self._pencereyi_ortala(ana_pencere)
        self.form["ad"].focus_set()
        self.form["ad"].icursor("end")
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def _mevcut_degerleri_doldur(self, hasta):
        self.form["ad"].insert(0, _alan_al(hasta, "ad_soyad", ""))
        self.form["boy"].insert(0, boy_metni_formatla(_alan_al(hasta, "boy_cm", 170)))
        yas = _alan_al(hasta, "yas")
        if yas is not None:
            self.form["yas"].insert(0, str(yas))
        cinsiyet = _alan_al(hasta, "cinsiyet", CINSIYET_SECENEKLERI[0])
        if cinsiyet not in CINSIYET_SECENEKLERI:
            cinsiyet = CINSIYET_SECENEKLERI[-1]
        self.form["cinsiyet"].set(cinsiyet)

    def _pencereyi_ortala(self, ana_pencere):
        self.update_idletasks()
        genislik = max(self.winfo_reqwidth(), 410)
        yukseklik = self.winfo_reqheight()
        ana_pencere.update_idletasks()
        x = ana_pencere.winfo_rootx() + max((ana_pencere.winfo_width() - genislik) // 2, 0)
        y = ana_pencere.winfo_rooty() + max((ana_pencere.winfo_height() - yukseklik) // 2, 0)
        self.geometry(f"{genislik}x{yukseklik}+{x}+{y}")

    def _kaydet(self):
        sonuc = kisi_form_dogrula(
            self.form["ad"].get(),
            self.form["boy"].get(),
            self.form["yas"].get(),
            parent=self,
        )
        if not sonuc:
            return
        ad, yas, boy_cm = sonuc
        hasta_guncelle(self.hasta_id, ad, yas, self.form["cinsiyet"].get(), boy_cm)
        self.destroy()
        if self.on_kaydet:
            self.on_kaydet(self.hasta_id)
