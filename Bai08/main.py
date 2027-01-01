"""Bài 08 - Năm bản sao TCP, quorum và đồng bộ hai chiều mỗi hai giây."""
import argparse
import random
import time
from contextlib import ExitStack
from threading import Lock, Thread
from mang import call, start
from pathlib import Path


def log(text):
    print(text, flush=True)
    print(text, file=output, flush=True)


N = 5


class Replica:
    methods = ("put", "get", "exchange", "connect", "trace")

    def __init__(self, i):
        self.i = i
        self.data = {}
        self.history = []
        self.lock = Lock()

    def put(self, key, record):
        with self.lock:
            current = self.data.get(key)
            if not current or record["version"] > current["version"]:
                self.data[key] = record
                return True
            return False

    def get(self, key):
        with self.lock:
            return self.data.get(key, {"version": 0, "value": "", "is_tombstone": False})

    def exchange(self, incoming):
        # Nhận bản mới từ peer trước, trả lại toàn bộ trạng thái sau khi gộp.
        for key, record in incoming.items():
            self.put(key, record)
        with self.lock:
            return self.data.copy()

    def connect(self, peers):
        Thread(target=self.gossip, args=(peers,), daemon=True).start()
        return True

    def gossip(self, peers):
        rng = random.Random(43 + self.i)
        while True:
            time.sleep(2)
            j = rng.choice([j for j in range(N) if j != self.i])
            local = self.exchange({})
            try:
                remote = call(peers[j], "exchange", local)
            except OSError:
                continue
            self.exchange(remote)
            with self.lock:
                self.history.append(f"S{self.i+1}<->S{j+1}")

    def trace(self):
        with self.lock:
            events = self.history[:]
            self.history.clear()
            return events


class Proxy:
    def __init__(self, peers, nr, nw):
        if not (1 <= nr <= N and 1 <= nw <= N and nr + nw > N and 2 * nw > N):
            raise ValueError("Cần 1 <= R,W <= 5, R + W > 5 và W > 2.5")
        self.peers, self.nr, self.nw = peers, nr, nw
        self.version = 0

    def write(self, key, value, delete=False):
        self.version += 1  # Một proxy tuần tự hóa các lần ghi trong bài thử.
        record = {"value": value, "version": self.version, "is_tombstone": delete}
        ack = []
        for i, address in enumerate(self.peers, 1):
            try:
                if call(address, "put", key, record):
                    ack.append(f"S{i}")
            except OSError:
                continue
            if len(ack) == self.nw:
                break
        if len(ack) < self.nw:
            raise RuntimeError("Thiếu phiếu ghi")
        operation = "DELETE (tombstone)" if delete else "WRITE " + value
        log(f"\n{operation} | v{self.version} | ACK {', '.join(ack)}")
        return record

    def read(self, key):
        answers = []
        for address in reversed(self.peers):
            try:
                answers.append(call(address, "get", key))
            except OSError:
                continue
            if len(answers) == self.nr:
                break
        if len(answers) < self.nr:
            raise RuntimeError("Thiếu phiếu đọc")
        newest = max(answers, key=lambda row: row["version"])
        result = None if newest["is_tombstone"] or newest["version"] == 0 else newest["value"]
        log(f"READ {[row['version'] for row in answers]} -> v{newest['version']} -> {result}")
        return result


def wait_for_sync(peers, key, target):
    start_time = time.monotonic()
    previous = None
    while time.monotonic() - start_time < 25:
        rows = [call(p, "get", key) for p in peers]
        status = [str(row["version"]) + ("T" if row["is_tombstone"] else "") for row in rows]
        if status != previous:
            log("  S1..S5 = " + " | ".join(status))
            previous = status
        events = [s for p in peers for s in call(p, "trace")]
        if events:
            log("  PUSH-PULL " + ", ".join(events))
        if all(row == target for row in rows):
            return
        time.sleep(0.25)
    raise TimeoutError("Chưa hội tụ sau 25 giây")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nr", type=int, default=3)
    parser.add_argument("--nw", type=int, default=3)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    log(f"BÀI 08  |  N={N}, R={args.nr}, W={args.nw}  |  Gossip mỗi 2 giây")
    with ExitStack() as group:
        peers = [group.enter_context(start(Replica, i))[0] for i in range(N)]
        proxy = Proxy(peers, args.nr, args.nw)
        key = "user1"
        old = proxy.write(key, "Nhat")
        value = proxy.read(key)
        assert value == "Nhat"
        for p in peers:
            call(p, "connect", peers)
        wait_for_sync(peers, key, old)
        deletion = proxy.write(key, "", delete=True)
        value = proxy.read(key)
        assert value is None
        wait_for_sync(peers, key, deletion)
        accepted = call(peers[-1], "put", key, old)
        final = call(peers[-1], "get", key)
        assert not accepted and final == deletion
        log("  S5 nhận lại v1 -> từ chối, giữ v2T.")
    log("\nĐẠT | 5 bản sao đã hội tụ. Dữ liệu cũ không làm sống lại khóa đã xóa.")

if __name__ == "__main__":
    with Path(__file__).with_name("ket-qua.txt").open("w", encoding="utf-8") as output:
        main()
