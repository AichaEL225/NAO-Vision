import cv2
import socket
import time
from ultralytics import YOLO


# ─── Config ───────────────────────────────────────────────
MODEL_SIZE     = "yolov8n.pt"
CONFIDENCE     = 0.5
SPEAK_COOLDOWN = 4
CAMERA_INDEX   = 0
WINDOW_WIDTH   = 1280
WINDOW_HEIGHT  = 720

# Socket config — this PC acts as server
HOST           = "0.0.0.0"   # listen on all interfaces
PORT           = 12345
# ──────────────────────────────────────────────────────────


def main():
    # Load model
    print("Loading YOLOv8 model...")
    model = YOLO(MODEL_SIZE)
    print("Model loaded.")

    # Open webcam
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        raise RuntimeError("Could not open camera.")

    # Start socket server — wait for Choregraphe to connect
    print("Waiting for Choregraphe to connect on port " + str(PORT) + "...")
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(1)
    conn, addr = server.accept()
    print("Choregraphe connected from: " + str(addr))

    last_spoken = {}

    def should_speak(label):
        now = time.time()
        if label not in last_spoken:
            last_spoken[label] = 0
        if now - last_spoken[label] > SPEAK_COOLDOWN:
            last_spoken[label] = now
            return True
        return False

    print("Detection started. Press Q to quit.")

    while True:
        success, frame = cap.read()
        if not success:
            break

        # Run detection
        results   = model(frame, conf=CONFIDENCE, verbose=False)
        annotated = results[0].plot()
        annotated = cv2.resize(annotated, (WINDOW_WIDTH, WINDOW_HEIGHT))

        # Get detected labels
        detected_labels = []
        for box in results[0].boxes:
            class_id = int(box.cls)
            label    = results[0].names[class_id]
            detected_labels.append(label)

        # Send detected objects to Choregraphe
        seen = set()
        for label in detected_labels:
            if label not in seen:
                seen.add(label)
                if should_speak(label):
                    message = "I can see a " + str(label) + "\n"
                    print("Sending: " + message.strip())
                    try:
                        conn.sendall(message.encode("utf-8"))
                    except Exception as e:
                        print("Connection lost: " + str(e))
                        break

        # Show window
        cv2.imshow("YOLOv8 Detection", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    conn.close()
    server.close()
    print("Stopped.")


if __name__ == "__main__":
    main()
