import cv2
import time
from pathlib import Path
from datetime import datetime
import numpy as np

# -----------------------------
# KONFIGURATION
# -----------------------------

RTSP_URL = "rtsp://172.29.30.131:554/mjpeg/1"

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "bilder"
IMAGE_DIR.mkdir(exist_ok=True)

# Empfindlichkeit der Bewegungserkennung
OBJECT_THRESHOLD = 0.010
REMOVAL_THRESHOLD = 0.006
MOTION_THRESHOLD = 0.003

# Zeiten in Sekunden
STABLE_SECONDS = 2.0
REMOVAL_SECONDS = 1.5

# Bildverarbeitung
BLUR_SIZE = 5
DIFF_THRESHOLD = 25

# Anzahl der Bilder für den Hintergrund
BACKGROUND_FRAMES = 15


# -----------------------------
# KAMERA VERBINDEN
# -----------------------------

def connect_camera():
    camera = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not camera.isOpened():
        print("[FEHLER] Verbindung zur Kamera fehlgeschlagen.")
        return None

    print("[OK] Verbindung zur Kamera hergestellt.")
    return camera


# -----------------------------
# HINTERGRUND AUFNEHMEN
# -----------------------------

def create_background(camera):
    print("[INFO] Erfasse leere Platte als Hintergrund...")

    frames = []

    for _ in range(BACKGROUND_FRAMES):
        success, frame = camera.read()

        if not success:
            print("[FEHLER] Hintergrund konnte nicht aufgenommen werden.")
            return None

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)

        frames.append(gray)
        time.sleep(0.1)

    background = np.median(np.array(frames), axis=0).astype(np.uint8)

    print("[OK] Hintergrund gespeichert.")
    return background


# -----------------------------
# VERÄNDERUNGEN ERKENNEN
# -----------------------------

def get_foreground_mask(background, frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)

    difference = cv2.absdiff(background, gray)

    _, mask = cv2.threshold(
        difference,
        DIFF_THRESHOLD,
        255,
        cv2.THRESH_BINARY
    )

    kernel = np.ones((3, 3), np.uint8)

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel
    )

    changed_pixels = cv2.countNonZero(mask)
    total_pixels = mask.shape[0] * mask.shape[1]

    change_ratio = changed_pixels / total_pixels

    return mask, change_ratio, gray


# -----------------------------
# BEWEGUNG ZWISCHEN BILDERN
# -----------------------------

def get_motion_ratio(previous_frame, current_frame):
    difference = cv2.absdiff(previous_frame, current_frame)

    _, mask = cv2.threshold(
        difference,
        18,
        255,
        cv2.THRESH_BINARY
    )

    changed_pixels = cv2.countNonZero(mask)
    total_pixels = mask.shape[0] * mask.shape[1]

    return changed_pixels / total_pixels


# -----------------------------
# BILD SPEICHERN
# -----------------------------

def save_image(frame):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")

    image_path = IMAGE_DIR / f"objekt_{timestamp}.jpg"

    success = cv2.imwrite(str(image_path), frame)

    if success:
        print(f"[OK] Objektbild gespeichert: {image_path}")
    else:
        print("[FEHLER] Bild konnte nicht gespeichert werden.")


# -----------------------------
# HAUPTPROGRAMM
# -----------------------------

def main():
    camera = connect_camera()

    if camera is None:
        return

    background = create_background(camera)

    if background is None:
        camera.release()
        return

    state = "WAITING_FOR_OBJECT"

    previous_gray = None

    object_frames = 0
    stable_since = None
    clear_since = None

    print("\n[START] Bewegungserkennung aktiv.")
    print("[INFO] Warte auf einen Gegenstand auf der Platte.")
    print("Abbruch mit STRG + C\n")

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("[FEHLER] Kamerabild konnte nicht gelesen werden.")
                time.sleep(1)
                continue

            mask, change_ratio, gray = get_foreground_mask(
                background,
                frame
            )

            if previous_gray is None:
                previous_gray = gray
                continue

            motion_ratio = get_motion_ratio(
                previous_gray,
                gray
            )

            previous_gray = gray

            # -------------------------
            # AUF NEUES OBJEKT WARTEN
            # -------------------------

            if state == "WAITING_FOR_OBJECT":

                if change_ratio > OBJECT_THRESHOLD:
                    object_frames += 1
                else:
                    object_frames = 0

                if object_frames >= 3:
                    print("\n[ERKANNT] Veränderung auf der Platte.")
                    print("[INFO] Warte, bis das Objekt ruhig liegt.")

                    state = "WAITING_FOR_STABILITY"
                    stable_since = None

            # -------------------------
            # AUF RUHIGES OBJEKT WARTEN
            # -------------------------

            elif state == "WAITING_FOR_STABILITY":

                if change_ratio <= REMOVAL_THRESHOLD:
                    if clear_since is None:
                        clear_since = time.time()

                    elif time.time() - clear_since >= REMOVAL_SECONDS:
                        print("[INFO] Objekt wurde wieder entfernt.")
                        state = "WAITING_FOR_OBJECT"
                        object_frames = 0
                        stable_since = None
                        clear_since = None
                        background = gray.copy()

                else:
                    clear_since = None

                    if motion_ratio <= MOTION_THRESHOLD:

                        if stable_since is None:
                            stable_since = time.time()

                        elif time.time() - stable_since >= STABLE_SECONDS:
                            print("[INFO] Objekt ist ruhig.")
                            save_image(frame)

                            state = "WAITING_FOR_REMOVAL"
                            print("[INFO] Warte auf Entfernung des Objekts.\n")

                    else:
                        stable_since = None

            # -------------------------
            # AUF ENTFERNUNG WARTEN
            # -------------------------

            elif state == "WAITING_FOR_REMOVAL":

                if change_ratio <= REMOVAL_THRESHOLD:

                    if clear_since is None:
                        clear_since = time.time()

                    elif time.time() - clear_since >= REMOVAL_SECONDS:
                        print("[RESET] Platte wieder frei.")
                        print("[INFO] Warte auf den nächsten Gegenstand.\n")

                        background = gray.copy()

                        state = "WAITING_FOR_OBJECT"
                        object_frames = 0
                        stable_since = None
                        clear_since = None

                else:
                    clear_since = None

    except KeyboardInterrupt:
        print("\n[STOP] Bewegungserkennung beendet.")

    finally:
        camera.release()
        print("[INFO] Kamera-Verbindung geschlossen.")


if __name__ == "__main__":
    main()
