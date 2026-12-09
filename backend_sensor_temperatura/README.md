# Monitoramento de temperatura e umidade: API

API que recebe leituras de sensores (ESP32 ou similar) instalados em fazendas, calcula o ITU (Índice de Temperatura e Umidade), registra avisos e alertas e envia e-mail aos usuários da fazenda quando um deles ocorre.

FastAPI, SQLAlchemy 2, PostgreSQL, JWT (PyJWT) e Argon2 para senhas.

## O que ela faz

- Recebe `temperatura` e `umidade` de cada sensor em `POST /monitoramento/`.
- Calcula o ITU e classifica a leitura:

  | Condição | Resultado |
  |---|---|
  | ITU ≥ limite de alerta (padrão 72) | `ALERTA`: grava a medição e o alerta, **envia e-mail** |
  | ITU ≥ limite de aviso (padrão 68) | `AVISO`: grava a medição e o aviso, **envia e-mail** |
  | abaixo dos dois | registro periódico: grava no máximo um a cada `intervalo_envio_periodico` horas (padrão 60), sem e-mail |

- Controla quem vê o quê: superadmin, moderador e usuário, por fazenda.
- Expõe consulta de fazendas, sensores, usuários, parâmetros e do histórico de alertas, avisos e registros periódicos.

Fórmula do ITU: `0,8·T + (UR/100)·(T − 14,4) + 46,4`, arredondada para inteiro. A temperatura e a umidade recebidas são truncadas para inteiro antes do cálculo.

## Requisitos

- Python 3.11 ou superior
- PostgreSQL
- Servidor SMTP, se quiser as notificações por e-mail

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # preencha os valores (veja abaixo)
uvicorn app.main:app --reload
```

A API sobe em `http://127.0.0.1:8000`. A documentação interativa fica em `/docs`.

As tabelas são criadas na inicialização (`Base.metadata.create_all`). Isso só cria o que não existe: se você mudar uma coluna de uma tabela existente, é preciso alterar o banco à mão ou configurar migrações com o Alembic, que está no `requirements.txt` mas ainda não tem configuração no projeto.

## Primeiro superadmin

Não há rota pública de cadastro, e criar usuário exige ser moderador. O primeiro usuário é criado por script, na pasta do projeto:

```python
# criar_admin.py
from app.database.connection import SessionLocal
from app.schemas.usuario import UsuarioCriar
from app.services.usuario_service import UsuarioService

db = SessionLocal()
u = UsuarioService.criar(db, UsuarioCriar(nome="Admin", email="admin@exemplo.com", senha="troque-esta-senha"))
u.superadmin = True
db.commit()
```

```bash
python criar_admin.py
```

Para promover um usuário que já existe: `UPDATE usuarios SET superadmin = true WHERE email = 'fulano@exemplo.com';`

## Configuração (`.env`)

Nunca envie o `.env` para o Git nem o inclua em arquivos compartilhados. O `.env.example` é o modelo.

| Variável | Obrigatória | Descrição |
|---|---|---|
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | sim | conexão com o PostgreSQL |
| `SECRET_KEY` | sim | assina os JWT; mínimo de 32 caracteres. Gere com `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
| `DEVICE_API_KEY` | para os sensores | chave que os sensores enviam em `X-API-Key`; mínimo de 16 caracteres. Sem ela, `POST /monitoramento/` responde 503 |
| `SMTP_HOST`, `SMTP_FROM` | para e-mail | sem os dois, nenhum e-mail é enviado |
| `SMTP_PORT` | não | padrão 587 |
| `SMTP_USER`, `SMTP_PASSWORD` | não | login no SMTP, se o servidor exigir |
| `SMTP_STARTTLS` | não | padrão `true` (porta 587) |
| `SMTP_SSL` | não | `true` para SMTP sobre SSL direto (porta 465); então `SMTP_STARTTLS` é ignorado |
| `EMAIL_FUSO` | não | fuso da data e hora no e-mail; padrão `America/Sao_Paulo` |
| `EMAIL_INTERVALO_MINUTOS` | não | intervalo mínimo entre e-mails do mesmo sensor e motivo; padrão 30; `0` envia sempre |

Também existem `ACCESS_TOKEN_MINUTOS` (padrão 15) e `REFRESH_TOKEN_DIAS` (padrão 7).

## Autenticação e permissões

- `POST /auth/login` recebe formulário (`username` é o e-mail, mais `password`) e devolve `access_token` e `refresh_token`.
- Envie o access token em `Authorization: Bearer <token>`. Ele vale 15 minutos.
- `POST /auth/refresh` troca o refresh token por um novo par. O refresh token é de uso único: o anterior é revogado.
- `POST /auth/logout` revoga os dois tokens.
- Após 5 falhas de login para o mesmo IP e e-mail, a API bloqueia por 15 minutos (429). O controle fica em memória, por processo.

Papéis:

| Papel | Pode |
|---|---|
| **Superadmin** | tudo, em qualquer fazenda; cria e desativa fazendas; altera parâmetros; desativa usuários |
| **Moderador** (por fazenda) | gerencia sensores e vínculos de usuários da fazenda; consulta os históricos |
| **Usuário** (por fazenda) | consulta sensores e históricos da fazenda |

Uma fazenda nunca fica sem moderador: rebaixar ou remover o último retorna 409.

## Endpoints

Rotas que dependem de uma fazenda exigem `fazenda_id` (na URL ou na query). Listagens aceitam `limite` (1 a 200) e `deslocamento`.

| Rota | Quem | Observação |
|---|---|---|
| `POST /monitoramento/` | sensor, com `X-API-Key` | corpo: `dispositivo_id`, `temperatura` (-10 a 50), `umidade` (0 a 100). Responde 204 |
| `POST /auth/login`, `/auth/refresh`, `/auth/logout` | público / com token | veja acima |
| `GET /auth/me`, `GET /auth/admin` | autenticado | dados do usuário; se é superadmin |
| `GET /fazendas/minhas` | autenticado | fazendas do usuário e o papel dele em cada uma |
| `GET`, `POST /fazendas` | superadmin | |
| `GET /fazendas/{id}` | vinculado à fazenda | |
| `PATCH`, `DELETE /fazendas/{id}` | superadmin | `DELETE` desativa |
| `GET /fazendas/{id}/usuarios` | moderador | membros e papéis |
| `PUT`, `DELETE /fazendas/{id}/usuarios/{usuario_id}` | moderador | vincular, alterar papel e desvincular |
| `GET`, `POST /sensores` | leitura: vinculado; escrita: moderador | exigem `?fazenda_id=` |
| `GET`, `PATCH`, `DELETE /sensores/{id}` | leitura: vinculado; escrita: moderador | exigem `?fazenda_id=` |
| `GET /alertas`, `/avisos`, `/periodicos` | vinculado | `?fazenda_id=`; `GET .../{id}` também |
| `GET /parametros` | autenticado | limites de ITU e intervalo |
| `PATCH /parametros` | superadmin | |
| `GET`, `POST /usuarios` | moderador | exigem `?fazenda_id=` |
| `GET`, `PATCH /usuarios/{id}` | o próprio usuário ou superadmin | |
| `DELETE /usuarios/{id}` | superadmin | desativa o usuário |
| `GET /`, `GET /status` | público | verificação de funcionamento |

Códigos de erro: 401 (token ou chave inválidos), 403 (sem permissão), 404 (não encontrado), 409 (conflito, como e-mail repetido ou último moderador), 422 (dados inválidos), 429 (muitas tentativas de login).

## Sensores (ESP32)

O sensor envia a leitura com a chave no cabeçalho:

```http
POST /monitoramento/
X-API-Key: <DEVICE_API_KEY>
Content-Type: application/json

