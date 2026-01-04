# Human Detection & Re-Entry System

AI-based human detection system with:

- Start/Stop Camera control
- Unique & Re-entry counting
- FastAPI backend
- React frontend dashboard
- YOLOv8 inference

## Tech Stack

- Python, FastAPI, OpenCV
- YOLOv8
- React (Vite)
- MJPEG streaming

## How to Run

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```
