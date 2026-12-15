"""
Postur Analizi - Veritabani Yoneticisi
SQLite baglantisi ve tum CRUD islemleri burada.
"""
import sqlite3
import os
from datetime import datetime

# Veritabani dosyasinin yolu
DB_YOLU = os.path.join(os.path.dirname(__file__), "postur.db")


def baglanti_al():
    """Veritabani baglantisi doner."""
    conn = sqlite3.connect(DB_YOLU)
    conn.row_factory = sqlite3.Row  # Sonuclari sozluk gibi kullanmak icin
    return conn


def db_baslat():
    """Tablolari olusturur (yoksa). Uygulama baslarken cagrilir."""
    conn = baglanti_al()
    cursor = conn.cursor()

    # Hastalar tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hastalar (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_soyad      TEXT    NOT NULL,
            yas           INTEGER,
            cinsiyet      TEXT,
            boy_cm        REAL,
            kayit_tarihi  TEXT    NOT NULL
        )
    """)

    # Seanslar tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS seanslar (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            hasta_id             INTEGER NOT NULL,
            tarih                TEXT    NOT NULL,
            kamera_yukseklik_cm  REAL    DEFAULT 100,
            uzman_notu           TEXT    DEFAULT '',
            tedavi_bilgisi       TEXT    DEFAULT '',
            FOREIGN KEY (hasta_id) REFERENCES hastalar(id)
        )
    """)

    # Olcumler tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS olcumler (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            seans_id        INTEGER NOT NULL,
            yon             TEXT    NOT NULL,
            metrik          TEXT    NOT NULL,
            deger           REAL,
            birim           TEXT,
            uyari_seviyesi  TEXT,
            goruntu_yolu    TEXT    DEFAULT '',
            FOREIGN KEY (seans_id) REFERENCES seanslar(id)
        )
    """)

    conn.commit()
    conn.close()
    print(f"Veritabani hazir: {DB_YOLU}")


# ── HASTA islemleri ───────────────────────────────────────────────────────────

def hasta_ekle(ad_soyad, yas, cinsiyet, boy_cm):
    """Yeni hasta ekler. Yeni hastanin ID'sini doner."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO hastalar (ad_soyad, yas, cinsiyet, boy_cm, kayit_tarihi)
        VALUES (?, ?, ?, ?, ?)
    """, (ad_soyad, yas, cinsiyet, boy_cm, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    hasta_id = cursor.lastrowid
    conn.close()
    return hasta_id


def hasta_listele():
    """Tum hastalari listeler (son seans tarihi ile birlikte)."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT h.id, h.ad_soyad, h.yas, h.cinsiyet, h.boy_cm, h.kayit_tarihi,
               MAX(s.tarih) AS son_seans
        FROM hastalar h
        LEFT JOIN seanslar s ON s.hasta_id = h.id
        GROUP BY h.id
        ORDER BY h.ad_soyad COLLATE NOCASE
    """)
    sonuc = cursor.fetchall()
    conn.close()
    return sonuc


def hasta_ara(metin):
    """Ada gore arama yapar."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM hastalar
        WHERE ad_soyad LIKE ?
        ORDER BY ad_soyad
    """, (f"%{metin}%",))
    sonuc = cursor.fetchall()
    conn.close()
    return sonuc


def hasta_getir(hasta_id):
    """Tek bir hastayi ID ile getirir."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM hastalar WHERE id = ?", (hasta_id,))
    sonuc = cursor.fetchone()
    conn.close()
    return sonuc


def hasta_guncelle(hasta_id, ad_soyad, yas, cinsiyet, boy_cm):
    """Mevcut hastanin kisisel bilgilerini gunceller."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE hastalar
        SET ad_soyad = ?, yas = ?, cinsiyet = ?, boy_cm = ?
        WHERE id = ?
    """, (ad_soyad, yas, cinsiyet, boy_cm, hasta_id))
    guncellendi = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return guncellendi


def hasta_sil(hasta_id):
    """Hasta ve tum seanslarini/olcumlerini siler."""
    conn = baglanti_al()
    cursor = conn.cursor()
    # Once olcumleri sil
    cursor.execute("""
        DELETE FROM olcumler WHERE seans_id IN
        (SELECT id FROM seanslar WHERE hasta_id = ?)
    """, (hasta_id,))
    # Sonra seansları sil
    cursor.execute("DELETE FROM seanslar WHERE hasta_id = ?", (hasta_id,))
    # Sonra hastayı sil
    cursor.execute("DELETE FROM hastalar WHERE id = ?", (hasta_id,))
    conn.commit()
    conn.close()


# ── SEANS islemleri ───────────────────────────────────────────────────────────

def seans_ekle(hasta_id, kamera_yukseklik_cm=100):
    """Yeni seans olusturur. Seans ID'sini doner."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO seanslar (hasta_id, tarih, kamera_yukseklik_cm)
        VALUES (?, ?, ?)
    """, (hasta_id, datetime.now().strftime("%Y-%m-%d %H:%M"), kamera_yukseklik_cm))
    conn.commit()
    seans_id = cursor.lastrowid
    conn.close()
    return seans_id


def seans_guncelle(seans_id, uzman_notu="", tedavi_bilgisi=""):
    """Uzman notu ve tedavi bilgisini gunceller."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE seanslar
        SET uzman_notu = ?, tedavi_bilgisi = ?
        WHERE id = ?
    """, (uzman_notu, tedavi_bilgisi, seans_id))
    conn.commit()
    conn.close()


