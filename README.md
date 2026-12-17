# Do not wAIst your garbage

An experimental automated waste-sorting system using computer vision, an ESP32-CAM, a Raspberry Pi 5 and servo-controlled mechanics.

## Overview

The goal of this project is to develop a system that recognizes waste items using a camera and an AI model, then sorts them into the appropriate waste categories.

The system consists of three main parts:

- **ESP32-CAM:** Captures and streams camera footage.
- **Raspberry Pi 5:** Processes the video stream, detects objects and runs the AI model.
- **ESP32:** Controls the servo motors used by the sorting mechanism.

The project is currently under development. Some components have been tested individually, while the complete automated sorting process is not yet implemented.

## System Architecture

```text
                  ESP32-CAM
                (OV2640 Camera)
                      |
                 RTSP Stream
                      |
                      v
                Raspberry Pi 5
                      |
              Motion Detection
                      |
              Image Capture
                      |
                RF-DETR Model
                      |
              Waste Classification
                      |
               Sorting Decision
                      |
                      v
                   ESP32
                      |
                Servo Motors
                      |
                      v
                Sorting Mechanism
```

## Hardware

| Component | Purpose |
|---|---|
| ESP32-CAM (AI Thinker) | Camera and RTSP video stream |
| OV2640 | Camera sensor |
| Raspberry Pi 5 | Image processing and AI inference |
| ESP32 | Servo motor control |
| Servo motors | Mechanical waste sorting |

The mechanical sorting mechanism is being developed separately.

## Repository Structure

```text
Do-not-wAIst-your-garbage/
│
├── config/
│   └── klassen.py
│
├── docs/
│
├── modelle/
│
├── tests/
│   └── test_klassen.py
│
├── capture.py
├── motion_detection.py
├── .gitignore
└── README.md
```

The `docs/` and `modelle/` directories are currently placeholders for future documentation and model-related files.

## Software Requirements and Dependencies

The project uses the following software, libraries and development tools.

### Python – Raspberry Pi 5

| Dependency | Purpose |
|---|---|
| Python 3.13.5 | Runtime environment |
| OpenCV (headless) 5.1.0 | Reading and processing the camera stream |
| NumPy | Image and numerical operations |
| FFmpeg 7.1.5 | Video stream handling |
| RF-DETR | Object detection and inference |
| Supervision | Processing and handling detection results |

### Python – Development PC and Model Training

| Dependency | Version | Purpose |
|---|---:|---|
| Python | 3.14.11 | Development environment |
| RF-DETR | 1.13.2 | Object detection and model training |
| PyTorch | 2.15.0+cpu | Deep learning framework |
| Torchvision | 0.29.2 | Computer vision operations |
| NumPy | 2.5.5 | Numerical operations |
| Supervision | 0.34.0 | Detection result processing |
| Roboflow | 1.7.5 | Dataset access and management |
| PyTorch Lightning | 2.6.6 | Training framework |

The development PC currently uses CPU-based PyTorch. CUDA is not available.

### ESP32-CAM – Arduino Libraries

| Library | Purpose |
|---|---|
| Arduino.h | Basic Arduino functionality |
| WiFi.h | Wi-Fi connection |
| esp_camera.h | OV2640 camera configuration and control |
| micro-RTSP | RTSP video streaming |
| OV2640.h | Camera interface used by the RTSP implementation |
| SimStreamer.h | Video stream handling |
| OV2640Streamer.h | OV2640 stream integration |
| CRtspSession.h | RTSP session handling |

The ESP32-CAM uses the ESP32 Arduino board package by Espressif Systems. The micro-RTSP implementation is based on the external project credited in the Camera Setup section.

### Development Tools

| Tool | Purpose |
|---|---|
| Visual Studio Code | Source code development |
| Arduino IDE 2 | ESP32-CAM firmware compilation and upload |
| Google Colab | Model training with GPU acceleration |
| Roboflow | Dataset download and management |
| VLC Media Player | Testing the RTSP camera stream |
| Git and GitHub | Version control and project hosting |

### Installation

Clone the repository:

