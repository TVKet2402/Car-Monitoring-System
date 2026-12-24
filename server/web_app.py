from flask import Flask, jsonify, render_template, request
from xmlrpc.client import ServerProxy
from config import HOST, RPC_PORT
from server import state
from server.message_broker import direct_message, durable_message

app = Flask(__name__, template_folder="../dashboard/templates",
            static_folder="../dashboard/static")

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/api/state")
def api_state():
    return jsonify(state.snapshot())

@app.get("/api/queue")
def api_queue():
    return jsonify(state.pending_messages())

@app.post("/api/subscribe")
def api_subscribe():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    if not name:
        return jsonify({"ok": False, "message": "Nhập tên Subscriber."}), 400
    state.add_subscriber(name)
    return jsonify({"ok": True, "message": f"{name} đã đăng ký nhận cảnh báo."})

@app.post("/api/message")
def api_message():
    data = request.get_json(silent=True) or {}
    sender = str(data.get("sender", "DASHBOARD")).strip()
    recipient = str(data.get("recipient", "")).strip()
    content = str(data.get("content", "")).strip()
    mode = data.get("mode", "direct")
    if not recipient or not content:
        return jsonify({"ok": False, "message": "Vui lòng nhập người nhận và nội dung."}), 400
    result = (durable_message if mode == "queue" else direct_message)(sender, recipient, content)
    return jsonify(result), (200 if result["ok"] else 409)

@app.post("/api/rpc")
def api_rpc():
    data = request.get_json(silent=True) or {}
    method = data.get("method")
    try:
        with ServerProxy(f"http://{HOST}:{RPC_PORT}", allow_none=True) as rpc:
            if method == "average_speed":
                result = rpc.average_speed(data.get("distance", 0), data.get("time", 0))
                unit = "km/h"
            elif method == "fuel_consumption":
                result = rpc.fuel_consumption(data.get("distance", 0), data.get("fuel", 0))
                unit = "lít/100 km"
            elif method == "estimated_travel_time":
                result = rpc.estimated_travel_time(data.get("distance", 0), data.get("speed", 0))
                unit = "giờ"
            else:
                return jsonify({"ok": False, "message": "RPC method không hợp lệ."}), 400
        return jsonify({"ok": True, "result": result, "unit": unit})
    except Exception as exc:
        return jsonify({"ok": False, "message": str(exc)}), 400

@app.get("/api/inbox/<car_id>")
def api_inbox(car_id):
    from server.message_broker import receive_messages
    return jsonify(receive_messages(car_id))
