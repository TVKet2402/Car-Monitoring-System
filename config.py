import os

HOST = os.getenv("CAR_SERVER_HOST", "127.0.0.1")
TCP_PORT = int(os.getenv("CAR_TCP_PORT", "9001"))
UDP_PORT = int(os.getenv("CAR_UDP_PORT", "9002"))
RPC_PORT = int(os.getenv("CAR_RPC_PORT", "9003"))
WEB_HOST = os.getenv("CAR_WEB_HOST", "127.0.0.1")
WEB_PORT = int(os.getenv("CAR_WEB_PORT", "5000"))

SENSOR_INTERVAL = float(os.getenv("SENSOR_INTERVAL", "1"))
STATE_FILE = os.path.join("data", "server_state.json")
QUEUE_FILE = os.path.join("data", "offline_messages.json")
