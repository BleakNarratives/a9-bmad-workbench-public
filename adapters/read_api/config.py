"""Exposure and startup rules — AMD-1 §10 Q1, adopted 2026-12-04.

* Loopback is the default and needs no authentication: the OS socket boundary is the boundary.
* Any non-loopback bind requires an explicit ``--expose`` **and** a ``0600``, owner-owned token
  file. A missing file, a group/world-readable file, a file owned by another user, a non-regular
  file and an empty file all refuse to start.
* The token is compared with :func:`secrets.compare_digest` and accepted only in an
  ``Authorization: Bearer`` header — never a query string, which lands in shell history, logs and
  ``Referer``.
* Exposure is reported as ``loopback | lan | tailnet`` and nothing else. The token is never
  logged, never echoed by ``/api/v1/meta`` and never persisted anywhere.
* The server never terminates TLS; non-loopback deployment is documented as requiring a tailnet
  or a reverse proxy that does.

Python floor 3.11 (AMD-1 §10 Q3): no 3.12+ syntax or APIs.
"""

from __future__ import annotations

import argparse
import os
import stat

LOOPBACK = "127.0.0.1"
LOOPBACK_HOSTS = ("127.0.0.1", "::1", "localhost")
WILDCARD = "0.0.0.0"
EXPOSURE_CHOICES = ("lan", "tailnet")
MAX_TOKEN_BYTES = 4096


class ConfigError(RuntimeError):
    """A startup rule was violated; the server must refuse to start."""


class Config(object):
    """Resolved startup configuration.

    ``__repr__`` deliberately omits the token so an accidental log line cannot leak it.
    """

    __slots__ = ("host", "port", "exposure", "token")

    def __init__(self, host, port, exposure, token=None):
        self.host = host
        self.port = port
        self.exposure = exposure
        self.token = token

    def __repr__(self):
        return "Config(host=%r, port=%r, exposure=%r, token=%s)" % (
            self.host,
            self.port,
            self.exposure,
            "<set>" if self.token else None,
        )


def is_loopback(host):
    """True for the addresses that stay on this device."""
    return host in LOOPBACK_HOSTS


def read_token_file(path):
    """Read a bearer token from a ``0600``, owner-owned regular file.

    Raises :class:`ConfigError` on anything weaker. Returns bytes so it can be compared with
    :func:`secrets.compare_digest` without a decode step.
    """
    try:
        info = os.stat(path)
    except OSError as exc:
        raise ConfigError(
            "token file %s could not be read (%s)" % (path, exc.strerror)
        ) from None
    if not stat.S_ISREG(info.st_mode):
        raise ConfigError("token file %s is not a regular file" % path)
    if info.st_mode & 0o077:
        raise ConfigError(
            "token file %s is accessible to group/other (mode %04o); expected 0600"
            % (path, stat.S_IMODE(info.st_mode))
        )
    if info.st_uid != os.getuid():
        raise ConfigError("token file %s is not owned by the running user" % path)
    try:
        with open(path, "rb") as handle:
            raw = handle.read(MAX_TOKEN_BYTES + 1)
    except OSError as exc:
        raise ConfigError(
            "token file %s could not be read (%s)" % (path, exc.strerror)
        ) from None
    if len(raw) > MAX_TOKEN_BYTES:
        raise ConfigError("token file %s is larger than %d bytes" % (path, MAX_TOKEN_BYTES))
    token = raw.strip()
    if not token:
        raise ConfigError("token file %s is empty" % path)
    if any(byte in token for byte in (b"\n", b"\r", b"\t", b" ")):
        raise ConfigError("token file %s must hold one value with no whitespace" % path)
    return token


def build_config(argv=None):
    """Parse ``argv`` and enforce the exposure rules. Raises :class:`ConfigError` on refusal."""
    parser = argparse.ArgumentParser(
        prog="python -m adapters.read_api",
        description="Read-only JSON API over the workbench's canonical state (AMD-1 AD-11).",
    )
    parser.add_argument(
        "--host",
        default=None,
        help="bind address; 127.0.0.1 unless --expose is given, in which case 0.0.0.0",
    )
    parser.add_argument("--port", type=int, default=8765, help="TCP port (0 picks a free one)")
    parser.add_argument(
        "--expose",
        action="store_true",
        help="bind beyond loopback; requires --token-file with a 0600 bearer token",
    )
    parser.add_argument(
        "--token-file",
        default=None,
        help="path to a 0600 file holding the bearer token required by --expose",
    )
    parser.add_argument(
        "--exposure",
        choices=EXPOSURE_CHOICES,
        default="lan",
        help="label reported by /api/v1/meta when --expose is used (lan or tailnet)",
    )
    args = parser.parse_args(argv)

    if not args.expose:
        if args.token_file:
            raise ConfigError("--token-file has no effect without --expose")
        if args.exposure != "lan":
            raise ConfigError("--exposure %s requires --expose" % args.exposure)
        host = args.host or LOOPBACK
        if not is_loopback(host):
            raise ConfigError(
                "refusing to bind %s without --expose; the read API is loopback-only by default"
                % host
            )
        return Config(host=host, port=args.port, exposure="loopback", token=None)

    if not args.token_file:
        raise ConfigError(
            "--expose requires --token-file <path> holding a 0600 bearer token"
        )
    token = read_token_file(args.token_file)
    host = args.host or WILDCARD
    if is_loopback(host):
        raise ConfigError("--expose with a loopback bind reports an exposure that does not exist")
    return Config(host=host, port=args.port, exposure=args.exposure, token=token)
