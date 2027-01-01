"""Bài 04 - Bầu leader bằng Bully. Mỗi Pi là một tiến trình UDP riêng."""
import multiprocessing as mp
import socket
import time
from queue import Empty, Queue
from threading import Thread
from pathlib import Path


def log(text):
    print(text, flush=True)
    print(text, file=output, flush=True)


def node(i, ready, stop, events):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    ready.send(sock.getsockname())
    peers = ready.recv()
    inbox = Queue()

    def listen():
        while not stop.is_set():
            try:
                data, address = sock.recvfrom(256)
            except ConnectionResetError:
                # Windows báo cổng UDP của nút đã tắt. Vẫn nghe các nút còn lại.
                continue
            except OSError:
                return
            if address in peers.values():
                sender = next(n for n, addr in peers.items() if addr == address)
                inbox.put((data.decode(), sender))

    def send(msg, target):
        stamp = time.perf_counter_ns()
        sock.sendto(msg.encode(), peers[target])
        if msg != "HEARTBEAT":
            events.put((stamp, i, f"{msg} -> P{target}"))

    def broadcast(msg):
        for j in peers:
            if j != i:
                send(msg, j)

    def election():
        events.put((time.perf_counter_ns(), i, "Bắt đầu bầu cử"))
        for j in peers:
            if j > i:
                send("ELECTION", j)
        return "WAIT_OK", time.monotonic() + 0.45

    Thread(target=listen, daemon=True).start()
    leader = 5
    state = "LEADER" if i == leader else "FOLLOW"
    deadline = time.monotonic() + 3
    heartbeat = 0
    confirmed = False
    ready.send("READY")
    while not stop.is_set():
        try:
            msg, sender = inbox.get(timeout=0.04)
        except Empty:
            msg, sender = None, None
        now = time.monotonic()
        if msg == "HEARTBEAT" and sender == leader and state == "FOLLOW":
            # P2 có thời hạn ngắn hơn để dễ theo dõi ai phát hiện lỗi trước.
            deadline = now + (0.6 if i == 2 else 1.7)
            if not confirmed:
                events.put((time.perf_counter_ns(), i, "HEARTBEAT từ P5"))
                confirmed = True
        elif msg == "ELECTION" and sender < i:
            send("OK", sender)
            if state == "FOLLOW":
                state, deadline = election()
            elif state == "LEADER":
                send("COORDINATOR", sender)
        elif msg == "OK" and sender > i and state == "WAIT_OK":
            state, deadline = "WAIT_LEADER", now + 1.6
        elif msg == "COORDINATOR" and sender > i:
            leader = sender
            state, deadline = "FOLLOW", now + 1.7
            events.put((time.perf_counter_ns(), i, f"Công nhận P{leader}"))

        if state == "LEADER":
            if now >= heartbeat:
                broadcast("HEARTBEAT")
                heartbeat = now + 0.15
        elif now >= deadline:
            if state == "WAIT_OK":
                leader, state = i, "LEADER"
                events.put((time.perf_counter_ns(), i, "Không có OK từ ID cao hơn. Trở thành leader."))
                broadcast("COORDINATOR")
            else:
                events.put((time.perf_counter_ns(), i, f"TIMEOUT khi chờ P{leader}" if state == "FOLLOW"
                            else "TIMEOUT khi chờ COORDINATOR"))
                state, deadline = election()
    sock.close()


def main():
    log("BÀI 04  |  BẦU LEADER BẰNG BULLY  |  5 tiến trình UDP")
    stop, events = mp.Event(), mp.Queue()
    procs, pipes, peers = {}, {}, {}
    try:
        for i in range(1, 6):
            pipe, child = mp.Pipe()
            p = mp.Process(target=node, args=(i, child, stop, events), daemon=True)
            p.start()
            child.close()
            procs[i], pipes[i] = p, pipe
        for i, pipe in pipes.items():
            if not pipe.poll(15):
                raise TimeoutError("Nút chưa sẵn sàng")
            peers[i] = pipe.recv()
            log(f"P{i} | PID {procs[i].pid} | UDP {peers[i][1]}")
        for pipe in pipes.values():
            pipe.send(peers)
        for pipe in pipes.values():
            if not pipe.poll(10) or pipe.recv() != "READY":
                raise TimeoutError("Thiếu xác nhận khởi động")

        alive = set()
        while len(alive) < 4:
            _, i, msg = events.get(timeout=6)
            if msg == "HEARTBEAT từ P5":
                alive.add(i)
        log("\nP1 đến P4 đã nhận nhịp tim của P5. Dừng tiến trình P5.")
        procs[5].terminate()
        procs[5].join()
        votes = set()
        limit = time.monotonic() + 10
        history = []
        announced = False
        while (len(votes) < 4 or not announced) and time.monotonic() < limit:
            stamp, i, msg = events.get(timeout=5)
            history.append((stamp, i, msg))
            if i == 4 and msg == "COORDINATOR -> P5":
                announced = True
            if msg == "Công nhận P4" or (i == 4 and "Trở thành leader" in msg):
                votes.add(i)
        # Nhiều tiến trình ghi vào Queue. Sắp theo lúc phát sinh trước khi in.
        for _, i, msg in sorted(history, key=lambda row: row[0]):
            log(f"[P{i}] {msg}")
        assert announced and votes == {1, 2, 3, 4} and not procs[5].is_alive()
        log("\nĐẠT | P5 đã dừng. Cả 4 nút còn sống thống nhất P4 là leader.")
    finally:
        stop.set()
        for p in procs.values():
            p.join(2)
            if p.is_alive():
                p.terminate()
                p.join()
        for pipe in pipes.values():
            pipe.close()

if __name__ == "__main__":
    with Path(__file__).with_name("ket-qua.txt").open("w", encoding="utf-8") as output:
        main()
