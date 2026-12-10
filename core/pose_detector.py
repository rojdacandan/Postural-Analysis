"""
Postur Analizi - Pose Algilayici
MediaPipe Pose'u sarmalayan sinif.
"""
import cv2
import mediapipe as mp
import numpy as np


class PoseAlgilayici:

    # Kullanacagimiz landmark index'leri
    KULAK_SOL        = 7
    KULAK_SAG        = 8
    OMUZ_SOL         = 11
    OMUZ_SAG         = 12
    DIRSEK_SOL       = 13
    DIRSEK_SAG       = 14
    KALCA_SOL        = 23
    KALCA_SAG        = 24
    DIZ_SOL          = 25
    DIZ_SAG          = 26
    AYAK_BILEGI_SOL  = 27
    AYAK_BILEGI_SAG  = 28
    BURUN            = 0

    def __init__(self):
        self.mp_pose  = mp.solutions.pose
        self.mp_cizim = mp.solutions.drawing_utils

        self.pose = self.mp_pose.Pose(
            model_complexity=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.sonuc       = None
        self.frame_w     = 1
        self.frame_h     = 1

        # Hareketsizlik kontrolu icin gecmis landmark listesi
        self._gecmis = []
        self._pencere_boyutu = 30   # kac frame bakacagiz

    def isle(self, frame):
        """Frame'i isleer, pose sonucunu saklar. Landmark bulunduysa True doner."""
        self.frame_h, self.frame_w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.sonuc = self.pose.process(rgb)

        # Hareketsizlik icin sol + sag omuz ortalamasini kaydet (B-10 duzeltmesi)
        if self.sonuc and self.sonuc.pose_landmarks:
            lms = self.sonuc.pose_landmarks.landmark
            sol = lms[self.OMUZ_SOL]
            sag = lms[self.OMUZ_SAG]
            # Iki omuzun ortalamasi — tek omuz gizlense bile tutarli kalir
            orta_x = (sol.x + sag.x) / 2
            orta_y = (sol.y + sag.y) / 2
            self._gecmis.append((orta_x, orta_y))
            if len(self._gecmis) > self._pencere_boyutu:
                self._gecmis.pop(0)
            return True

        self._gecmis.clear()
        return False

    def landmark_al(self, idx):
        """
        Belirli bir landmark'i doner.
        Geri donus: (x_piksel, y_piksel, visibility) veya None
        """
        if not self.sonuc or not self.sonuc.pose_landmarks:
            return None
        lm = self.sonuc.pose_landmarks.landmark[idx]
        if lm.visibility < 0.4:
            return None
        # Kadraj disinda tahmin edilen (uydurma) noktalari ele
        if not (0.0 <= lm.x <= 1.0 and 0.0 <= lm.y <= 1.0):
            return None
        x = int(lm.x * self.frame_w)
        y = int(lm.y * self.frame_h)
        return (x, y, lm.visibility)

    def gorsel_ciz(self, frame, cekul=True, noktalar=True):
        """
        Iskelet, cekul hatti ve hedef noktalari frame uzerine cizer.
        Degistirilmis frame'i doner.
        """
        if not self.sonuc or not self.sonuc.pose_landmarks:
            # Algilama yoksa uyari yaz
            cv2.putText(frame, "Poz algilanamadi - tam vucut gorunsun",
                        (20, 50), cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (0, 0, 255), 2)
            return frame

        # İskeleti ciz
        self.mp_cizim.draw_landmarks(
            frame,
            self.sonuc.pose_landmarks,
            self.mp_pose.POSE_CONNECTIONS,
            self.mp_cizim.DrawingSpec(color=(80, 200, 120), thickness=2, circle_radius=3),
            self.mp_cizim.DrawingSpec(color=(80, 180, 255), thickness=2)
        )

        # Cekul hatti (ekranin ortasindan asagi inen dikey cizgi)
        if cekul:
            cx = self.frame_w // 2
            cv2.line(frame, (cx, 0), (cx, self.frame_h), (255, 220, 0), 1)

        # Hedef noktalar (buyuk renkli daireler - gorunen her iki taraf)
        if noktalar:
            hedef_lm = [
                self.KULAK_SOL, self.KULAK_SAG,
                self.OMUZ_SOL, self.OMUZ_SAG,
                self.KALCA_SOL, self.KALCA_SAG,
                self.DIZ_SOL, self.DIZ_SAG,
                self.AYAK_BILEGI_SOL, self.AYAK_BILEGI_SAG
            ]
            for idx in hedef_lm:
                nokta = self.landmark_al(idx)
                if nokta:
                    cv2.circle(frame, (nokta[0], nokta[1]), 8, (0, 255, 255), -1)
                    cv2.circle(frame, (nokta[0], nokta[1]), 10, (255, 255, 255), 2)

        return frame

    def hareketsiz_mi(self, esik=0.008):
        """
        Son N frame'de hareket var mi kontrol eder.
        esik: normalize koordinat farki (0-1 araliginda)
        Hareketsizse True doner.
        """
        if len(self._gecmis) < self._pencere_boyutu:
            return False   # Yeterli veri yok

        x_dizi = [p[0] for p in self._gecmis]
        y_dizi = [p[1] for p in self._gecmis]

        x_std = np.std(x_dizi)
        y_std = np.std(y_dizi)

        return (x_std < esik) and (y_std < esik)

    def kapat(self):
        """MediaPipe kaynagini serbest birakir."""
        self.pose.close()


# ── TEST ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    algilayici = PoseAlgilayici()
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    print("Pose algilayici testi basliyor...")
    print("Kameraya tam vucut gorunecek sekilde gec.")
    print("Kapatmak icin q tusuna bas.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        bulundu = algilayici.isle(frame)
        frame   = algilayici.gorsel_ciz(frame)

        if bulundu:
            omuz = algilayici.landmark_al(PoseAlgilayici.OMUZ_SAG)
            kalca = algilayici.landmark_al(PoseAlgilayici.KALCA_SAG)
            hareketsiz = algilayici.hareketsiz_mi()

            if omuz:
                cv2.putText(frame, f"Omuz: {omuz[0]}, {omuz[1]}",
                            (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            if kalca:
                cv2.putText(frame, f"Kalca: {kalca[0]}, {kalca[1]}",
                            (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

            durum = "HAREKETSİZ ✓" if hareketsiz else "Hareket var..."
            renk  = (0, 255, 0) if hareketsiz else (0, 165, 255)
            cv2.putText(frame, durum,
                        (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.9, renk, 2)

        cv2.imshow("Pose Algilayici Testi - Adim 4", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    algilayici.kapat()
    print("Test tamamlandi!")
