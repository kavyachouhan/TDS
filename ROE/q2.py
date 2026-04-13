import os
from collections import OrderedDict
from datetime import datetime
from threading import Lock
from typing import Optional, Tuple, Dict, Any

import pandas as pd
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware

CSV_PATH = os.getenv("SENSOR_CSV_PATH", "q-fastapi-timeseries-cache.csv")

# --- Load once, normalize to UTC (tz-aware) ---
df = pd.read_csv(CSV_PATH)
df.columns = [c.strip().lower() for c in df.columns]
if "timestamp" not in df.columns or "value" not in df.columns:
    raise RuntimeError("CSV must include at least 'timestamp' and 'value' columns.")

# Parse all timestamps as UTC tz-aware (naive inputs are assumed UTC)
df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
df = df.dropna(subset=["timestamp"])

for col in ("location", "sensor"):
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

app = FastAPI(title="SmartFactory Sensor Analytics")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class LRUCache:
    def __init__(self, maxsize: int = 2048):
        self.maxsize = maxsize
        self._store: "OrderedDict[Tuple[Any, ...], Dict[str, Any]]" = OrderedDict()
        self._lock = Lock()
    def get(self, key):
        with self._lock:
            if key in self._store:
                self._store.move_to_end(key)
                return True, self._store[key]
            return False, None
    def set(self, key, value):
        with self._lock:
            self._store[key] = value
            self._store.move_to_end(key)
            if len(self._store) > self.maxsize:
                self._store.popitem(last=False)

cache = LRUCache()

def parse_date(s: Optional[str]) -> Optional[pd.Timestamp]:
    if not s:
        return None
    try:
        # Parse as UTC tz-aware; date-only strings become 00:00:00Z
        return pd.to_datetime(s, errors="raise", utc=True)
    except Exception:
        # Last-resort ISO handling (still force UTC)
        try:
            return pd.to_datetime(datetime.fromisoformat(s), utc=True)
        except Exception:
            raise ValueError(
                f"Invalid date format: {s}. Use ISO like '2025-10-31' or '2025-10-31T13:30:00Z'."
            )

def make_key(location, sensor, start_date, end_date):
    return (
        (location or "").strip().lower(),
        (sensor or "").strip().lower(),
        (start_date or "").strip(),
        (end_date or "").strip(),
    )

def compute_stats(
    location: Optional[str],
    sensor: Optional[str],
    start_ts: Optional[pd.Timestamp],
    end_ts: Optional[pd.Timestamp],
) -> Dict[str, Any]:
    subset = df

    if location:
        subset = subset[subset["location"] == location]
    if sensor:
        subset = subset[subset["sensor"] == sensor]
    if start_ts is not None:
        subset = subset[subset["timestamp"] >= start_ts]
    if end_ts is not None:
        subset = subset[subset["timestamp"] <= end_ts]

    values = pd.to_numeric(subset["value"], errors="coerce").dropna()
    count = int(values.shape[0])
    if count == 0:
        return {"count": 0, "avg": None, "min": None, "max": None}
    return {
        "count": count,
        "avg": float(round(values.mean(), 4)),
        "min": float(round(values.min(), 4)),
        "max": float(round(values.max(), 4)),
    }

@app.get("/stats")
def stats(
    response: Response,
    location: Optional[str] = Query(None, description="Filter by location"),
    sensor: Optional[str]   = Query(None, description="Filter by sensor"),
    start_date: Optional[str] = Query(None, description="ISO date/datetime, inclusive start (assumed UTC if no tz)"),
    end_date: Optional[str]   = Query(None, description="ISO date/datetime, inclusive end (assumed UTC if no tz)"),
):
    key = make_key(location, sensor, start_date, end_date)
    hit, cached = cache.get(key)
    if hit:
        response.headers["X-Cache"] = "HIT"
        return {"stats": cached}

    try:
        sd = parse_date(start_date)
        ed = parse_date(end_date)
        if sd and ed and ed < sd:
            raise ValueError("end_date must be greater than or equal to start_date.")
    except ValueError as e:
        response.headers["X-Cache"] = "MISS"
        return {"error": str(e)}

    result = compute_stats(
        location.strip().lower() if location else None,
        sensor.strip().lower() if sensor else None,
        sd,
        ed,
    )
    cache.set(key, result)
    response.headers["X-Cache"] = "MISS"
    return {"stats": result}

@app.get("/")
def root():
    return {"message": "SmartFactory Sensor Analytics is running. Try GET /stats"}