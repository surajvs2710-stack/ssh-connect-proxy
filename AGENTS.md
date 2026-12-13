# AGENTS.md

Single-file, standard-library-only Python tool: `connect_proxy.py`.

- Never hardcode hosts, proxies, credentials, or account details; target
  comes from argv, proxy from `http_proxy`/`HTTP_PROXY`.
- Keep it dependency-free and readable; it is meant to be audited at a glance.
- Verify with `python3 -m py_compile connect_proxy.py` and the README checks.
- Examples must use placeholders such as `<your-host>` / `example.com`.
