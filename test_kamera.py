"""
ADIM 0.4 - Kamera Testi
Calistir: python test_kamera.py
Beklenen: Kamera acilir, q tusuyla kapanir.
"""
import cv2
import sys

def kamera_test():
    print("Kamera aciliyor...")
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("HATA: Kamera acilamadi!")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    gercek_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    gercek_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps      = int(cap.get(cv2.CAP_PROP_FPS))

    print(f"Kamera acildi: {gercek_w}x{gercek_h} @ {fps}fps")
    print("Kapatmak icin q tusuna bas.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("HATA: Frame okunamadi!")
            break

        cv2.putText(frame, f"{gercek_w}x{gercek_h} @ {fps}fps",
                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "Kapatmak icin: q",
                    (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 255), 2)

        cv2.imshow("Kamera Testi - Adim 0.4", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Kamera testi tamamlandi.")

if __name__ == "__main__":
    kamera_test()
