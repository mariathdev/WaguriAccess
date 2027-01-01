<h1 align="center">
  <img src="docs/images/banner.svg" width="100%" alt="Waguri Access">
</h1>

<p align="center">
  <strong>A self-service password change portal for teams using Active Directory.</strong>
</p>

<p align="center">
  <a href="#getting-started">Get started</a> ·
  <a href="#interface-tour">Interface tour</a> ·
  <a href="#how-it-fits-together">Architecture</a> ·
  <a href="#docs">Guides</a>
</p>

Employees who know their current password can change it from a desktop or phone. They enter their company sign-in name, current password and new password in a single form. The portal checks their credentials with the directory and reports the result on the same screen.

[![Waguri Access password form with account and security sections](docs/capturas/portal.webp)](docs/capturas/portal.webp)

<details>
<summary>Change a password</summary>

Follow a request from the attempt limit to the directory connection. The security tests run without a live domain.

[Attempt limits](app/rate_limiter.py) · [Security tests](tests/test_security.py)

</details>

## Getting started

```sh
git clone https://github.com/mariathdev/WaguriAccess.git
cd WaguriAccess
```

To explore the portal without connecting a directory, start with the [interface tour](#interface-tour). For a working installation, use Docker Compose and an isolated test directory with a dedicated service account.

1. Run `cp .env.example .env` in the repository root. Set `LDAP_SERVER`, `LDAP_DOMAIN`, `LDAP_BASE_DN`, `LDAP_BIND_USER` and `LDAP_BIND_PASSWORD`. Keep the file private.
2. Follow the [deployment guide](docs/operations.md) to scope the account and configure certificate trust. StartTLS is mandatory. Keep `LDAP_USE_TLS=true` and mount the CA certificate if your directory uses a private CA. Restrict port 8000 to your proxy before starting the service. Compose publishes it on all interfaces by default.
3. Build the application and check its connection to the directory.

```sh
docker compose up -d --build
curl -fsS http://127.0.0.1:8000/health
```

A successful health check confirms the service account can bind. To verify the full flow, use a designated test account through your internal HTTPS endpoint. A successful submission changes that account's password.

## Interface tour

The interface is in Brazilian Portuguese. **Usuário (UPN)** is the full sign-in name, for example `usuario@empresa.local`. Enter the existing password in **Senha atual** and its replacement in **Nova senha**, then choose **Alterar senha**.

| [![Password length feedback in dark mode](docs/capturas/erro.webp)](docs/capturas/erro.webp) | [![Success confirmation with empty password fields](docs/capturas/sucesso.webp)](docs/capturas/sucesso.webp) |
| --- | --- |
| **Before submitting** the form checks that both passwords contain 12–128 characters. The directory may enforce additional rules. | **After a successful change** the portal clears the form and hides the password fields' contents again. |

Open [Ajuda](docs/capturas/ajuda.webp) for sign-in guidance. On [a phone](docs/capturas/celular.webp), the navigation moves above the form. The theme preference stays in the browser. These screenshots use a simulated directory response.

If you forgot your password, or your current password falls outside the portal's length limits, contact your IT team for assistance.

## How it fits together

| Stage | What happens |
| --- | --- |
| [Portal](app/static/index.html) | Loads company branding from `GET /api/branding` and submits the form to [FastAPI](app/main.py). |
| [Request checks](app/validators.py) | The API applies a [per-IP limit](app/rate_limiter.py) and checks the supplied fields. |
| [Directory operation](app/ldap_service.py) | The user binds over verified StartTLS, resolves their own DN, and submits one delete/add password change. |
| [Connection](app/ldap_client.py) | The LDAP client uses the configured directory host, StartTLS setting and CA path. |

Remove any previously delegated Reset Password rights. The service account only checks connectivity.

## Docs

- [Deployment and operations](docs/operations.md) covers the directory connection, proxy boundary, diagnostics and branding.
- [Environment template](.env.example) lists the settings read by the [configuration module](app/config.py).
- [Compose service](docker-compose.yml) defines the port, health checks, resource limit and log rotation. The [Dockerfile](Dockerfile) describes the runtime.

[All rights reserved](LICENSE.md)

<p align="center"><a href="https://waguri.dev/"><img src="docs/brand/waguri-mark.svg" alt="" width="17" height="19"></a> &nbsp;<sub>Desenvolvido por <a href="https://waguri.dev/">Waguri.dev</a></sub></p>
