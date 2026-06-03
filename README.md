# Apex Retail - Store Intelligence System
**Purplle Tech Challenge 2026 - Round 2 Submission**

An end-to-end AI pipeline that processes raw CCTV footage to track store visitors, generate structured entry events, and compute real-time business metrics (conversion rates, funnels, anomalies).

---

## 🚀 How to Run the Production API (Docker)

The backend is fully containerised as requested. To spin up the API server, run:

```bash
docker compose up --build
```

*The API will be available at `http://localhost:8000`*

---

## 🎥 How to Run the AI Detection Pipeline (Local)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Place the raw CCTV footage in `data/videos/CAM 1.mp4`.
3. Start the YOLOv8 tracking script:
```bash
python pipeline/detect.py
```

*This will open the visual feed and begin streaming `POST` requests to the `/events/ingest` endpoint.*

---

## 📊 Live Endpoints

Once the system is running, you can access the following API endpoints:

* **Health Check:** `http://localhost:8000/health`
* **Store Metrics:** `http://localhost:8000/stores/STORE_BLR_002/metrics`
* **Conversion Funnel:** `http://localhost:8000/stores/STORE_BLR_002/funnel`
* **Anomalies:** `http://localhost:8000/stores/STORE_BLR_002/anomalies`

---

## 📝 Documentation & Architectural Decisions

As per the evaluation framework, detailed reasoning behind the system design, tradeoffs, and AI tooling usage can be found here:

* **[CHOICES.md](/CHOICES.md):** Details on model selection (YOLO Nano), in-memory data storage, and handling real-world ambiguity.
* **[DESIGN.md](/DESIGN.md):** High-level pipeline architecture and transparency regarding AI engineering assistance.