```bash
git clone https://github.com/lg-lfz/Do-not-wAIst-your-garbage.git
cd Do-not-wAIst-your-garbage
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

Activate it on Linux:

```bash
source .venv/bin/activate
```

For the Raspberry Pi Python environment:

```bash
pip install opencv-python-headless numpy rfdetr supervision
```

For the development PC and model training:

```powershell
python -m pip install rfdetr roboflow supervision
```

The RF-DETR installation provides the required PyTorch dependencies.

FFmpeg is installed separately as a system package on the Raspberry Pi.

The ESP32-CAM dependencies are managed through the Arduino IDE and the ESP32 Arduino board package.

## Camera Setup

The camera is an AI Thinker ESP32-CAM with an OV2640 sensor.

### Firmware and RTSP Implementation

The ESP32-CAM firmware is based on the open-source project [esp32cam-rtsp](https://github.com/rzeldent/esp32cam-rtsp), developed by **Rene Zeldent (@rzeldent)**.

Instead of developing an RTSP server from scratch, we used this existing project to get the camera running as an RTSP streaming device.

The setup process involved:

1. Using the firmware provided by the `esp32cam-rtsp` project.
2. Uploading the firmware to the ESP32-CAM.
3. Connecting to the camera's initial Wi-Fi access point.
4. Opening the camera's configuration page.
5. Configuring the Wi-Fi connection and camera board.
6. Connecting the camera to the local network.
7. Testing the resulting RTSP stream using VLC Media Player.

We used the project up to and including its **"Connecting to the Configuration"** section. The later features and configuration options documented by the original project were not part of our implementation.

The RTSP server itself and its underlying implementation are therefore credited to the original developer. Our work consisted of setting up the firmware, configuring the camera for our system and verifying that the stream could be accessed.

### Stream Address

The stream URL follows this format:

```text
rtsp://<CAMERA-IP>:554/mjpeg/1
```

### Camera Configuration

Current camera configuration:

- Resolution: 1280 × 720
- Frame rate: approximately 5 FPS
- Image format: JPEG
- RTSP transport: TCP

Replace `<CAMERA-IP>` with the actual IP address of the camera.

### Original Project and Credits

- Repository: [esp32cam-rtsp](https://github.com/rzeldent/esp32cam-rtsp)
- Developer: Rene Zeldent (`@rzeldent`)
- License: GPL-3.0

The original project's license and attribution requirements must be respected when redistributing its code or modified versions.

## Image Capture

The script `capture.py` captures images from the camera's RTSP stream.

Current functionality:

- Connects to the camera stream.
- Captures an image at regular intervals.
- Saves captured images to the `bilder/` directory.

The current capture interval is 5 seconds.

The `bilder/` directory is excluded from Git.

## Motion Detection

The script `motion_detection.py` detects movement in the camera stream.

Its current workflow:

1. Reads frames from the RTSP stream.
2. Detects movement in the camera's field of view.
3. Waits until the object is stationary.
4. Captures and saves an image.
5. Waits until the object has been removed.
6. Resets the background before detecting the next object.

This prevents multiple images from being captured while the same object remains in the camera's field of view.

## Waste Classification

The project currently defines four general waste categories:

| Internal Class | Waste Category |
|---|---|
| `PAPER` | Paper bin |
| `PLASTIC` | Yellow bag / recycling |
| `ORGANIC` | Organic waste bin |
| `RESIDUAL` | Residual waste bin |

The class definitions are stored in `config/klassen.py`.

The current dataset preparation covers only `PAPER` and `PLASTIC`. The other categories have not yet been trained.

## AI Model: RF-DETR

The project uses **RF-DETR** for object detection.

RF-DETR has been installed and tested on the development PC. The pretrained RF-DETR Small model was successfully initialized.

The current environment uses CPU-based PyTorch. CUDA is not available on the development PC.

Custom model training has not started yet.

## Dataset

The selected dataset is SortWaste.

The dataset is prepared in COCO format and uses the following directory structure:

```text
dataset/
├── train/
│   ├── _annotations.coco.json
│   └── images...
│
├── valid/
│   ├── _annotations.coco.json
│   └── images...
│
└── test/
    ├── _annotations.coco.json
    └── images...
```

### Class Mapping

The original dataset categories are mapped to the project's waste classes:

| Original Category | Project Class |
|---|---|
| `pet` | `PLASTIC` |
| `pead` | `PLASTIC` |
| `mixed_plastic_soft` | `PLASTIC` |
| `mixed_plastic_rigid` | `PLASTIC` |
| `ecal` | `PLASTIC` |
| `metal` | `PLASTIC` |
| `pet_oleo` | `PLASTIC` |
| `cardboard` | `PAPER` |

The current prepared dataset contains two classes: `PAPER` and `PLASTIC`.

### Dataset Statistics

The prepared dataset contained the following data during the last successful validation:

| Split | Images | Annotations |
|---|---:|---:|
| Train | 3,705 | 61,842 |
| Validation | 780 | 13,065 |
| Test | 776 | 12,618 |
| **Total** | **5,261** | **87,525** |

The class distribution is highly imbalanced:

- PAPER: 2,156 annotations (2.46%)
- PLASTIC: 85,369 annotations (97.54%)

This imbalance must be considered during training and evaluation.

The dataset is not included in this repository.

## Training

Custom RF-DETR training is planned but has not started.

The current development PC has no NVIDIA GPU and therefore cannot use CUDA for training.

A suitable training environment with GPU acceleration will be needed for practical training.

## Tests

Basic tests are located in the `tests/` directory.

Run the tests with:

```bash
python -m unittest discover -s tests
```

The existing tests cover the waste class definitions and mappings.

## External Dependencies and Files

The following resources are required or planned but are not stored in this repository:

- **SortWaste dataset:** Must be downloaded separately.
- **RF-DETR pretrained weights:** Downloaded separately by the RF-DETR package.
- **ESP32-CAM firmware:** Based on the external `esp32cam-rtsp` project.
- **Servo controller firmware:** Not currently included in this repository.
- **Mechanical sorting mechanism:** Developed separately.

Large datasets, model weights, captured images and local configuration files should not be committed to Git.

## Development Status

| Component | Status |
|---|---|
| ESP32-CAM RTSP firmware setup | Tested |
| Camera configuration | Completed |
| RTSP stream tested with VLC | Tested |
| Camera connection from Raspberry Pi | Tested |
| Automatic image capture | Implemented |
| Motion detection | Implemented and tested |
| Waste class configuration | Implemented |
| Basic unit tests | Implemented |
| RF-DETR installation | Tested |
| RF-DETR Small initialization | Tested |
| SortWaste dataset preparation | Prepared and validated once |
| Custom RF-DETR training | Not started |
| Custom model evaluation | Pending |
| AI integration on Raspberry Pi | Pending |
| ESP32 servo communication | Pending |
| Complete automated sorting | Planned |

## Future Work

- Complete dataset preparation.
- Train and evaluate the RF-DETR model.
- Improve recognition of underrepresented classes.
- Integrate AI inference into the Raspberry Pi workflow.
- Implement communication between the Raspberry Pi and the servo controller.
- Integrate the mechanical sorting mechanism.
- Test the complete automated sorting process.

## Contributing

Contributions, suggestions and improvements are welcome.

## License

License information for this project has not yet been defined.

External components and software retain their respective licenses. In particular, the `esp32cam-rtsp` project is licensed under GPL-3.0.
