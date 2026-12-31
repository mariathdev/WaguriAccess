"""Change a password over the authenticated user's directory connection."""
import logging
from contextlib import suppress

import ldap3
from ldap3.core.exceptions import LDAPException
from ldap3.utils.conv import escape_filter_chars

from app.config import settings
from app.ldap_client import build_server, open_connection

logger = logging.getLogger("waguri-access")
FAILURE = (False, "Não foi possível alterar a senha. Verifique os dados ou procure o suporte.")


def change_password(upn: str, current_password: str, new_password: str) -> tuple[bool, str]:
    if not current_password or not new_password or not settings.LDAP_USE_TLS:
        return FAILURE
    conn = None
    try:
        # Bind first so unknown, locked and invalid accounts follow the same path.
        conn = open_connection(build_server(), user=upn, password=current_password)
        conn.search(
            search_base=settings.LDAP_BASE_DN,
            search_filter=f"(userPrincipalName={escape_filter_chars(upn)})",
            search_scope=ldap3.SUBTREE,
            attributes=["distinguishedName"],
            size_limit=2,
        )
        if len(conn.entries) != 1:
            return FAILURE
        # AD distinguishes a user change from an administrative password reset.
        changes = [
            (ldap3.MODIFY_DELETE, [f'"{current_password}"'.encode("utf-16-le")]),
            (ldap3.MODIFY_ADD, [f'"{new_password}"'.encode("utf-16-le")]),
        ]
        if not conn.modify(conn.entries[0].entry_dn, {"unicodePwd": changes}):
            return FAILURE
        return True, "Senha alterada com sucesso."
    except (LDAPException, OSError, ValueError) as exc:
        logger.warning("ldap.change failed type=%s", type(exc).__name__)
        return FAILURE
    finally:
        if conn is not None:
            with suppress(LDAPException, OSError):
                conn.unbind()
