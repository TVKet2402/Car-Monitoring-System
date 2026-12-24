import json
import os
import threading
from datetime import datetime, timezone
from config import STATE_FILE, QUEUE_FILE

_lock = threading.RLock()
_cars = {}
_events = []
_maintenance = []
_messages = []
_subscribers = set()
_live_inboxes = {}

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

def _load_json(path, default):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default

def _save_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
    os.replace(temp, path)

def load_persistent_data():
    global _messages
    with _lock:
        _messages = _load_json(QUEUE_FILE, [])

def save_queue():
    with _lock:
        _save_json(QUEUE_FILE, _messages)

def update_car(data, address=None):
    car_id = str(data.get("car_id", "")).strip()
    if not car_id:
        return False
    clean = {
        "car_id": car_id,
        "speed": float(data.get("speed", 0)),
        "temperature": float(data.get("temperature", 0)),
        "fuel": float(data.get("fuel", 0)),
        "tire_pressure": float(data.get("tire_pressure", 0)),
        "updated_at": now_iso(),
        "address": str(address or ""),
        "online": True,
    }
    with _lock:
        _cars[car_id] = clean
        if clean["temperature"] >= 105:
            add_event_locked("CRITICAL", f"{car_id}: Nhiệt độ động cơ cao ({clean['temperature']}°C)")
        elif clean["temperature"] >= 95:
            add_event_locked("WARNING", f"{car_id}: Nhiệt độ động cơ tăng cao ({clean['temperature']}°C)")
        if clean["fuel"] <= 10:
            add_event_locked("WARNING", f"{car_id}: Nhiên liệu thấp ({clean['fuel']}%)")
        if clean["tire_pressure"] < 25 or clean["tire_pressure"] > 40:
            add_event_locked("WARNING", f"{car_id}: Áp suất lốp bất thường ({clean['tire_pressure']} PSI)")
    return True

def add_event_locked(level, message):
    _events.insert(0, {"level": level, "message": message, "time": now_iso()})
    del _events[100:]

def add_event(level, message):
    with _lock:
        add_event_locked(level, message)

def add_maintenance(item):
    with _lock:
        item = dict(item)
        item["time"] = now_iso()
        _maintenance.insert(0, item)
        del _maintenance[100:]

def add_message_log(item):
    with _lock:
        item = dict(item)
        item["time"] = now_iso()
        _messages_log_insert(item)

_messages_log = []
def _messages_log_insert(item):
    _messages_log.insert(0, item)
    del _messages_log[100:]

def set_subscribers(subscribers):
    with _lock:
        _subscribers.clear()
        _subscribers.update(subscribers)

def add_subscriber(name):
    with _lock:
        _subscribers.add(str(name))

def get_subscribers():
    with _lock:
        return sorted(_subscribers)

def snapshot():
    with _lock:
        return {
            "cars": [dict(v) for v in _cars.values()],
            "events": [dict(v) for v in _events[:30]],
            "maintenance": [dict(v) for v in _maintenance[:20]],
            "messages": [dict(v) for v in _messages_log[:30]],
            "subscribers": sorted(_subscribers),
            "server_time": now_iso(),
        }

def get_car(car_id):
    with _lock:
        item = _cars.get(car_id)
        return dict(item) if item else None

def online_car_ids(timeout_seconds=10):
    from datetime import datetime, timezone
    with _lock:
        result = set()
        now = datetime.now(timezone.utc).astimezone()
        for car_id, car in _cars.items():
            try:
                updated = datetime.fromisoformat(car["updated_at"])
                if (now - updated).total_seconds() <= timeout_seconds:
                    result.add(car_id)
            except (ValueError, TypeError, KeyError):
                pass
        return result

def deliver_live_message(recipient, message):
    with _lock:
        _live_inboxes.setdefault(recipient, []).append(message)

def add_offline_message(message):
    with _lock:
        _messages.append(message)
        _save_json(QUEUE_FILE, _messages)

def take_offline_messages(recipient):
    with _lock:
        found = list(_live_inboxes.pop(recipient, []))
        found.extend([m for m in _messages if m.get("recipient") == recipient])
        if found:
            _messages[:] = [m for m in _messages if m.get("recipient") != recipient]
            _save_json(QUEUE_FILE, _messages)
        return found

def pending_messages():
    with _lock:
        return [dict(m) for m in _messages]
