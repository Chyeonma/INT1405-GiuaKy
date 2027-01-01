"""Bài 09 - KDC, client A và máy chủ B trên ba tiến trình cục bộ."""
import hmac
import json
import os
import secrets
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from mang import start, call
from pathlib import Path


def log(text):
    print(text, flush=True)
    print(text, file=output, flush=True)


def seal(key, purpose, fields):
    # Nửa đầu là khóa AES-256, nửa sau là khóa HMAC độc lập.
    iv = secrets.token_bytes(16)
    pad = padding.PKCS7(128).padder()
    data = pad.update(json.dumps(fields).encode()) + pad.finalize()
    enc = Cipher(algorithms.AES(key[:32]), modes.CBC(iv)).encryptor()
    body = iv + enc.update(data) + enc.finalize()
    tag = hmac.digest(key[32:], purpose + body, "sha256")
    return body + tag


def unseal(key, purpose, packet):
    body, tag = packet[:-32], packet[-32:]
    expected = hmac.digest(key[32:], purpose + body, "sha256")
    if len(body) < 32 or not hmac.compare_digest(expected, tag):
        raise ValueError("Sai HMAC")
    dec = Cipher(algorithms.AES(key[:32]), modes.CBC(body[:16])).decryptor()
    padded = dec.update(body[16:]) + dec.finalize()
    unpad = padding.PKCS7(128).unpadder()
    return json.loads(unpad.update(padded) + unpad.finalize())


class KDC:
    methods = ("issue",)

    def __init__(self, ka, kb):
        self.ka, self.kb = ka, kb

    def issue(self, request):
        data = unseal(self.ka, b"issue", request)
        a, b, ra = data["a"], data["b"], data["ra"]
        if (a, b) != ("A", "B"):
            raise ValueError("Sai định danh")
        session = secrets.token_hex(64)
        ticket = seal(self.kb, b"ticket", {"a": a, "b": b, "key": session})
        return seal(self.ka, b"grant", {"ra": ra, "b": b, "key": session,
                                       "ticket": ticket.hex()})


class SecureServer:
    methods = ("challenge", "confirm", "execute")

    def __init__(self, kb):
        self.kb = kb
        self.tickets = set()
        self.nonces = set()
        self.rb = None
        self.active = False
        self.counter = 0

    def challenge(self, ticket):
        grant = unseal(self.kb, b"ticket", ticket)
        if grant["b"] != "B" or grant["a"] != "A" or ticket in self.tickets:
            raise ValueError("Vé không hợp lệ hoặc đã dùng")
        self.tickets.add(ticket)
        self.active = False
        self.key = bytes.fromhex(grant["key"])
        self.rb = secrets.randbits(128)
        self.nonces.clear()
        return seal(self.key, b"challenge", {"rb": self.rb})

    def confirm(self, answer):
        if self.rb is None:
            raise ValueError("Chưa có thử thách đang chờ")
        response = unseal(self.key, b"answer", answer)
        self.active = response["value"] == self.rb - 1
        receipt = seal(self.key, b"confirm", {"ok": self.active, "rb": self.rb})
        self.rb = None
        return receipt

    def execute(self, request):
        if not self.active:
            raise ValueError("Chưa xác nhận phiên")
        data = unseal(self.key, b"request", request)
        nonce = data["nonce"]
        if nonce in self.nonces:
            status = "DUPLICATE"
        elif data["method"] == "Write":
            self.nonces.add(nonce)
            self.value = data["value"]
            self.counter += 1
            status = "OK"
        else:
            status = "UNSUPPORTED"
        return seal(self.key, b"response", {"status": status, "nonce": nonce,
                                             "executed": self.counter})


def main():
    # Hai khóa dài hạn tạo mới trong bộ nhớ. Mỗi dịch vụ chỉ nhận khóa cần dùng.
    ka, kb = secrets.token_bytes(64), secrets.token_bytes(64)
    with start(KDC, ka, kb) as (kdc, p1), start(SecureServer, kb) as (server, p2):
        log("BÀI 09  |  NEEDHAM-SCHROEDER  |  AES-CBC + HMAC-SHA256")
        log(f"PID client {os.getpid()} | KDC {p1.pid} | server {p2.pid}")
        ra = secrets.token_hex(16)
        log("\n1. A -> KDC | yêu cầu phiên A, B và nonce R_A kèm HMAC")
        request = seal(ka, b"issue", {"a": "A", "b": "B", "ra": ra})
        reply = call(kdc, "issue", request)
        grant = unseal(ka, b"grant", reply)
        if grant["ra"] != ra or grant["b"] != "B":
            raise ValueError("Phản hồi không khớp yêu cầu")
        log("2. KDC -> A | HMAC hợp lệ, R_A khớp, nhận K_AB và vé của B")
        key = bytes.fromhex(grant["key"])
        ticket = bytes.fromhex(grant["ticket"])
        log(f"3. A -> B   | chuyển vé đã mã hóa ({len(ticket)} byte)")
        challenge = call(server, "challenge", ticket)
        rb = unseal(key, b"challenge", challenge)["rb"]
        log("4. B -> A   | nhận thử thách R_B được bảo vệ bằng K_AB")
        answer = seal(key, b"answer", {"value": rb - 1})
        receipt = unseal(key, b"confirm", call(server, "confirm", answer))
        if not receipt["ok"] or receipt["rb"] != rb:
            raise ValueError("Xác nhận thất bại")
        log("5. A -> B   | B kiểm tra R_B - 1, A xác thực HMAC của phản hồi")

        nonce = secrets.token_hex(16)
        packet = seal(key, b"request", {"method": "Write", "value": 500, "nonce": nonce})
        log(f"\nRPC Write(500) | IV 16 B | bản mã {len(packet)-48} B | HMAC 32 B")
        for attempt, expected in enumerate(["OK", "DUPLICATE"], 1):
            reply = call(server, "execute", packet)
            result = unseal(key, b"response", reply)
            assert result == {"nonce": nonce, "status": expected, "executed": 1}
            log(f"Lần {attempt} | HMAC hợp lệ | {result['status']} | số lần ghi = {result['executed']}")
        log("\nĐẠT | Xác nhận phiên thành công. Yêu cầu trùng không được thực thi lại.")

if __name__ == "__main__":
    with Path(__file__).with_name("ket-qua.txt").open("w", encoding="utf-8") as output:
        main()
