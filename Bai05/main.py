"""Bài 05 - 2PC với WAL đồng bộ, một điều phối viên và ba thành viên."""
import os
from contextlib import ExitStack
from tempfile import TemporaryDirectory
from mang import start, call, server
from pathlib import Path


def log(text):
    print(text, flush=True)
    print(text, file=output, flush=True)


COMMIT, ABORT = "GLOBAL_COMMIT", "GLOBAL_ABORT"


class Journal:
    def __init__(self, root, name):
        self.path = Path(root) / (name + ".wal")
        self.state = {}
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                tx, status = line.split()
                self.state[tx] = status

    def append(self, tx, status):
        # Đẩy nhật ký xuống đĩa trước khi trả lời hoặc gửi quyết định.
        with self.path.open("a", encoding="utf-8") as f:
            f.write(f"{tx} {status}\n")
            f.flush()
            os.fsync(f.fileno())
        self.state[tx] = status


class Participant(Journal):
    methods = ("prepare", "decide", "recover")

    def prepare(self, tx, conflict):
        if tx not in self.state:
            self.append(tx, "VOTE_ABORT" if conflict else "VOTE_COMMIT")
        return self.state[tx]

    def decide(self, tx, decision):
        old = self.state.get(tx)
        if decision not in (COMMIT, ABORT):
            raise ValueError("Quyết định không hợp lệ")
        if old == decision:
            return "ACK (đã xử lý)"
        if old in (COMMIT, ABORT) or (decision == COMMIT and old != "VOTE_COMMIT"):
            raise ValueError("Chuyển trạng thái không hợp lệ")
        self.append(tx, decision)
        return "ACK"

    def recover(self, tx, coordinator):
        previous = self.state[tx]
        if previous == "VOTE_COMMIT":
            decision = call(coordinator, "decision", tx)
            if decision not in (COMMIT, ABORT):
                return [previous, "WAIT"]
            self.decide(tx, decision)
        elif previous == "VOTE_ABORT":
            self.decide(tx, ABORT)
        return [previous, self.state[tx]]


class Coordinator(Journal):
    methods = ("decision",)

    def decision(self, tx):
        return self.state.get(tx, "UNKNOWN")

    def execute(self, tx, members, conflict=None, crash=None):
        if tx in self.state:
            raise ValueError("Mã giao dịch đã dùng")
        self.append(tx, "START_2PC")
        log(f"\n[COORD] {tx} | WAL START_2PC -> VOTE_REQUEST")
        votes = []
        for label, (url, _) in members.items():
            try:
                vote = call(url, "prepare", tx, label == conflict)
            except OSError:
                vote = "TIMEOUT"
            log(f"  {label} -> {vote}")
            votes.append(vote)
        if crash:
            proc = members[crash][1]
            proc.terminate()
            proc.join()
            log(f"  {crash} dừng sau khi bỏ phiếu, trước quyết định.")
        decision = COMMIT if all(v == "VOTE_COMMIT" for v in votes) else ABORT
        self.append(tx, decision)
        log(f"[COORD] WAL {decision} -> phát quyết định")
        for label, (url, _) in members.items():
            try:
                answer = call(url, "decide", tx, decision)
            except OSError:
                answer = "Chưa nhận ACK, chờ phục hồi"
            log(f"  {label} -> {answer}")
        return decision


def main():
    log("BÀI 05  |  TWO-PHASE COMMIT  |  TCP + WAL")
    # Mỗi lượt dùng một thư mục sạch. Chỉ sao chép nhật ký mẫu khi chạy xong.
    with TemporaryDirectory() as root:
        coord = Coordinator(root, "COORD")
        with ExitStack() as stack:
            address = stack.enter_context(server(coord))
            members = {name: stack.enter_context(start(Participant, root, name))
                       for name in ("P1", "P2", "P3")}
            log(f"COORD {address} | P1, P2, P3 có nhật ký riêng.")
            abort = coord.execute("101", members, conflict="P3")
            success = coord.execute("102", members)
            recovery = coord.execute("103", members, crash="P2")
            assert (abort, success, recovery) == (ABORT, COMMIT, COMMIT)
            url, proc = stack.enter_context(start(Participant, root, "P2"))
            before, after = call(url, "recover", "103", address)
            log(f"\n[P2] Khởi động lại PID {proc.pid}, WAL {before}")
            log(f"[P2] Hỏi COORD về 103 -> {after}, ghi WAL và ACK")
            assert before == "VOTE_COMMIT" and after == COMMIT
            reply = call(url, "decide", "103", recovery)
            log(f"[P2] Nhận lại cùng quyết định -> {reply}")
            assert reply == "ACK (đã xử lý)"

        target = Path(__file__).with_name("wal")
        target.mkdir(exist_ok=True)
        for name in ["COORD", *members]:
            saved = Journal(root, name)
            assert saved.state == {"101": ABORT, "102": COMMIT, "103": COMMIT}
            assert saved.path.read_text(encoding="utf-8").count("103 GLOBAL_COMMIT") == 1
            (target / saved.path.name).write_bytes(saved.path.read_bytes())
        log("\nĐẠT | Bốn WAL thống nhất. 101 hủy, 102 và 103 hoàn tất.")

if __name__ == "__main__":
    with Path(__file__).with_name("ket-qua.txt").open("w", encoding="utf-8") as output:
        main()
