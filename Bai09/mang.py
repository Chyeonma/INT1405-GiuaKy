"""Máy chủ XML-RPC nội bộ. Mỗi tiến trình tự xin một cổng TCP trống."""
from contextlib import contextmanager
from http.client import HTTPConnection
from multiprocessing import Pipe, Process
from threading import Thread
from xmlrpc.client import ServerProxy, Transport
from xmlrpc.server import SimpleXMLRPCServer


class LocalTransport(Transport):
    def make_connection(self, host):
        return HTTPConnection(host, timeout=8)


def call(url, method, *args):
    with ServerProxy(url, transport=LocalTransport(use_builtin_types=True)) as remote:
        return getattr(remote, method)(*args)


@contextmanager
def server(service):
    with SimpleXMLRPCServer(("127.0.0.1", 0), logRequests=False,
                            use_builtin_types=True) as srv:
        for method in service.methods:
            srv.register_function(getattr(service, method))
        thread = Thread(target=srv.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{srv.server_address[1]}"
        finally:
            srv.shutdown()
            thread.join()


def worker(pipe, cls, args):
    service = cls(*args)
    with server(service) as url:
        pipe.send(url)
        pipe.recv()  # Chỉ dùng Pipe cho khởi động và dừng, RPC đi qua TCP.


@contextmanager
def start(cls, *args):
    parent, child = Pipe()
    proc = Process(target=worker, args=(child, cls, args), daemon=True)
    proc.start()
    child.close()
    try:
        if not parent.poll(20):
            raise TimeoutError("Máy chủ không khởi động kịp")
        yield parent.recv(), proc
    finally:
        if proc.is_alive():
            try:
                parent.send("STOP")
            except (EOFError, BrokenPipeError):
                pass
        parent.close()
        proc.join(3)
        if proc.is_alive():
            proc.terminate()
            proc.join()
