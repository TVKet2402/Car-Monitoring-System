from xmlrpc.server import SimpleXMLRPCServer
from socketserver import ThreadingMixIn

def average_speed(distance_km, time_hours):
    if time_hours <= 0:
        raise ValueError("Thời gian phải lớn hơn 0.")
    return round(float(distance_km) / float(time_hours), 2)

def fuel_consumption(distance_km, fuel_used_liters):
    if distance_km <= 0:
        raise ValueError("Quãng đường phải lớn hơn 0.")
    return round(float(fuel_used_liters) / float(distance_km) * 100, 2)

def estimated_travel_time(distance_km, speed_kmh):
    if speed_kmh <= 0:
        raise ValueError("Tốc độ phải lớn hơn 0.")
    return round(float(distance_km) / float(speed_kmh), 2)

class ThreadedXMLRPCServer(ThreadingMixIn, SimpleXMLRPCServer):
    daemon_threads = True
    allow_reuse_address = True

def start_rpc_server(host, port):
    server = ThreadedXMLRPCServer((host, port), allow_none=True, logRequests=False)
    server.register_function(average_speed, "average_speed")
    server.register_function(fuel_consumption, "fuel_consumption")
    server.register_function(estimated_travel_time, "estimated_travel_time")
    print(f"[RPC] XML-RPC listening on {host}:{port}")
    server.serve_forever()
