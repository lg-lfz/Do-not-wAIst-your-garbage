import subprocess
import time
from pathlib import Path
from datetime import datetime

RTSP_URL = "rtsp://172.29.30.131:554/mjpeg/1"

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "bilder"
IMAGE_DIR.mkdir(exist_ok=True)

INTERVAL = 5
TIMEOUT = 30


def capture_image():
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    image_path = IMAGE_DIR / f"{timestamp}.jpg"

    command = [
        "ffmpeg",
        "-y",
        "-loglevel", "error",
        "-rtsp_transport", "tcp",
        "-i", RTSP_URL,
        "-frames:v", "1",
        "-update", "1",
        str(image_path)
    ]

    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            timeout=TIMEOUT
        )

        print(f"[OK] Bild gespeichert: {image_path}")

    except subprocess.TimeoutExpired as e:
        print("[FEHLER] Zeitüberschreitung beim Kamerazugriff")
        if e.stderr:
            print(e.stderr)

    except subprocess.CalledProcessError as e:
        print("[FEHLER] FFmpeg konnte kein Bild aufnehmen")
        print(e.stderr)


if __name__ == "__main__":
    print("Automatische Bilderfassung gestartet.")
    print(f"Speicherort: {IMAGE_DIR}")
    print(f"Intervall: {INTERVAL} Sekunden")
    print("Abbruch mit STRG + C")

    try:
        while True:
            capture_image()
            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("\nBilderfassung beendet.")