def hasta_seanslar(hasta_id):
    """Hastanin tum seanslarini olcum gorunumleriyle birlikte tarih sirasinda listeler."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.*, GROUP_CONCAT(DISTINCT o.yon) AS yonler
        FROM seanslar s
        LEFT JOIN olcumler o ON o.seans_id = s.id
        WHERE s.hasta_id = ?
        GROUP BY s.id
        ORDER BY s.tarih DESC, s.id DESC
    """, (hasta_id,))
    sonuc = cursor.fetchall()
    conn.close()
    return sonuc


def seans_getir(seans_id):
    """Tek bir seansi getirir."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM seanslar WHERE id = ?", (seans_id,))
    sonuc = cursor.fetchone()
    conn.close()
    return sonuc


def seans_sil(seans_id):
    """Tek bir seansi ve ona bagli olcumleri siler."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM olcumler WHERE seans_id = ?", (seans_id,))
    cursor.execute("DELETE FROM seanslar WHERE id = ?", (seans_id,))
    conn.commit()
    conn.close()


# ── OLCUM islemleri ───────────────────────────────────────────────────────────

def olcum_ekle(seans_id, yon, metrik, deger, birim, uyari_seviyesi, goruntu_yolu=""):
    """Olcum kaydeder. Olcum ID'sini doner."""
    conn = baglanti_al()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO olcumler
        (seans_id, yon, metrik, deger, birim, uyari_seviyesi, goruntu_yolu)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (seans_id, yon, metrik, deger, birim, uyari_seviyesi, goruntu_yolu))
    conn.commit()
    olcum_id = cursor.lastrowid
    conn.close()
    return olcum_id


def seans_olcumler(seans_id, yon=None):
    """Seanstaki olcumleri getirir. yon='on' veya 'yan' ile filtrelenebilir."""
    conn = baglanti_al()
    cursor = conn.cursor()
    if yon:
        cursor.execute("""
            SELECT * FROM olcumler WHERE seans_id = ? AND yon = ?
        """, (seans_id, yon))
    else:
        cursor.execute("SELECT * FROM olcumler WHERE seans_id = ?", (seans_id,))
    sonuc = cursor.fetchall()
    conn.close()
    return sonuc


# ── TEST ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # G-07: Test blogu gercek postur.db yerine bellekte calisiyor.
    # Bu sayede her calistirmada veritabanina sahte veri yazilmaz.
    import sqlite3

    print("Veritabani testi (bellekte / :memory:) baslatiliyor...")

    # Gecici bellek baglantisi — dosyaya yazilmaz
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # Tablolari olustur
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS hastalar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_soyad TEXT NOT NULL,
            yas INTEGER,
            cinsiyet TEXT,
            boy_cm REAL,
            kayit_tarihi TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS seanslar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hasta_id INTEGER NOT NULL,
            tarih TEXT NOT NULL,
            kamera_yukseklik_cm REAL DEFAULT 100,
            uzman_notu TEXT DEFAULT '',
            tedavi_bilgisi TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS olcumler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seans_id INTEGER NOT NULL,
            yon TEXT NOT NULL,
            metrik TEXT NOT NULL,
            deger REAL,
            birim TEXT,
            uyari_seviyesi TEXT,
            goruntu_yolu TEXT DEFAULT ''
        );
    """)

    from datetime import datetime
    tarih = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Test hastasi
    cur.execute("INSERT INTO hastalar (ad_soyad, yas, cinsiyet, boy_cm, kayit_tarihi) VALUES (?,?,?,?,?)",
                ("Test Hastasi", 30, "Erkek", 175.0, tarih))
    hasta_id = cur.lastrowid
    print(f"  Hasta eklendi  -> ID: {hasta_id}")

    # Seans
    cur.execute("INSERT INTO seanslar (hasta_id, tarih, kamera_yukseklik_cm) VALUES (?,?,?)",
                (hasta_id, tarih, 95))
    seans_id = cur.lastrowid
    print(f"  Seans eklendi  -> ID: {seans_id}")

    # Olcumler
    olcumler = [
        (seans_id, "on",  "CVA",         43.2, "derece", "orta"),
        (seans_id, "on",  "omuz_sapma",  2.8,  "cm",     "kritik"),
        (seans_id, "on",  "kalca_sapma", 0.4,  "cm",     "iyi"),
        (seans_id, "yan", "diz_acisi",   174.0,"derece", "iyi"),
    ]
    cur.executemany(
        "INSERT INTO olcumler (seans_id,yon,metrik,deger,birim,uyari_seviyesi) VALUES (?,?,?,?,?,?)",
        olcumler
    )
    conn.commit()

    # Listele
    print("\nSeans olcumleri:")
    for o in cur.execute("SELECT * FROM olcumler WHERE seans_id = ?", (seans_id,)):
        print(f"  {o['yon']:4} | {o['metrik']:15} | {o['deger']:6} {o['birim']:7} | {o['uyari_seviyesi']}")

    conn.close()
    print("\nVeritabani testi (bellekte) basariyla tamamlandi!")
    print("NOT: Gercek postur.db dosyasina hicbir veri yazilmadi.")
