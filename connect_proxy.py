#!/usr/bin/env python3
"""HTTP CONNECT proxy relay, for use as an SSH ProxyCommand.

Some environments only allow outbound TCP through an HTTP egress proxy
named in $http_proxy / $HTTP_PROXY (optionally with basic auth). Direct
SSH then fails. This helper opens a CONNECT tunnel to host:port through
that proxy and relays stdin/stdout, so it works as:

    ssh -o ProxyCommand="python3 connect_proxy.py %h %p" <your-host>

No host, proxy, or credential is hardcoded: the target comes from argv
and the proxy (including any credentials) from the environment.
"""
import os
import sys
import socket
import base64
import select
import urllib.parse


def main() -> None:
    if len(sys.argv) != 3:
        sys.stderr.write("usage: connect_proxy.py <host> <port>\n")
        sys.exit(2)
    host, port = sys.argv[1], int(sys.argv[2])
    proxy = os.environ.get("http_proxy") or os.environ.get("HTTP_PROXY") or ""
    if not proxy:
        sys.stderr.write("http_proxy/HTTP_PROXY is not set\n")
        sys.exit(2)
    p = urllib.parse.urlparse(proxy)
    if not p.hostname or not p.port:
        sys.stderr.write("proxy URL must include host and port\n")
        sys.exit(2)
    s = socket.create_connection((p.hostname, p.port))
    auth = ""
    if p.username:
        creds = "%s:%s" % (
            urllib.parse.unquote(p.username),
            urllib.parse.unquote(p.password or ""),
        )
        auth = "Proxy-Authorization: Basic " + base64.b64encode(
            creds.encode()
        ).decode() + "\r\n"
    req = "CONNECT %s:%d HTTP/1.1\r\nHost: %s:%d\r\n%s\r\n" % (
        host,
        port,
        host,
        port,
        auth,
    )
    s.sendall(req.encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = s.recv(4096)
        if not chunk:
            sys.stderr.write("proxy closed during CONNECT\n")
            sys.exit(1)
        buf += chunk
    head, _, rest = buf.partition(b"\r\n\r\n")
    status = head.split(b"\r\n", 1)[0]
    if b" 200" not in status:
        sys.stderr.write("CONNECT failed: %s\n" % status.decode(errors="replace"))
        sys.exit(1)
    stdout = sys.stdout.buffer
    if rest:
        stdout.write(rest)
        stdout.flush()
    s.setblocking(False)
    read_fds = [s, 0]
    while True:
        r, _, _ = select.select(read_fds, [], [])
        if s in r:
            try:
                data = s.recv(65536)
            except BlockingIOError:
                data = b""
            if not data:
                break
            stdout.write(data)
            stdout.flush()
        if 0 in r:
            data = os.read(0, 65536)
            if not data:
                try:
                    s.shutdown(socket.SHUT_WR)
                except OSError:
                    pass
                if 0 in read_fds:
                    read_fds.remove(0)
            else:
                s.sendall(data)


if __name__ == "__main__":
    main()
