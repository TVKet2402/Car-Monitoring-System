import json
import socketserver
from server import state

class TCPHandler(socketserver.StreamRequestHandler):
    def handle(self):
        for raw in self.rfile:
            try:
                request = json.loads(raw.decode("utf-8"))
                if request.get("action") == "maintenance":
                    car_id = request.get("car_id", "UNKNOWN")
                    description = request.get("description", "Yêu cầu kiểm tra")
                    item = {"car_id": car_id, "description": description, "status": "RECEIVED"}
                    state.add_maintenance(item)
                    response = {"status": "success", "message": "Yêu cầu bảo dưỡng đã được tiếp nhận.", "data": item}
                else:
                    response = {"status": "error", "message": "Hành động không được hỗ trợ."}
            except (json.JSONDecodeError, UnicodeDecodeError):
                response = {"status": "error", "message": "Dữ liệu JSON không hợp lệ."}
            self.wfile.write((json.dumps(response, ensure_ascii=False) + "\n").encode("utf-8"))

class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def start_tcp_server(host, port):
    server = ReusableTCPServer((host, port), TCPHandler)
    print(f"[TCP] Listening on {host}:{port}")
    server.serve_forever()
