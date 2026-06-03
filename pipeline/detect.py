import cv2
import uuid
import json
import requests
from datetime import datetime, timezone
from ultralytics import YOLO

def start_store_tracking(video_source):
    print(f"[INFO] Initializing video stream: {video_source}")
    
    # Using light yolov8 nano model for optimal CPU performance
    model = YOLO('yolov8n.pt') 
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print(f"[ERROR] Failed to open video file: {video_source}")
        return

    tracked_customers = set()
    ingest_url = "http://127.0.0.1:8000/events/ingest"

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("[INFO] Video stream ended or corrupted.")
            break
        
        # Tracking class 0 (person) with persistent frame IDs
        results = model.track(frame, persist=True, classes=[0], conf=0.3, verbose=False)
        
        if results[0].boxes is not None and results[0].boxes.id is not None:
            current_ids = results[0].boxes.id.int().cpu().tolist()
            
            for track_id in current_ids:
                if track_id not in tracked_customers:
                    tracked_customers.add(track_id)
                    
                    # Constructing  schema
                    payload = {
                        "event_id": str(uuid.uuid4()),
                        "store_id": "STORE_BLR_002",
                        "camera_id": "CAM_ENTRY_01",
                        "visitor_id": f"VIS_{track_id}",
                        "event_type": "ENTRY",
                        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "zone_id": None,
                        "dwell_ms": 0,
                        "is_staff": False,
                        "confidence": 0.90,
                        "metadata": {
                            "queue_depth": None,
                            "sku_zone": None,
                            "session_seq": 1
                        }
                    }
                    
                    # Streaming generated event to the local API endpoint
                    try:
                        resp = requests.post(ingest_url, json=[payload])
                        if resp.status_code == 200:
                            print(f"[API] Logged entry for visitor: VIS_{track_id}")
                        else:
                            print(f"[WARNING] API ingestion flagged code {resp.status_code}")
                    except Exception as err:
                        print(f"[CRITICAL] Backend connection failed. Is server live? Details: {err}")

        # Rendering annotated frame scaled to fit average display metrics
        visuals = results[0].plot()
        display_frame = cv2.resize(visuals, (1024, 576))
        cv2.imshow("Apex Retail - Live Store Intelligence", display_frame)
        
        # Standard exit handler triggered via keyboard interrupt 'q'
        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("[INFO] Terminating tracking pipeline manually.")
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # using sample footage for testing; replace with live stream URL or camera index for production deployment
    sample_footage = "data/videos/CAM 1.mp4" 
    start_store_tracking(sample_footage)