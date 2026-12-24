# Car Monitoring System

Hệ thống mô phỏng giao tiếp giữa nhiều ô tô (Client) và trung tâm giám sát (Server), sử dụng Python, Socket TCP/UDP, XML-RPC, Message Queue, Publish–Subscribe và Flask Dashboard.

## 1. Yêu cầu
- Python 3.10 trở lên
- pip
- Windows / Linux / macOS

## 2. Cài đặt

Mở terminal tại thư mục dự án:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Nếu PowerShell chặn script, có thể dùng Command Prompt:
```cmd
.venv\Scripts\activate.bat
```

Cài thư viện:
```bash
pip install -r requirements.txt
```

## 3. Chạy Server

```bash
python run_server.py
```

Mở Dashboard: http://127.0.0.1:5000

Các cổng mặc định:
- TCP: 9001
- UDP: 9002
- XML-RPC: 9003
- Flask: 5000

## 4. Chạy các Client

Mở terminal thứ hai:
```bash
python -m client.car_client --id CAR001
```

Mở terminal thứ ba:
```bash
python -m client.car_client --id CAR002
```

Gửi yêu cầu bảo dưỡng qua TCP và thử RPC khi Client khởi động:
```bash
python -m client.car_client --id CAR001 --maintenance --rpc
```

Dừng Client bằng Ctrl+C.

## 5. Kiểm thử các chức năng

### TCP
Chạy Client với `--maintenance`. Dashboard hiển thị yêu cầu trong mục Yêu cầu bảo dưỡng.

### UDP và Streaming
Chạy hai Client. Dashboard cập nhật tốc độ, nhiệt độ, nhiên liệu và áp suất lốp mỗi giây.

### RPC
Trong Dashboard, chọn phép tính và nhập tham số. Kết quả được tính bởi XML-RPC Server.

### Direct Messaging
Chạy CAR001 và CAR002. Trong Dashboard, gửi thông điệp đến CAR002, chọn Direct Messaging.

### Durable Queue
1. Dừng CAR002 bằng Ctrl+C.
2. Trong Dashboard gửi tin đến CAR002, chọn Durable Queue.
3. Tin nhắn được lưu trong `data/offline_messages.json`.
4. Khởi động lại CAR002. Client sẽ nhận tin nhắn trong lần polling tiếp theo.

### Publish–Subscribe
1. Trong Dashboard đăng ký các Subscriber, ví dụ `MONITORING` và `MAINTENANCE`.
2. Tạo tình huống cảnh báo bằng cách thay đổi ngưỡng cảm biến trong `client/car_client.py` hoặc gửi gói UDP có nhiệt độ >= 105°C.
3. Các Subscriber đã đăng ký được ghi nhận trong lịch sử thông điệp.

## 6. Gửi gói UDP cảnh báo để kiểm thử

Mở terminal khác và chạy:
```bash
python -c "import socket,json; s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.sendto(json.dumps({'car_id':'CAR_TEST','speed':40,'temperature':110,'fuel':4,'tire_pressure':32}).encode(),('127.0.0.1',9002)); s.close()"
```

## 7. Cấu trúc thư mục

```text
Car_Monitoring_System/
├── client/
├── server/
├── dashboard/
│   ├── static/
│   └── templates/
├── data/
├── config.py
├── run_server.py
├── requirements.txt
└── README.md
```

## 8. Lưu ý
- UDP không đảm bảo gói tin luôn đến Server; đây là đặc điểm của giao thức.
- Client được xem là trực tuyến nếu đã gửi dữ liệu cảm biến trong 10 giây gần nhất; sau thời gian đó, Direct Messaging sẽ coi Client là ngoại tuyến.
- Tin nhắn gửi đến Client đang trực tuyến được chuyển qua inbox trong bộ nhớ; tin nhắn gửi khi Client ngoại tuyến được lưu bền vững vào JSON và xóa khỏi hàng đợi sau khi Client nhận.
- Bản mô phỏng dùng Message Broker nội bộ trong tiến trình Server, chưa sử dụng RabbitMQ/Kafka.
- Mặc định Server chỉ lắng nghe trên `127.0.0.1`. Để chạy nhiều máy trong mạng LAN, thay `CAR_SERVER_HOST` thành `0.0.0.0`, cấu hình Client trỏ đến IP LAN của Server và mở firewall cho các cổng tương ứng.
