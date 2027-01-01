"""Máy chủ XML-RPC nội bộ. Máy chủ cấp khóa tự xin một cổng TCP trống."""
from contextlib import contextmanager
from http.client import HTTPConnection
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
