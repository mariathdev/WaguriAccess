"""Verified StartTLS connections for the directory."""
import logging
from contextlib import suppress
import ssl

import ldap3
from ldap3 import Connection, Server, Tls
from ldap3.core.exceptions import LDAPException

from app.config import settings

logger = logging.getLogger("waguri-access")


def _build_tls() -> Tls:
    if not settings.LDAP_USE_TLS:
        raise LDAPException("StartTLS is required")
    return Tls(validate=ssl.CERT_REQUIRED, ca_certs_file=settings.CA_CERT_PATH or None)


def build_server() -> Server:
    """
    Create a reusable ldap3 Server object.
    get_info=NONE prevents anonymous schema queries on bind.
    """
    tls = _build_tls()
    return Server(
        settings.LDAP_SERVER,
        port=settings.LDAP_PORT,
        use_ssl=False,
        tls=tls,
        get_info=ldap3.NONE,
        connect_timeout=5,
    )


def open_connection(
    server: Server,
    user: str,
    password: str,
    read_only: bool = False,
) -> Connection:
    if not settings.LDAP_USE_TLS or not user or not password:
        raise LDAPException("TLS and credentials required")
    conn = Connection(
        server, user=user, password=password, authentication=ldap3.SIMPLE,
        raise_exceptions=True, read_only=read_only, receive_timeout=10,
        auto_referrals=False, auto_bind=False,
    )
    try:
        conn.open()
        if not conn.start_tls() or not conn.tls_started:
            raise LDAPException("StartTLS failed")
        if not conn.bind():
            raise LDAPException("Bind failed")
        return conn
    except Exception:
        with suppress(LDAPException, OSError):
            conn.unbind()
        raise


def probe_service_account() -> tuple[bool, str]:
    """
    Verify the service account can bind to the directory.
    Used at startup and by the /health endpoint.
    Returns (ok: bool, detail: str).
    """
    try:
        server = build_server()
        conn = open_connection(
            server,
            user=settings.LDAP_BIND_USER,
            password=settings.LDAP_BIND_PASSWORD,
            read_only=True,
        )
        conn.unbind()
        logger.info("ldap.probe status=ok server=%s port=%d", settings.LDAP_SERVER, settings.LDAP_PORT)
        return True, "LDAP connection successful."
    except (LDAPException, OSError, ValueError) as exc:
        logger.error(
            "ldap.probe status=failed server=%s port=%d error=%s",
            settings.LDAP_SERVER, settings.LDAP_PORT, type(exc).__name__,
        )
        return False, "LDAP connection failed: %s" % type(exc).__name__
