# NAO Vision - Real-Time Object Detection for NAO Robot

A real-time object detection system for the NAO robot using YOLOv8 and the COCO dataset.
The system uses your PC camera to detect objects and sends the results to NAO via a socket
connection. NAO then stops walking, announces what it sees, and resumes walking.

---

## How It Works

The project is split into two parts that communicate through a socket connection:

Part 1 runs on your PC. It opens the camera, runs YOLOv8 object detection, and sends
detected object names to Choregraphe over a local socket connection.

Part 2 runs inside Choregraphe as a Python Script Box. It receives the detected object
names from the PC, stops NAO from walking, makes NAO say what it sees, then resumes walking.

---

## Requirements

### PC Side
- Python 3.12
- Windows 64-bit
- Microsoft Visual C++ Redistributable
- A working webcam

### Robot Side
- NAO robot or Choregraphe virtual robot
- Choregraphe software (uses built-in Python 2.7, no extra installation needed)

---

## Installation

### Step 1 - Clone the repository

```bash
git clone https://github.com/AichaEL225/NAO-Vision.git
cd NAO-Vision
```

### Step 2 - Create a virtual environment with Python 3.12

```bash
py -3.12 -m venv .venv312
.venv312\Scripts\activate
```

### Step 3 - Install dependencies

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install ultralytics opencv-contrib-python
```

---

## Project Structure

```
NAO-Vision/
│
├── pc_detector.py        # Runs on your PC — detection and socket server
├── choregraphe_box.py    # Paste inside a Choregraphe Python Script Box
├── requirements.txt      # Python dependencies
├── .gitignore            # Files excluded from Git
└── README.md             # Project documentation
```

---

## How to Run

### Step 1 - Start the PC detector first

Open a terminal and run:

```bash
.venv312\Scripts\python.exe pc_detector.py
```

Wait until you see this message before moving to Step 2:

```
Waiting for Choregraphe to connect on port 12345...
```

### Step 2 - Set up Choregraphe

1. Open Choregraphe
2. Connect to your NAO robot or virtual robot
3. Create a new behavior
4. Drag a Python Script box onto the diagram
5. Double-click the box to open the script editor
6. Delete everything inside
7. Paste the entire content of choregraphe_box.py
8. Click OK
9. Connect the onStart input to the behavior start

### Step 3 - Play

Click the Play button in Choregraphe. NAO will:
1. Stand up
2. Say "Hello. I am ready. I will walk and tell you what I see."
3. Start walking
4. Stop and announce each detected object
5. Resume walking after speaking

---

## How to Stop Safely

Follow this order to stop without any issues:

1. Press Q on the detection window on your PC
2. NAO will automatically say "Goodbye" and sit down
3. Click the Stop button in Choregraphe
4. Close the terminal

---

## Configuration

### pc_detector.py

```python
MODEL_SIZE     = "yolov8n.pt"   # n=nano, s=small, m=medium, l=large, x=xlarge
CONFIDENCE     = 0.5            # detection threshold (0.0 to 1.0)
SPEAK_COOLDOWN = 4              # seconds between repeating the same object
CAMERA_INDEX   = 0              # 0 = default webcam
WINDOW_WIDTH   = 1280           # detection window width
WINDOW_HEIGHT  = 720            # detection window height
PORT           = 12345          # socket port
```

### choregraphe_box.py

```python
PC_IP   = "127.0.0.1"   # use 127.0.0.1 if NAO and PC are on the same machine
PC_PORT = 12345          # must match the port in pc_detector.py
```

---

## Model Size Options

| Model | Size | Speed | Accuracy |
|---|---|---|---|
| yolov8n.pt | 6 MB | Fastest | Good |
| yolov8s.pt | 22 MB | Fast | Better |
| yolov8m.pt | 50 MB | Medium | Great |
| yolov8l.pt | 84 MB | Slow | Excellent |
| yolov8x.pt | 131 MB | Slowest | Best |

The nano model (yolov8n.pt) is recommended for real-time use.

---

## COCO Dataset Classes (80 Objects)

Person, bicycle, car, motorcycle, airplane, bus, train, truck, boat,
traffic light, fire hydrant, stop sign, parking meter, bench, bird,
cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe, backpack,
umbrella, handbag, tie, suitcase, frisbee, skis, snowboard, sports ball,
kite, baseball bat, baseball glove, skateboard, surfboard, tennis racket,
bottle, wine glass, cup, fork, knife, spoon, bowl, banana, apple,
sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake, chair,
couch, potted plant, bed, dining table, toilet, tv, laptop, mouse,
remote, keyboard, cell phone, microwave, oven, toaster, sink,
refrigerator, book, clock, vase, scissors, teddy bear, hair drier,
toothbrush

---

## Troubleshooting

**Connection refused error in Choregraphe**
Make sure pc_detector.py is running and showing "Waiting for Choregraphe to connect"
before you click Play in Choregraphe.

**No module named ultralytics**
Make sure you installed packages inside the .venv312 virtual environment and not globally.

**OSError: DLL load failed**
Install Microsoft Visual C++ Redistributable from:
https://aka.ms/vs/17/release/vc_redist.x64.exe
Then restart your PC.

**NAO does not speak**
Check that the Choregraphe box is connected to the behavior start input and that
the virtual robot is fully loaded before clicking Play.

**Detection window appears zoomed in**
Adjust WINDOW_WIDTH and WINDOW_HEIGHT in pc_detector.py to match your screen resolution.

---

## Built With

- YOLOv8 by Ultralytics - https://github.com/ultralytics/ultralytics
- OpenCV - https://opencv.org
- COCO Dataset - https://cocodataset.org
- NAOqi SDK - https://developer.softbankrobotics.com
- Choregraphe - https://developer.softbankrobotics.com

---

## License

This project is open source and available under the MIT License.