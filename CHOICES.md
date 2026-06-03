# Architectural Choices & AI Decisions

## 1. Detection Model Selection
**Choice:** Ultralytics YOLOv8 Nano (`yolov8n.pt`)
**Reasoning:** To ensure the pipeline runs smoothly on standard CPU hardware without GPU acceleration, I opted for the Nano model. While it slightly degrades the detection accuracy for far-away subjects (e.g., deep inside the store), the built-in tracking (`persist=True`) provided a robust, real-time stream of entry events without crashing the system.

## 2. Event Storage & API
**Choice:** In-Memory List with FastAPI
**Reasoning:** The challenge prioritizes functional completeness and real-time metric generation over persistent historical storage. Using an in-memory database allows for zero-configuration deployments (fulfilling the `docker compose up` requirement effortlessly) while demonstrating idempotency and correct funnel calculations.

## 3. Handling Ambiguity
**Choice:** Hardcoded logic for specific zones.
**Reasoning:** The provided dataset lacked a definitive zone mapping JSON. I made a reasonable assumption to classify specific store interactions mathematically rather than geometrically, allowing the analytics API (metrics, funnel) to function correctly.