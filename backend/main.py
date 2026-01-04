from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
import cv2
import threading
import time

from ai_engine import process_frame, get_stats, start_ai, stop_ai

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- CAMERA STATE ----------------
CAMERA_RUNNING = False
cap = None
latest_frame = None
lock = threading.Lock()
shutdown_event = threading.Event()


def camera_loop():
    global latest_frame, cap

    while not shutdown_event.is_set():
        if not CAMERA_RUNNING or cap is None:
            time.sleep(0.1)
            continue

        ret, frame = cap.read()
        if not ret:
            time.sleep(0.05)
            continue

        frame = process_frame(frame)

        with lock:
            latest_frame = frame


threading.Thread(target=camera_loop, daemon=True).start()


def video_generator():
    while not shutdown_event.is_set():
        if not CAMERA_RUNNING:
            time.sleep(0.1)
            continue

        with lock:
            if latest_frame is None:
                continue
            _, jpeg = cv2.imencode(".jpg", latest_frame)

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + jpeg.tobytes()
            + b"\r\n"
        )

        time.sleep(0.08)   # ~12 FPS stream


# ---------------- API ROUTES ----------------
@app.get("/video")
def video_feed():
    return StreamingResponse(
        video_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.get("/stats")
def stats():
    return JSONResponse(get_stats())


@app.post("/camera/start")
def start_camera():
    global CAMERA_RUNNING, cap

    if cap is None:
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    CAMERA_RUNNING = True
    start_ai()

    return {"status": "Camera + AI started"}


@app.post("/camera/stop")
def stop_camera():
    global CAMERA_RUNNING, cap

    CAMERA_RUNNING = False
    stop_ai()

    if cap is not None:
        cap.release()
        cap = None

    return {"status": "Camera + AI stopped"}


# ---------------- GRACEFUL SHUTDOWN ----------------
@app.on_event("shutdown")
def shutdown():
    global cap
    shutdown_event.set()

    if cap is not None:
        cap.release()

