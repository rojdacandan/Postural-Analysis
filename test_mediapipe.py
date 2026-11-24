"""
ADIM 0.5 - MediaPipe Pose Testi
Calistir: python test_mediapipe.py
Beklenen: Kamera acilir, vucut uzerinde iskelet cizgileri gorunur.
q tusuyla kapanir.
"""
import cv2
import mediapipe as mp

def mediapipe_test():
    mp_pose = mp.solutions.pose
    mp_cizim = mp.solutions.drawing_utils

    pose = mp_pose.Pose(
        model_complexity=2,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    print("MediaPipe testi basliyor...")
    print("Kameraya tam vucut gorunecek sekilde gec.")
    print("Kapatmak icin q tusuna bas.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # BGR -> RGB (MediaPipe RGB ister)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)

        if results.pose_landmarks:
            # İskeleti ciz
            mp_cizim.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_cizim.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),
                mp_cizim.DrawingSpec(color=(0, 200, 255), thickness=2)
            )
            cv2.putText(frame, "Poz algilandi! ✓",
                        (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # Omuz koordinatlarini yazdir
            sol_omuz = results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_SHOULDER]
            sag_omuz = results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_SHOULDER]
            cv2.putText(frame, f"Sol omuz: ({sol_omuz.x:.2f}, {sol_omuz.y:.2f})",
                        (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Sag omuz: ({sag_omuz.x:.2f}, {sag_omuz.y:.2f})",
                        (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        else:
            cv2.putText(frame, "Poz algilanamadi - tam vucut gorunsun",
                        (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.putText(frame, "Kapatmak icin: q",
                    (20, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

        cv2.imshow("MediaPipe Testi - Adim 0.5", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    pose.close()
    print("Test tamamlandi!")

if __name__ == "__main__":
    mediapipe_test()
