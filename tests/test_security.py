import ssl
import unittest
from unittest.mock import Mock, patch

import ldap3
from ldap3.core.exceptions import LDAPException
from app import ldap_client as client, ldap_service as service
from app.main import _client_ip
from app.rate_limiter import RateLimiter
from starlette.requests import Request


class Security(unittest.TestCase):
    def test_ip(self):
        limit = RateLimiter()
        for n in range(6):
            request = Request({"type": "http", "client": ("192.0.2.5", 80),
                               "headers": [(b"x-forwarded-for", str(n).encode())]})
            self.assertEqual(limit.is_allowed(_client_ip(request)), n < 5)

    @patch("app.ldap_client.Connection")
    def test_transport(self, factory):
        self.assertEqual(client._build_tls().validate, ssl.CERT_REQUIRED)
        conn = factory.return_value
        conn.start_tls.return_value = False
        with self.assertRaises(LDAPException):
            client.open_connection(Mock(), "user", "old")
        conn.bind.assert_not_called()
        with patch.object(client.settings, "LDAP_USE_TLS", False):
            with self.assertRaises(LDAPException):
                client.build_server()

    @patch("app.ldap_service.build_server")
    @patch("app.ldap_service.open_connection")
    def test_user_change(self, connect, server):
        conn = connect.return_value
        conn.entries = [Mock(entry_dn="CN=Example")]
        self.assertTrue(service.change_password("a@example.org", "old", "new")[0])
        connect.assert_called_once_with(server.return_value, user="a@example.org", password="old")
        conn.modify.assert_called_once_with("CN=Example", {"unicodePwd": [
            (ldap3.MODIFY_DELETE, ['"old"'.encode('utf-16-le')]),
            (ldap3.MODIFY_ADD, ['"new"'.encode('utf-16-le')])]})
        conn.unbind.assert_called_once()

    @patch("app.ldap_service.build_server")
    @patch("app.ldap_service.open_connection")
    def test_generic_failure(self, connect, server):
        connect.return_value.entries = []
        args = ("a@example.org", "old", "new")
        missing = service.change_password(*args)
        connect.side_effect = LDAPException("invalid")
        self.assertEqual(missing, service.change_password(*args))
        self.assertFalse(missing[0])
