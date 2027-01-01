"""Bài 11 - REST API quản lý đơn hàng, xác thực JWT và liên kết HATEOAS."""
import json
import logging
import secrets
import sys
import time
import webbrowser
from pathlib import Path
from threading import Event, Thread
from urllib.error import HTTPError
from urllib.request import Request, ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parent
# Gói Python thuần để chạy ngoại tuyến. Có thể thay bằng pip install -r requirements.txt.
if (ROOT / "thu-vien.zip").is_file():
    sys.path.insert(0, str(ROOT / "thu-vien.zip"))
import jwt
from flask import Flask, jsonify, request, render_template_string, send_file
from werkzeug.serving import make_server

app = Flask(__name__, static_folder=None)
app.json.ensure_ascii = False
app.config["MAX_CONTENT_LENGTH"] = 16384
BASE = "/api/v1/orders"
KEY = secrets.token_bytes(32)
ORDERS = {}
stop = Event()
next_id = 100
TRANSITIONS = {"NEW": {"pay": "PAID", "cancel": "CANCELLED"},
               "PAID": {"ship": "SHIPPED"}, "CANCELLED": {}, "SHIPPED": {}}


def log(text):
    print(text, flush=True)
    print(text, file=output, flush=True)


def token(lifetime=3600):
    return jwt.encode({"sub": "demo", "exp": int(time.time()) + lifetime}, KEY, algorithm="HS256")


@app.before_request
def authorize():
    if request.path in ("/", "/openapi.yaml"):
        return
    scheme, _, value = request.headers.get("Authorization", "").partition(" ")
    try:
        if scheme.lower() != "bearer" or not value:
            raise jwt.InvalidTokenError()
        jwt.decode(value, KEY, algorithms=["HS256"], options={"require": ["exp", "sub"]})
    except jwt.InvalidTokenError:
        return jsonify(error="Thiếu JWT hoặc JWT không hợp lệ"), 401, {"WWW-Authenticate": "Bearer"}


@app.after_request
def trace(response):
    if request.path.startswith(BASE):
        item = response.get_json(silent=True) or {}
        detail = ""
        if "status" in item:
            detail = " | " + item["status"] + " | " + ", ".join(item["_links"])
        elif "error" in item:
            detail = " | " + item["error"]
        log(f"{request.method:6} {request.path} -> {response.status_code}{detail}")
    response.headers["Cache-Control"] = "no-store"
    return response


def describe(order):
    url = f"{BASE}/{order['id']}"
    links = {"self": {"href": url, "method": "GET"}}
    for action in TRANSITIONS[order["status"]]:
        links[action] = {"href": url + "/" + action, "method": "POST"}
    return {**order, "_links": links}


def fields():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {"product", "quantity"}:
        return None
    name, qty = data["product"], data["quantity"]
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80:
        return None
    if type(qty) is not int or not 1 <= qty <= 999:
        return None
    return {"product": name.strip(), "quantity": qty}


@app.route(BASE, methods=["GET", "POST"])
def collection():
    global next_id
    if request.method == "GET":
        return jsonify(items=[describe(o) for o in ORDERS.values()])
    data = fields()
    if not data:
        return jsonify(error="Kiểm tra tên sản phẩm và số lượng"), 400
    next_id += 1
    order = {"id": next_id, "status": "NEW", **data}
    ORDERS[next_id] = order
    return jsonify(describe(order)), 201, {"Location": f"{BASE}/{next_id}"}


@app.route(BASE + "/<int:oid>", methods=["GET", "PUT", "DELETE"])
def item(oid):
    order = ORDERS.get(oid)
    if not order:
        return jsonify(error="Không tìm thấy đơn"), 404
    if request.method == "PUT":
        if order["status"] != "NEW":
            return jsonify(error="Chỉ sửa được đơn mới"), 409
        data = fields()
        if not data:
            return jsonify(error="Dữ liệu không hợp lệ"), 400
        order.update(data)
    if request.method == "DELETE":
        if order["status"] not in ("NEW", "CANCELLED"):
            return jsonify(error="Không được xóa đơn đã thanh toán"), 409
        del ORDERS[oid]
        return "", 204
    return jsonify(describe(order))


