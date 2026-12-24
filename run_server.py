import threading
from config import HOST, TCP_PORT, UDP_PORT, RPC_PORT, WEB_HOST, WEB_PORT
from server import state
from server.tcp_server import start_tcp_server
from server.udp_server import start_udp_server
from server.rpc_server import start_rpc_server
from server.web_app import app

def start_background(target, *args):
    thread = threading.Thread(target=target, args=args, daemon=True)
    thread.start()
    return thread

if __name__ == "__main__":
    state.load_persistent_data()
    print("=== CAR MONITORING SERVER ===")
    start_background(start_tcp_server, HOST, TCP_PORT)
    start_background(start_udp_server, HOST, UDP_PORT)
    start_background(start_rpc_server, HOST, RPC_PORT)
    print(f"[WEB] Dashboard: http://{WEB_HOST}:{WEB_PORT}")
    app.run(host=WEB_HOST, port=WEB_PORT, threaded=True, use_reloader=False)
