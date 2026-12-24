import argparse
import json
import random
import socket
import time
from urllib.request import urlopen
from urllib.error import URLError
from xmlrpc.client import ServerProxy
from config import HOST, TCP_PORT, UDP_PORT, RPC_PORT, SENSOR_INTERVAL

def send_sensor(car_id, udp_host, udp_port, values):
    packet = {"car_id": car_id, **values}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.sendto(json.dumps(packet).encode("utf-8"), (udp_host, udp_port))
    finally:
        sock.close()

def send_maintenance(car_id, description, host, port):
    request = {"action": "maintenance", "car_id": car_id, "description": description}
    with socket.create_connection((host, port), timeout=5) as sock:
        sock.sendall((json.dumps(request, ensure_ascii=False) + "\n").encode("utf-8"))
        response = sock.makefile("r", encoding="utf-8").readline()
    print("[TCP] Server:", response.strip())

def run_rpc_demo(host, port):
    with ServerProxy(f"http://{host}:{port}", allow_none=True) as rpc:
        print("[RPC] Tốc độ trung bình:", rpc.average_speed(100, 2), "km/h")
        print("[RPC] Tiêu thụ nhiên liệu:", rpc.fuel_consumption(100, 8), "lít/100 km")
        print("[RPC] Thời gian dự kiến:", rpc.estimated_travel_time(150, 50), "giờ")

def poll_inbox(car_id, web_url):
    try:
        with urlopen(f"{web_url}/api/inbox/{car_id}", timeout=2) as response:
            messages = json.loads(response.read().decode("utf-8"))
        for msg in messages:
            print(f"[MESSAGE] {msg.get('sender')} -> {car_id}: {msg.get('content')} ({msg.get('kind')})")
    except (URLError, TimeoutError, json.JSONDecodeError):
        pass

def main():
    parser = argparse.ArgumentParser(description="Mô phỏng ô tô Client")
    parser.add_argument("--id", default="CAR001", help="Mã ô tô")
    parser.add_argument("--host", default=HOST, help="Địa chỉ Server")
    parser.add_argument("--maintenance", action="store_true", help="Gửi yêu cầu bảo dưỡng khi khởi động")
    parser.add_argument("--rpc", action="store_true", help="Chạy thử 3 hàm RPC khi khởi động")
    parser.add_argument("--interval", type=float, default=SENSOR_INTERVAL, help="Chu kỳ gửi cảm biến (giây)")
    parser.add_argument("--web-url", default=f"http://{HOST}:5000")
    args = parser.parse_args()

    if args.maintenance:
        try:
            send_maintenance(args.id, "Kiểm tra và bảo dưỡng định kỳ", args.host, TCP_PORT)
        except OSError as exc:
            print("[TCP] Không kết nối được:", exc)
    if args.rpc:
        try:
            run_rpc_demo(args.host, RPC_PORT)
        except OSError as exc:
            print("[RPC] Không kết nối được:", exc)

    speed, temp, fuel, pressure = 55.0, 85.0, 80.0, 32.0
    print(f"[CLIENT] {args.id} đang gửi dữ liệu. Nhấn Ctrl+C để dừng.")
    while True:
        speed = max(0, min(130, speed + random.uniform(-8, 8)))
        temp = max(65, min(115, temp + random.uniform(-2, 2)))
        fuel = max(0, fuel - random.uniform(0.01, 0.08))
        pressure = max(18, min(45, pressure + random.uniform(-0.2, 0.2)))
        values = {
            "speed": round(speed, 1),
            "temperature": round(temp, 1),
            "fuel": round(fuel, 1),
            "tire_pressure": round(pressure, 1),
        }
        try:
            send_sensor(args.id, args.host, UDP_PORT, values)
            print(f"[UDP] {args.id}: {values}")
        except OSError as exc:
            print("[UDP] Lỗi gửi dữ liệu:", exc)
        poll_inbox(args.id, args.web_url)
        time.sleep(max(0.2, args.interval))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[CLIENT] Đã dừng.")