{"dispositivo_id": 1, "temperatura": 28.5, "umidade": 65.0}
```

- `dispositivo_id` é o ID do sensor cadastrado em `/sensores`.
- Use a barra final em `/monitoramento/`; sem ela o FastAPI responde com redirecionamento.
- Em produção use HTTPS: a chave viaja no cabeçalho.
- A chave é compartilhada por todos os sensores. Se um aparelho for comprometido, troque `DEVICE_API_KEY` e regrave todos.

## Notificações por e-mail

Quando uma leitura gera um aviso ou alerta, a API envia um e-mail a cada usuário **ativo** vinculado à fazenda do sensor (moderadores e usuários), um e-mail por pessoa.

O e-mail traz: motivo (Aviso ou Alerta), fazenda, sensor, data e hora, temperatura, umidade e ITU, em texto e HTML.

- O envio ocorre depois de gravar a medição, em segundo plano. Se o SMTP falhar, a leitura continua gravada e o sensor recebe 204.
- Fazenda inativa não envia e-mail.
- Para evitar excesso de mensagens, o mesmo sensor e motivo só geram novo e-mail depois de `EMAIL_INTERVALO_MINUTOS`. Aviso e Alerta têm contagens separadas. O controle fica em memória: com vários processos, cada um conta o seu.
- Falhas de envio aparecem no log `app.email`, sem expor a senha do SMTP.

## Estrutura

```
app/
  main.py            criação da aplicação, tabelas e rotas
  core/              configuração, segurança (hash e JWT), permissões, limite de login
  database/          conexão com o PostgreSQL
  models/            tabelas (SQLAlchemy)
  schemas/           validação de entrada e saída (Pydantic)
  services/          regras de negócio, monitoramento e e-mail
  routers/           endpoints
  exceptions/        conversão de erros de domínio em respostas HTTP
```

Fluxo de uma leitura: `monitoramento_router` valida a chave → `MonitoramentoService.processar` calcula o ITU, grava a medição e o evento e confirma a transação → `EmailService.notificar_evento` roda em segundo plano.

Tabelas: `usuarios`, `fazendas`, `usuarios_fazendas` (papel por fazenda), `sensores`, `medicoes`, `alertas`, `avisos`, `registros_periodicos`, `parametros`, `tokens_revogados`.

## Segurança

- Senhas com Argon2; tokens JWT HS256 com expiração, revogação e rotação do refresh token.
- `POST /monitoramento/` exige chave de dispositivo (comparação em tempo constante).
- Erros de login não revelam se o e-mail existe.
- Dados do e-mail são escapados no HTML e limpos de quebras de linha no cabeçalho.
- Mantenha `.env`, `.venv` e `.idea` fora do Git e de arquivos compartilhados. Se o `.env` já foi compartilhado, troque `SECRET_KEY`, `DEVICE_API_KEY`, a senha do banco e a do SMTP.

## Limitações conhecidas

- Moderador de qualquer fazenda lista todos os usuários do sistema (`GET /usuarios`) e cria contas (`POST /usuarios`). Para restringir ao superadmin, é preciso adaptar a tela de usuários do front-end.
- Temperatura e umidade são truncadas para inteiro antes do cálculo do ITU (28,9 vira 28).
- `intervalo_envio_periodico` é interpretado em **horas**.
- Chave de API única para todos os sensores, não por sensor.
- Limite de login e intervalo de e-mail em memória: não são compartilhados entre processos.
- Não há migrações de banco configuradas.
