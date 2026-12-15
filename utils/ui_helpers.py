"""
Postur Analizi - Ortak Tkinter Arayuz Yardimcilari
"""
import tkinter as tk


def kaydirilabilir_cerceve_olustur(parent, bg):
    """Dikey kaydirilabilir cerceve olusturur ve (dis_kapsayici, icerik_frame) doner."""
    dis = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(dis, bg=bg, highlightthickness=0, borderwidth=0)
    kaydirma = tk.Scrollbar(dis, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=kaydirma.set)

    kaydirma.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    icerik = tk.Frame(canvas, bg=bg)
    pencere_id = canvas.create_window((0, 0), window=icerik, anchor="nw")

    def _icerik_guncellendi(_event=None):
        if canvas.winfo_exists():
            canvas.configure(scrollregion=canvas.bbox("all"))

    def _tuval_boyutlandi(event):
        if canvas.winfo_exists():
            canvas.itemconfigure(pencere_id, width=event.width)

    def _tekerlek(event):
        if not canvas.winfo_exists() or not icerik.winfo_exists():
            return
        if icerik.winfo_reqheight() > canvas.winfo_height():
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    icerik.bind("<Configure>", _icerik_guncellendi)
    canvas.bind("<Configure>", _tuval_boyutlandi)
    dis.bind("<Enter>", lambda _e: canvas.bind_all("<MouseWheel>", _tekerlek))
    dis.bind("<Leave>", lambda _e: canvas.unbind_all("<MouseWheel>"))
    dis.bind("<Destroy>", lambda e: canvas.unbind_all("<MouseWheel>") if e.widget == dis else None)

    return dis, icerik
