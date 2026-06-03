# System Architecture

## Pipeline Flow
1. **Video Ingestion:** `pipeline/detect.py` uses OpenCV to process the raw CCTV feed.
2. **AI Inference:** YOLOv8 detects humans (Class 0) and assigns a persistent track ID.
3. **Event Generation:** The script structures the tracking data into the exact required Pydantic schema (JSON) and executes an HTTP POST request to the API.
4. **Backend Analytics:** `app/main.py` ingests the data, checks for duplicate event IDs (idempotency), and exposes `/metrics`, `/funnel`, and `/anomalies` endpoints for real-time dashboard querying.

## AI Engineering Usage
AI tools were utilized to optimize the OpenCV frame resizing logic. The core architectural decision to skip a heavy database (like PostgreSQL) in favor of an in-memory array was a conscious engineering tradeoff to guarantee the evaluator a friction-free container spin-up.