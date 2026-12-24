from datetime import datetime
from server import state

def _message(sender, recipient, content, kind):
    return {
        "sender": sender,
        "recipient": recipient,
        "content": content,
        "kind": kind,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }

def direct_message(sender, recipient, content):
    """Trao đổi tạm thời: chỉ chuyển khi người nhận đang trực tuyến."""
    online = state.online_car_ids()
    if recipient not in online:
        return {"ok": False, "message": "Người nhận đang ngoại tuyến; tin nhắn không được lưu."}
    msg = _message(sender, recipient, content, "DIRECT")
    state.deliver_live_message(recipient, msg)
    state.add_message_log(msg)
    return {"ok": True, "message": "Đã chuyển tin nhắn trực tiếp.", "data": msg}

def durable_message(sender, recipient, content):
    """Trao đổi bền vững: lưu vào JSON nếu người nhận chưa trực tuyến."""
    online = state.online_car_ids()
    msg = _message(sender, recipient, content, "QUEUE")
    if recipient in online:
        state.deliver_live_message(recipient, msg)
        state.add_message_log(msg)
        return {"ok": True, "message": "Người nhận trực tuyến; đã chuyển ngay.", "data": msg}
    state.add_offline_message(msg)
    state.add_message_log(msg)
    return {"ok": True, "message": "Người nhận ngoại tuyến; đã lưu vào hàng đợi.", "queued": True}

def receive_messages(car_id):
    return state.take_offline_messages(car_id)

def publish_alert(sender, content):
    subscribers = state.get_subscribers()
    results = []
    for subscriber in subscribers:
        msg = _message(sender, subscriber, content, "PUBSUB")
        state.add_message_log(msg)
        results.append(msg)
    state.add_event("CRITICAL", f"Cảnh báo Pub/Sub từ {sender}: {content}")
    return {"ok": True, "subscribers_notified": len(results), "recipients": subscribers}
