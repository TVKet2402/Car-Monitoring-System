import json
import socket
import time
from server import state
from server.message_broker import publish_alert

def start_udp_server(host, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((host, port))
    print(f"[UDP] Listening on {host}:{port}")
    last_alert = {}
    while True:
        raw, address = sock.recvfrom(65535)
        try:
            data = json.loads(raw.decode("utf-8"))
            if state.update_car(data, f"{address[0]}:{address[1]}"):
                car_id = str(data.get("car_id", "UNKNOWN"))
                temp = float(data.get("temperature", 0))
                fuel = float(data.get("fuel", 0))
                pressure = float(data.get("tire_pressure", 0))
                checks = [
                    ("temperature", temp >= 105, f"Nhiệt độ động cơ nguy hiểm: {temp}°C"),
                    ("fuel", fuel <= 5, f"Nhiên liệu ở mức rất thấp: {fuel}%"),
                    ("tire", pressure < 20 or pressure > 42, f"Áp suất lốp nguy hiểm: {pressure} PSI"),
                ]
                for key, triggered, message in checks:
                    alert_key = (car_id, key)
                    if triggered and time.time() - last_alert.get(alert_key, 0) >= 30:
                        publish_alert(car_id, message)
                        last_alert[alert_key] = time.time()
        except (ValueError, TypeError, UnicodeDecodeError, json.JSONDecodeError):
            state.add_event("ERROR", f"Gói UDP không hợp lệ từ {address}")
