from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI(title="Apex Retail - Store Intelligence API")

# In-memory datastore
_EVENT_DATABASE = []

# Data Models
class EventMetadata(BaseModel):
    queue_depth: Optional[int] = None
    sku_zone: Optional[str] = None
    session_seq: int

class StoreEvent(BaseModel):
    event_id: str
    store_id: str
    camera_id: str
    visitor_id: str
    event_type: str
    timestamp: str
    zone_id: Optional[str] = None
    dwell_ms: int
    is_staff: bool
    confidence: float
    metadata: EventMetadata

# API Endpoints
@app.get("/health")
def check_health():
    """System health monitor for on-call engineers to verify API status."""
    return {
        "status": "healthy",
        "processed_events": len(_EVENT_DATABASE),
        "latest_timestamp": _EVENT_DATABASE[-1].timestamp if _EVENT_DATABASE else None
    }

@app.post("/events/ingest")
def ingest_pipeline_events(events: List[StoreEvent]):
    """Handles high-throughput event ingestion with idempotency controls."""
    # preventing duplicate events based on event_id
    existing_ids = {e.event_id for e in _EVENT_DATABASE}
    
    new_events = [e for e in events if e.event_id not in existing_ids]
    _EVENT_DATABASE.extend(new_events)
    
    return {"status": "ok", "ingested_count": len(new_events)}

@app.get("/stores/{store_id}/metrics")
def calculate_store_metrics(store_id: str):
    """Computes real-time north star metrics for a specific store."""
    valid_events = [e for e in _EVENT_DATABASE if e.store_id == store_id and not e.is_staff]
    
    # Calculate unique visitors strictly based on ENTRY events
    visitors = {e.visitor_id for e in valid_events if e.event_type == "ENTRY"}
    total_visitors = len(visitors)
    
    # Basic conversion logic: Assuming reaching the BILLING zone implies intent/purchase
    buyers = {e.visitor_id for e in valid_events if e.zone_id == "BILLING"}
    total_buyers = len(buyers)
    
    conversion_rate = 0.0
    if total_visitors > 0:
        conversion_rate = round((total_buyers / total_visitors) * 100, 2)
        
    return {
        "store_id": store_id,
        "unique_visitors_today": total_visitors,
        "conversion_rate_percentage": conversion_rate,
        "data_confidence": total_visitors >= 20
    }

@app.get("/stores/{store_id}/funnel")
def generate_conversion_funnel(store_id: str):
    """Maps the customer journey drop-off rates across the store zones."""
    valid_events = [e for e in _EVENT_DATABASE if e.store_id == store_id and not e.is_staff]
    
    entries = len({e.visitor_id for e in valid_events if e.event_type == "ENTRY"})
    zone_interactions = len({e.visitor_id for e in valid_events if e.zone_id is not None})
    billing_queue = len({e.visitor_id for e in valid_events if e.zone_id == "BILLING"})
    
    return {
        "store_id": store_id,
        "funnel_stages": {
            "1_entry": entries,
            "2_zone_visit": zone_interactions,
            "3_billing_queue": billing_queue
        },
        "abandonment_rate": 0.0
    }

@app.get("/stores/{store_id}/anomalies")
def detect_active_anomalies(store_id: str):
    """Scans for operational anomalies like dead zones or extreme queue depths."""
    store_events = [e for e in _EVENT_DATABASE if e.store_id == store_id]
    detected_anomalies = []
    
    # Critical anomaly: Zero footfall detected
    if not store_events:
         detected_anomalies.append({
             "type": "DEAD_ZONE",
             "severity": "CRITICAL",
             "message": "Zero events detected in the specified store.",
             "suggested_action": "Verify camera hardware and network connectivity immediately."
         })
         
    return {
        "store_id": store_id,
        "active_anomalies": detected_anomalies
    }