@app.post(BASE + "/<int:oid>/<action>")
def transition(oid, action):
    order = ORDERS.get(oid)
    if not order or action not in ("pay", "cancel", "ship"):
        return jsonify(error="Không tìm thấy đơn hoặc hành động"), 404
    target = TRANSITIONS[order["status"]].get(action)
    if not target:
        return jsonify(error="Không thể chuyển trạng thái"), 409
    order["status"] = target
    return jsonify(describe(order))


@app.get("/")
def home():
    return render_template_string((ROOT / "index.html").read_text(encoding="utf-8"), token=token())


@app.get("/openapi.yaml")
def spec():
    return send_file(ROOT / "openapi.yaml", mimetype="application/yaml")


@app.post("/stop")
def shutdown():
    stop.set()
    return "", 204


def test(url):
    http = build_opener(ProxyHandler({}))
    bearer = token()

    def check(method, path, expected, body=None, auth=bearer):
        headers = {"Content-Type": "application/json"}
        if auth:
            headers["Authorization"] = "Bearer " + auth
        raw = json.dumps(body).encode() if body is not None else None
        req = Request(url + BASE + path, raw, headers, method=method)
        try:
            reply = http.open(req, timeout=6)
        except HTTPError as exc:
            reply = exc
        with reply:
            assert reply.status == expected, (method, path, reply.status)
            return json.loads(reply.read() or b"{}")

    for invalid in (None, "invalid", token(-10)):
        check("GET", "", 401, auth=invalid)
    check("POST", "", 400, {"product": "Sổ", "quantity": 0})
    data = {"product": "Sổ tay", "quantity": 1}
    order = check("POST", "", 201, data)
    path = "/" + str(order["id"])
    assert set(order["_links"]) == {"self", "pay", "cancel"}
    check("GET", "", 200)
    check("GET", path, 200)
    check("PUT", path, 200, {**data, "quantity": 2})
    check("POST", path + "/ship", 409)
    paid = check("POST", path + "/pay", 200)
    assert set(paid["_links"]) == {"self", "ship"} and paid["quantity"] == 2
    check("DELETE", path, 409)
    check("POST", path + "/cancel", 409)
    shipped = check("POST", path + "/ship", 200)
    assert shipped["status"] == "SHIPPED" and list(shipped["_links"]) == ["self"]
    cancelled = check("POST", "", 201, data)
    path = "/" + str(cancelled["id"])
    check("POST", path + "/cancel", 200)
    check("DELETE", path, 204)
    check("GET", path, 404)
    log("\nĐẠT | 17 yêu cầu HTTP, kiểm tra JWT, CRUD và chuyển trạng thái.")


def main():
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    log("BÀI 11  |  REST API QUẢN LÝ ĐƠN HÀNG  |  JWT + HATEOAS")
    with make_server("127.0.0.1", 0, app) as srv:
        url = f"http://127.0.0.1:{srv.server_port}"
        thread = Thread(target=srv.serve_forever, args=(0.1,), daemon=True)
        thread.start()
        try:
            test(url)
            ORDERS.clear()
            if "--test" not in sys.argv:
                log(f"\nMở {url} để thử đơn mới. Nhấn Tắt máy chủ hoặc Ctrl+C để dừng.")
                if "--no-browser" not in sys.argv:
                    webbrowser.open(url)
                while not stop.wait(0.2):
                    pass
        except KeyboardInterrupt:
            pass
        finally:
            srv.shutdown()
            thread.join()
    log("Đã đóng máy chủ.")

if __name__ == "__main__":
    with Path(__file__).with_name("ket-qua.txt").open("w", encoding="utf-8") as output:
        main()
