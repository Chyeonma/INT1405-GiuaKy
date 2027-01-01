"""Bài 10 - Cây khóa LKH 8 lá, multicast qua TCP và kiểm tra ABAC."""
import json
import secrets
from contextlib import ExitStack
from multiprocessing import Process
from multiprocessing.connection import Client, Listener
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from mang import call, server
from pathlib import Path


def log(text):
    print(text, flush=True)
    print(text, file=output, flush=True)


def pack(key, value, label):
    nonce = secrets.token_bytes(12)
    return (nonce + AESGCM(key).encrypt(nonce, value, label.encode())).hex()


def unpack(key, packet, label):
    raw = bytes.fromhex(packet)
    return AESGCM(key).decrypt(raw[:12], raw[12:], label.encode())


def path(i):
    # Gốc 1, lá 8..15. Cha của n là n // 2.
    node = 7 + i
    while node:
        yield node
        node //= 2


def send(conn, data):
    conn.send_bytes(json.dumps(data).encode())


def receive(conn):
    if not conn.poll(12):
        raise TimeoutError("Hết thời gian đợi thành viên")
    return json.loads(conn.recv_bytes())


def member(i, address, auth, keys):
    with Client(address, family="AF_INET", authkey=auth) as conn:
        send(conn, i)
        while True:
            op, payload = receive(conn)
            if op == "STOP":
                return
            if op == "REKEY":
                # Các khối được xếp từ dưới lên. Khóa vừa nhận mở được tầng kế.
                for update in payload:
                    kind, parent = update["MSG_TYPE"], update["REKEY_NODE_ID"]
                    for block in update["blocks"]:
                        child = block["Node_ID"]
                        if child not in keys:
                            continue
                        label = f"{kind}:{child}->{parent}"
                        try:
                            keys[parent] = unpack(keys[child], block["New_KEK"], label)
                            break
                        except InvalidTag:
                            continue  # Thành viên đã rời chỉ còn khóa cũ.
                send(conn, True)
            elif op == "MESSAGE":
                try:
                    message = unpack(keys[1], payload, "multicast")
                    send(conn, message.decode())
                except (KeyError, InvalidTag):
                    send(conn, None)


class Controller:
    methods = ("join", "leave", "dispatch")

    def __init__(self):
        self.keys = {node: AESGCM.generate_key(bit_length=256) for node in range(1, 16)}
        self.active = set(range(1, 8))
        self.count = {n: 0 for n in self.keys}
        for i in self.active:
            for n in path(i):
                self.count[n] += 1
        self.clients = {}
        self.roles = {i: "Publisher" if i == 1 else "Reader" for i in range(1, 9)}
        self.clock = 9 * 60  # Phút trong ngày, do mô phỏng phía máy chủ đặt.
        self.history = []

    def multicast(self, op, data):
        # Cùng một bản mã được chuyển qua các kết nối TCP riêng.
        for conn in self.clients.values():
            send(conn, [op, data])
        return {i: receive(c) for i, c in self.clients.items()}

    def rekey(self, i):
        kind = "JOIN" if i in self.active else "LEAVE"
        for n in path(i):
            self.count[n] += 1 if i in self.active else -1
        updates, trace = [], []
        for parent in list(path(i))[1:]:
            self.keys[parent] = AESGCM.generate_key(bit_length=256)
            blocks = []
            for child in (parent * 2, parent * 2 + 1):
                if self.count[child] > 0:
                    label = f"{kind}:{child}->{parent}"
                    wrapped = pack(self.keys[child], self.keys[parent], label)
                    blocks.append({"Node_ID": child, "New_KEK": wrapped})
                    trace.append(f"{child}->{parent}")
            updates.append({"MSG_TYPE": kind, "REKEY_NODE_ID": parent, "blocks": blocks})
        self.multicast("REKEY", updates)
        return trace

    def join(self, i):
        if i in self.active or i not in self.clients:
            raise ValueError("Thành viên không hợp lệ")
        self.active.add(i)
        return self.rekey(i)

    def leave(self, i):
        if i not in self.active:
            raise ValueError("Không thuộc nhóm")
        self.active.remove(i)
        return self.rekey(i)

    def dispatch(self, i, action, text):
        if not (i in self.active and self.roles[i] == "Publisher"
                and action == "publish" and 480 <= self.clock <= 1080):
            return "DENY"
        packet = pack(self.keys[1], text.encode(), "multicast")
        self.history.append(packet)
        replies = self.multicast("MESSAGE", packet)
        readers = sorted(j for j, reply in replies.items() if reply == text)
        if set(readers) != self.active:
            raise RuntimeError("Danh sách người nhận sai")
        return readers


