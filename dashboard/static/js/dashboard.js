const $ = (id) => document.getElementById(id);
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function api(url, options={}) {
  const response = await fetch(url, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.message || "Yêu cầu thất bại");
  return data;
}
function renderCars(cars) {
  $("carCount").textContent = cars.length;
  $("carsGrid").innerHTML = cars.length ? cars.map(car => `
    <article class="car-card">
      <div class="car-head"><span class="car-id">🚘 ${esc(car.car_id)}</span><span class="online">● ĐANG KẾT NỐI</span></div>
      <div class="metrics">
        <div class="metric"><span>Tốc độ</span><b>${esc(car.speed)} <small>km/h</small></b></div>
        <div class="metric"><span>Nhiệt độ</span><b>${esc(car.temperature)} <small>°C</small></b></div>
        <div class="metric"><span>Nhiên liệu</span><b>${esc(car.fuel)} <small>%</small></b></div>
        <div class="metric"><span>Áp suất lốp</span><b>${esc(car.tire_pressure)} <small>PSI</small></b></div>
      </div><div class="car-foot">Cập nhật: ${esc(car.updated_at)} · ${esc(car.address)}</div>
    </article>`).join("") : '<div class="empty">Chưa có ô tô gửi dữ liệu. Hãy khởi chạy Client.</div>';
}
function renderList(id, items, critical=false) {
  $(id).innerHTML = items.length ? items.map(item => `<div class="list-item ${critical && item.level==="CRITICAL"?"critical":""}">${esc(item.message || item.description)}<small>${esc(item.time || "")}${item.car_id ? " · "+esc(item.car_id):""}</small></div>`).join("") : '<div class="empty">Chưa có dữ liệu.</div>';
}
async function refresh() {
  try {
    const data = await api("/api/state");
    renderCars(data.cars);
    renderList("events", data.events, true);
    renderList("maintenance", data.maintenance);
    $("alertCount").textContent = data.events.length;
    $("maintenanceCount").textContent = data.maintenance.length;
    $("serverTime").textContent = data.server_time || "";
    $("subscribers").innerHTML = data.subscribers.map(s => `<span class="chip">${esc(s)}</span>`).join("") || '<span class="empty">Chưa có Subscriber.</span>';
    $("messageLog").innerHTML = data.messages.length ? data.messages.map(m => `<tr><td>${esc(m.time || m.created_at)}</td><td>${esc(m.kind)}</td><td>${esc(m.sender)}</td><td>${esc(m.recipient)}</td><td>${esc(m.content)}</td></tr>`).join("") : '<tr><td colspan="5" class="empty">Chưa có thông điệp.</td></tr>';
    const queue = await api("/api/queue");
    $("queueCount").textContent = queue.length;
  } catch (err) { console.error(err); }
}
$("messageForm").addEventListener("submit", async e => {
  e.preventDefault();
  try {
    const result = await api("/api/message", {method:"POST", body:JSON.stringify({
      sender:$("sender").value, recipient:$("recipient").value, content:$("content").value, mode:$("messageMode").value
    })});
    $("messageResult").textContent = result.message;
    $("content").value = "";
    refresh();
  } catch(err) { $("messageResult").textContent = err.message; }
});
$("subscribeForm").addEventListener("submit", async e => {
  e.preventDefault();
  try {
    const result = await api("/api/subscribe", {method:"POST", body:JSON.stringify({name:$("subscriberName").value})});
    $("subscriberName").value = "";
    $("messageResult").textContent = result.message;
    refresh();
  } catch(err) { $("messageResult").textContent = err.message; }
});
function updateRpcFields() {
  const method = $("rpcMethod").value;
  $("timeField").hidden = method !== "average_speed";
  $("fuelField").hidden = method !== "fuel_consumption";
  $("speedField").hidden = method !== "estimated_travel_time";
}
$("rpcMethod").addEventListener("change", updateRpcFields);
$("rpcForm").addEventListener("submit", async e => {
  e.preventDefault();
  const method = $("rpcMethod").value;
  const body = {method, distance:Number($("distance").value)};
  if (method === "average_speed") body.time = Number($("time").value);
  if (method === "fuel_consumption") body.fuel = Number($("fuel").value);
  if (method === "estimated_travel_time") body.speed = Number($("speed").value);
  try {
    const result = await api("/api/rpc", {method:"POST", body:JSON.stringify(body)});
    $("rpcResult").textContent = `Kết quả từ RPC Server: ${result.result} ${result.unit}`;
  } catch(err) { $("rpcResult").textContent = "Lỗi RPC: " + err.message; }
});
updateRpcFields();
refresh();
setInterval(refresh, 1000);
