# Architecture

```
ssh  --stdin/stdout-->  connect_proxy.py  --CONNECT-->  HTTP proxy  -->  target host:port
```

1. Parse `<host> <port>` from argv and the proxy URL from
   `http_proxy`/`HTTP_PROXY`. Fail fast (exit 2) if either is missing.
2. Open a TCP connection to the proxy and send
   `CONNECT host:port HTTP/1.1`, adding `Proxy-Authorization: Basic ...`
   only when the proxy URL carries credentials.
3. Read until the end of the proxy's response headers. Anything after the
   header terminator is already tunnel payload and is forwarded to stdout
   first, so no bytes are lost.
4. Require an HTTP 200 status line; otherwise exit non-zero.
5. Relay loop (`select` over the socket and stdin): socket bytes go to
   stdout, stdin bytes go to the socket, until either side closes, then
   half-close the socket.

Design choices: standard library only, no configuration file, no state,
no logging of credentials, and no target/proxy defaults — every deployment
specific value is supplied by the caller.
