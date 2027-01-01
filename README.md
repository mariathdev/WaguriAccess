<h1 align="center">
  <img src="docs/images/banner.svg" width="100%" alt="Waguri Access">
</h1>

<p align="center">
  <strong>Portal para que cada pessoa altere a própria senha do Active Directory.</strong>
</p>

<p align="center">
  <a href="#primeiros-passos">Primeiros passos</a> ·
  <a href="#interface">Interface</a> ·
  <a href="#arquitetura">Arquitetura</a> ·
  <a href="#guias">Guias</a>
</p>

Quem sabe a senha atual pode trocá-la pelo computador ou celular. Basta preencher o nome de usuário da empresa, a senha atual e a nova senha no mesmo formulário. O portal verifica as credenciais no diretório e exibe o resultado na própria tela.

[![Formulário do Waguri Access com os dados da conta e os campos de senha](docs/capturas/portal.webp)](docs/capturas/portal.webp)

<details>
<summary>Como funciona a troca de senha</summary>

Acompanhe a solicitação desde a verificação do limite de tentativas até a conexão com o diretório. Os testes de segurança dispensam um domínio ativo.

[Limite de tentativas](app/rate_limiter.py) · [Testes de segurança](tests/test_security.py)

</details>

## Primeiros passos

```sh
git clone https://github.com/mariathdev/WaguriAccess.git
cd WaguriAccess
```

Para conhecer o portal sem conectar um diretório, veja as [telas da interface](#interface). Para testar a troca de senha, use o Docker Compose e um diretório de testes isolado com uma conta de serviço exclusiva.

1. Execute `cp .env.example .env` na raiz do repositório. Preencha `LDAP_SERVER`, `LDAP_DOMAIN`, `LDAP_BASE_DN`, `LDAP_BIND_USER` e `LDAP_BIND_PASSWORD`. Mantenha o arquivo privado.
2. Siga o [guia de implantação](docs/operations.md) para limitar as permissões da conta e configurar a validação dos certificados. O StartTLS é obrigatório. Mantenha `LDAP_USE_TLS=true` e monte o certificado da autoridade certificadora (CA) se o diretório usar uma CA privada. Por padrão, o Compose publica a porta 8000 em todas as interfaces. Antes de iniciar o serviço, restrinja o acesso a essa porta ao proxy.
3. Compile a aplicação e confira a conexão com o diretório.

```sh
docker compose up -d --build
curl -fsS http://127.0.0.1:8000/health
```

Se a verificação de integridade passar, a conta de serviço conseguiu se autenticar. Para testar o fluxo completo, acesse o portal pelo endereço HTTPS interno com uma conta de teste. **O envio bem-sucedido altera a senha dessa conta.**

## Interface

Em **Usuário (UPN)**, informe o nome de acesso completo, como `usuario@empresa.local`. Preencha **Senha atual** e **Nova senha** e selecione **Alterar senha**.

| [![Aviso sobre o tamanho da senha no tema escuro](docs/capturas/erro.webp)](docs/capturas/erro.webp) | [![Confirmação de sucesso com os campos de senha vazios](docs/capturas/sucesso.webp)](docs/capturas/sucesso.webp) |
| --- | --- |
| **Antes do envio**, o formulário verifica se as duas senhas têm de 12 a 128 caracteres. O diretório pode impor outras regras. | **Após a troca**, o portal limpa os campos e volta a ocultar as senhas digitadas. |

Consulte a [Ajuda](docs/capturas/ajuda.webp) para saber como entrar. No [celular](docs/capturas/celular.webp), a navegação fica acima do formulário. O navegador salva a preferência de tema. As capturas mostram respostas simuladas do diretório.

Se você esqueceu a senha ou se a senha atual está fora dos limites de tamanho aceitos pelo portal, entre em contato com a equipe de TI.

## Arquitetura

| Etapa | O que acontece |
| --- | --- |
| [Portal](app/static/index.html) | Carrega a identidade visual da empresa por `GET /api/branding` e envia o formulário ao [FastAPI](app/main.py). |
| [Validação](app/validators.py) | A API aplica um [limite por IP](app/rate_limiter.py) e confere os campos enviados. |
| [Troca no diretório](app/ldap_service.py) | O usuário se autentica via StartTLS com validação do certificado. O serviço identifica o DN do usuário e envia uma única operação que remove a senha antiga e adiciona a nova. |
| [Conexão](app/ldap_client.py) | O cliente LDAP usa o endereço do diretório, a configuração do StartTLS e o caminho do certificado da CA. |

Remova da conta de serviço qualquer permissão de redefinição de senha (`Reset Password`) delegada anteriormente. Essa conta serve apenas para verificar a conexão.

## Guias

- O [guia de implantação e operação](docs/operations.md) explica a conexão com o diretório, a configuração do proxy, o diagnóstico e a personalização.
- O [modelo de ambiente](.env.example) lista os parâmetros que o [módulo de configuração](app/config.py) lê.
- O [serviço do Compose](docker-compose.yml) define a porta, as verificações de integridade, os limites de recursos e a rotação de logs. O [Dockerfile](Dockerfile) descreve o ambiente de execução.

[Todos os direitos reservados](LICENSE.md)

<p align="center"><a href="https://waguri.dev/"><img src="docs/brand/waguri-mark.svg" alt="" width="17" height="19"></a> &nbsp;<sub>Desenvolvido por <a href="https://waguri.dev/">Waguri.dev</a></sub></p>
