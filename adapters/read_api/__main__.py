"""CLI entry point: ``python -m adapters.read_api [--port N] [--expose --token-file PATH]``.

Refusals print one line to stderr and exit 2; nothing is served when a startup rule fails.
"""

from __future__ import annotations

import sys

from .config import ConfigError, build_config
from .server import make_server


def main(argv=None):
    try:
        config = build_config(argv)
    except ConfigError as exc:
        sys.stderr.write("read_api: refusing to start: %s\n" % exc)
        return 2

    server = make_server(config)
    host, port = server.server_address[:2]
    if config.exposure == "loopback":
        sys.stderr.write(
            "read_api: listening on http://%s:%d (exposure=loopback, no auth)\n" % (host, port)
        )
    else:
        sys.stderr.write(
            "read_api: listening on http://%s:%d (exposure=%s, bearer token required; "
            "this server does not terminate TLS)\n" % (host, port, config.exposure)
        )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
