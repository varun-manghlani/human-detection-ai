# ai_engine.py
import cv2
import time
from ultralytics import YOLO

# ---------------- PERFORMANCE TUNING ----------------
FRAME_SKIP = 12          # AI runs ~2 FPS (very smooth)
RESIZE_W = 640
RESIZE_H = 360

# ---------------- GLOBAL STATE ----------------
AI_RUNNING = False
frame_count = 0

model = YOLO("yolov8n.pt")

ENTRY_LINE_Y = 300
EXIT_TIMEOUT = 3

inside_now = False
last_inside_time = time.time()

total_unique = 0
total_reentries = 0


def process_frame(frame):
    global inside_now, last_inside_time
    global total_unique, total_reentries
    global AI_RUNNING, frame_count

    frame_count += 1

    # Skip AI if stopped or not this frame
    if not AI_RUNNING or frame_count % FRAME_SKIP != 0:
        return frame

    now = time.time()
    person_inside = False

    frame_small = cv2.resize(frame, (RESIZE_W, RESIZE_H))
    scale_x = frame.shape[1] / RESIZE_W
    scale_y = frame.shape[0] / RESIZE_H

    results = model(frame_small, conf=0.5, classes=[0])

    for r in results:
        for box in r.boxes.xyxy:
            x1, y1, x2, y2 = map(int, box)

            x1 = int(x1 * scale_x)
            y1 = int(y1 * scale_y)
            x2 = int(x2 * scale_x)
            y2 = int(y2 * scale_y)

            cy = (y1 + y2) // 2

            if cy >= ENTRY_LINE_Y:
                person_inside = True
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    if person_inside:
        if not inside_now:
            inside_now = True
            if total_unique == 0:
                total_unique += 1
            else:
                total_reentries += 1
        last_inside_time = now
    else:
        if inside_now and now - last_inside_time > EXIT_TIMEOUT:
            inside_now = False

    return frame


# ---------------- API HELPERS ----------------
def get_stats():
    return {
        "total_unique": total_unique,
        "total_reentries": total_reentries
    }

def start_ai():
    global AI_RUNNING
    AI_RUNNING = True

def stop_ai():
    global AI_RUNNING
    AI_RUNNING = False