def close_process(p):
    p.join(2)
    if p.is_alive():
        p.terminate()
        p.join()


def main():
    log("BÀI 10  |  LKH 8 lá, cao 3  |  AES-256-GCM  |  ABAC")
    ctrl = Controller()
    auth = secrets.token_bytes(32)
    with ExitStack() as stack:
        listener = stack.enter_context(Listener(("127.0.0.1", 0), authkey=auth))
        for i in range(1, 9):
            nodes = path(i) if i in ctrl.active else [7 + i]
            keys = {n: ctrl.keys[n] for n in nodes}
            p = Process(target=member, args=(i, listener.address, auth, keys), daemon=True)
            p.start()
            stack.callback(close_process, p)
            conn = stack.enter_context(listener.accept())
            if receive(conn) != i:
                raise RuntimeError("Sai thành viên")
            ctrl.clients[i] = conn
        url = stack.enter_context(server(ctrl))
        log("8 kết nối TCP. C1..C7 đang trong nhóm, C8 chỉ có khóa lá.")
        old = call(url, "dispatch", 1, "publish", "Tin trước khi C8 vào")
        log(f"\nTrước JOIN | nhận tin: {old}")
        blocks = call(url, "join", 8)
        assert len(blocks) == 6
        log(f"JOIN C8 | {len(blocks)} khối REKEY: {', '.join(blocks)}")
        send(ctrl.clients[8], ["MESSAGE", ctrl.history[0]])
        previous = receive(ctrl.clients[8])
        assert previous is None
        log("C8 không đọc được tin cũ.")
        current = call(url, "dispatch", 1, "publish", "Tin đủ nhóm")
        log(f"Sau JOIN | nhận tin: {current}")
        blocks = call(url, "leave", 7)
        assert len(blocks) == 5
        log(f"\nLEAVE C7 | {len(blocks)} khối REKEY: {', '.join(blocks)}")
        after = call(url, "dispatch", 1, "publish", "Tin sau khi C7 rời")
        assert 7 not in after and len(after) == 7
        log(f"Sau LEAVE | nhận tin: {after}. C7 không đọc được tin mới.")

        log("\nABAC | chỉ Publisher, hành động publish, từ 08:00 đến 18:00")
        for i, action, hour, expected in [(2, "publish", 10, False), (1, "delete", 10, False),
                                           (1, "publish", 19, False), (1, "publish", 8, True),
                                           (1, "publish", 18, True)]:
            ctrl.clock = hour * 60
            result = call(url, "dispatch", i, action, "Thử chính sách")
            allowed = result != "DENY"
            log(f"  C{i} {ctrl.roles[i]} | {action} | {hour:02}:00 -> {'ALLOW' if allowed else 'DENY'}")
            assert allowed == expected
        assert len(ctrl.history) == 5
        for conn in ctrl.clients.values():
            send(conn, ["STOP", None])
    log("\nĐẠT | Đã kiểm tra tin cũ, tin mới và 5 tình huống ABAC.")

if __name__ == "__main__":
    with Path(__file__).with_name("ket-qua.txt").open("w", encoding="utf-8") as output:
        main()
