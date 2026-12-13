# SSH Connect Proxy

**SSH through an HTTP CONNECT egress proxy, with one dependency-free Python file.**

By **Suraj Singh**. Licence: [Apache-2.0](LICENSE).

Some sandboxes and corporate networks only allow outbound TCP through an
HTTP proxy (named in `http_proxy` / `HTTP_PROXY`). Direct SSH is reset.
`connect_proxy.py` opens an HTTP `CONNECT` tunnel through that proxy to
your target host and port, then relays stdin/stdout — exactly what SSH's
`ProxyCommand` needs.

Nothing is hardcoded: no target host, no proxy address, no credentials.
The target comes from the command line; the proxy (and any basic-auth
credentials in its URL) comes from your environment.

## Use

```bash
export http_proxy="http://<proxy-host>:<proxy-port>"
ssh -o ProxyCommand="python3 connect_proxy.py %h %p" <your-host>
```

Or in `~/.ssh/config`:

```
Host <your-host>
    ProxyCommand python3 /path/to/connect_proxy.py %h %p
```

## Requirements

- Python 3, standard library only.
- An HTTP proxy that supports the `CONNECT` method to your target port.
- `http_proxy` or `HTTP_PROXY` set (URL form, optionally with basic auth).

## Behaviour and limits

- Exits non-zero with a message on stderr if arguments are missing, the
  proxy variable is unset/malformed, the proxy closes during CONNECT, or
  CONNECT does not return HTTP 200.
- Relays bytes in both directions until either side closes.
- It does not do SOCKS, proxy chaining, TLS to the proxy (`https://`
  proxy URLs), or SSH itself — SSH runs over the tunnel it opens.
- Credentials in the proxy URL are sent only to that proxy as
  `Proxy-Authorization`. Keep them in the environment, never in this file.

## Check

```bash
python3 -m py_compile connect_proxy.py
python3 connect_proxy.py            # usage error, exit 2
env -u http_proxy -u HTTP_PROXY python3 connect_proxy.py example.com 22
# -> "http_proxy/HTTP_PROXY is not set", exit 2
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how the relay works.
