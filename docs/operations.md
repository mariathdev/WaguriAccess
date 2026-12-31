# Running Waguri Access

[Back to the portal overview](../README.md) · [Environment template](../.env.example) · [Compose file](../docker-compose.yml)

## Directory connection

Use a test organizational unit for the first deployment. The service account needs directory read access for the user lookup and delegated **Reset Password** rights within the intended scope. The [directory service](../app/ldap_service.py) verifies the current password with a user bind before using that delegation.

Create a local `.env` from the template. Use a directory hostname covered by the server certificate. Replace these illustrative values with your test environment and set `LDAP_BIND_PASSWORD` privately. Keep credentials out of version control, screenshots and tickets.

```dotenv
LDAP_SERVER=dc01.example.test
LDAP_PORT=389
LDAP_DOMAIN=example.test
LDAP_BASE_DN=OU=Pilot,DC=example,DC=test
LDAP_BIND_USER=portal@example.test
LDAP_USE_TLS=true
CA_CERT_PATH=/certs/ca.crt
```

The [client](../app/ldap_client.py) uses StartTLS over LDAP. Changing the port to 636 does not activate implicit LDAPS. With StartTLS enabled but no CA path, peer verification is disabled. Supply a readable CA certificate inside the container.

## Network boundary

For a reverse proxy running on the same host, replace the existing `ports` entry under `services.openad` and add a read-only volume. Adjust the host certificate path before starting the container.

```yaml
    ports:
      - "127.0.0.1:8000:8000"
    volumes:
      - "/etc/openad/ca.crt:/certs/ca.crt:ro"
```

Serve the portal and API through the same internal HTTPS origin. Restrict direct access to the backend. The [API](../app/main.py) accepts all CORS origins and trusts the first address in `X-Forwarded-For`. Restrict origins at the proxy and overwrite that header with the verified client address. Keep request bodies out of logs.

## Installation checks

From the repository root, run `docker compose up -d --build` and inspect `docker compose ps`. Compose checks the service every 30 seconds. Use `docker compose logs --tail 50 openad` for recent diagnostics. Logs include IP addresses and user identifiers. Restrict access and leave `LOG_LEVEL=INFO` for normal operation.

| Observation | Check |
| --- | --- |
| `GET /health` returns 503 | Check directory DNS, connectivity, certificate mount and service account configuration. |
| Health is good but a change fails | Health verifies the service bind only. Check the search base, user credentials, delegated reset scope and directory password policy. |
| The portal rejects an existing password | Both the current and new password must contain 12–128 characters. Arrange assisted support for users outside these limits. |
| Users share a rate limit | Check the proxy's client address handling. The default is five attempts per IP in 300 seconds. Counters live in each process and reset on restart. |

Verify the full change flow only with a dedicated test account. Stop the local installation using `docker compose down`.

## Company branding

The browser reads `GET /api/branding` on page load. After editing `.env`, run `docker compose up -d --force-recreate openad` and refresh the page.

| Setting | Visible result |
| --- | --- |
| `BRAND_NAME` and `BRAND_LOGO_URL` | Application name and logo. The bundled mark lives at `/static/brand-mark.svg`. |
| `BRAND_COLOR` and `BRAND_COLOR_ACCENT` | Primary action and hover colors in light mode. Use hexadecimal values with sufficient contrast against white text. |
| `BRAND_UPN_EXAMPLE` | Placeholder illustrating the company's sign-in format. |
| `BRAND_FOOTER` | Optional additional text beside the developer credit. A repeated brand name stays hidden. |

### Log routing

Filter on `logger=waguri-access` for application and directory events. Startup and shutdown also include `service=waguri-access`. The Compose service name stays unchanged so existing deployment commands still target the same container.
