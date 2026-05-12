# FastAPI — modelo de API

API REST em [FastAPI](https://fastapi.tiangolo.com/) com configuração por ambiente, SQLAlchemy 2.x, MySQL (driver PyMySQL) pensado para serviços como **Aiven**, documentação OpenAPI (Swagger / ReDoc) e rotas versionadas em `/v1`.

---

## Stack

| Componente | Uso |
|------------|-----|
| FastAPI | HTTP, validação, OpenAPI |
| Uvicorn | Servidor ASGI |
| Pydantic / pydantic-settings | Settings e `.env` |
| SQLAlchemy 2.x | ORM e sessões |
| PyMySQL | Driver MySQL (`mysql+pymysql://`) |

Versões fixas em `requirements.txt`.

---

## Estrutura do repositório

```
FastAPI/
├── README.md                 # Este arquivo — manter alinhado ao código
├── requirements.txt
├── .env                      # Local (não versionar — está no .gitignore)
├── .env.example              # Modelo de variáveis
├── .gitignore
└── app/
    ├── __init__.py
    ├── main.py               # create_app(), lifespan, instância `app`
    ├── core/
    │   ├── config.py         # Settings (env)
    │   └── database.py       # Base ORM, engine, SessionLocal, get_db
    └── api/
        └── v1/
            ├── router.py     # Router prefix /v1
            └── routes/
                └── health.py # /health e /health/db
```

Novos recursos: novos routers em `app/api/v1/routes/`, registrar em `app/api/v1/router.py`. Modelos ORM herdam `Base` de `app.core.database`.

---

## Pré-requisitos

- Python 3.11+ instalado no sistema (no terminal, `python3 --version` ou `python --version` deve mostrar a versão).
- Conta MySQL acessível (ex.: **Aiven**) e o arquivo **CA** se o serviço exigir SSL.

---

## Guia para quem nunca usou ambiente virtual (`.venv`)

O **ambiente virtual** é uma pasta (aqui chamada `.venv`) onde ficam instaladas as bibliotecas **só deste projeto**. Assim não misturamos versões com outros cursos ou projetos no mesmo computador.

- **Criar o `.venv`** — faz-se **uma vez** (por pasta do projeto), com `python -m venv .venv`.
- **Ativar o `.venv`** — faz-se **sempre que você abrir um novo terminal** para trabalhar neste projeto. Enquanto estiver ativo, o comando `pip` e o `python` passam a usar essa pasta. No Linux/macOS usa-se o comando `source ...`; no Windows, outro comando equivalente (abaixo).
- Quando o ambiente está ativo, costuma aparecer `(.venv)` no início da linha do terminal.

---

## Configuração (primeira vez no projeto)

Faça isso na **raiz** do repositório (a pasta onde está o `requirements.txt`).

### 1. Abrir o terminal nessa pasta

**Linux / macOS**

```bash
cd /caminho/para/FastAPI
```

**Windows (PowerShell)**

```powershell
cd C:\caminho\para\FastAPI
```

### 2. Criar o ambiente virtual (uma vez)

Isso só cria a pasta `.venv`. **Ainda não instala** as bibliotecas do projeto.

**Linux / macOS**

```bash
python3 -m venv .venv
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
```

Se `python3` não existir no Windows, tente `python` no lugar.

### 3. Ativar o ambiente virtual (cada sessão de terminal)

**Sempre** que você abrir um **novo** terminal para desenvolver, entre de novo na pasta do projeto (passo 1) e execute **somente** a ativação:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear scripts, em uma sessão como administrador você pode liberar só para o seu usuário:  
`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

Confira se aparece `(.venv)` no prompt. Para **sair** do ambiente virtual em outro momento: `deactivate`.

### 4. Instalar as dependências do projeto (primeira vez, ou após mudanças no `requirements.txt`)

Com o ambiente **ativado** (passo 3):

```bash
pip install -r requirements.txt
```

(O mesmo comando serve em Linux, macOS e Windows com venv ativo.)

### 5. Copiar o arquivo de configuração local

**Linux / macOS**

```bash
cp .env.example .env
```

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

### 6. Editar o `.env`

Abra o arquivo `.env` em um editor e preencha com seus dados. Consulta rápida:

| Variável | Descrição |
|----------|-----------|
| `APP_NAME` | Título da app na documentação OpenAPI |
| `DEBUG` | `true` ativa echo SQL no SQLAlchemy |
| `HOST` / `PORT` | Referência para documentação; o Uvicorn usa os argumentos da linha de comando |
| `DB_USER` | Usuário MySQL |
| `DB_PASSWORD` | Senha |
| `DB_HOST` | Host (ex.: `*.a.aivencloud.com`) |
| `DB_PORT` | Porta do serviço |
| `DB_NAME` | Nome do banco de dados |
| `DB_SSL_CA` | Caminho para o CA (ex.: `./ca.pem`). Vazio = sem `ssl` explícito no cliente |

---

## Executar o backend (dia a dia)

1. Abra o terminal na **raiz** do projeto (onde está o `requirements.txt`).
2. **Ative** o ambiente virtual (seção “3. Ativar…” acima): `source .venv/bin/activate` (Linux/macOS) ou `.\.venv\Scripts\Activate.ps1` (PowerShell).
3. **Inicie** o servidor:

**Linux / macOS**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Windows (PowerShell)** — o comando é o mesmo com o venv ativo:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Sem ativar o venv** (menos comum): você pode chamar o executável dentro da pasta `.venv`:

**Linux / macOS**

```bash
.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000
```

- **Swagger UI:** http://127.0.0.1:8000/docs  
- **ReDoc:** http://127.0.0.1:8000/redoc  
- **OpenAPI JSON:** http://127.0.0.1:8000/openapi.json  

Para parar o servidor: no terminal onde ele estiver rodando, **Ctrl+C**.

---

## Endpoints (resumo)

| Método | Caminho | Descrição |
|--------|---------|-----------|
| GET | `/` | Mensagem simples e link para `/docs` |
| GET | `/v1/health` | Saúde da API (sem banco de dados) |
| GET | `/v1/health/db` | Conexão ao MySQL, latência e versão do servidor quando disponível (`503` se falhar) |

---

## Manutenção deste README

Em **qualquer alteração estrutural** (novas pastas, routers, variáveis de ambiente, dependências, comandos para subir o projeto ou fluxo de deploy), **atualize este README na mesma alteração** para o próximo desenvolvedor não depender de conversas ou memória.

---

## Licença

Defina aqui a licença do projeto, se aplicável.
