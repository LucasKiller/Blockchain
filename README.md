# PyChain Escrow

Blockchain Escrow API in Python.

PyChain Escrow e uma API backend realista para acordos de escrow com verificacao de pagamentos em uma blockchain publica de teste, como Ethereum Sepolia. O projeto foi criado para demonstrar dominio pratico de Python, FastAPI, SQLAlchemy, Web3.py, arquitetura backend e boas praticas de seguranca para aplicacoes blockchain.

> Aviso: este projeto e educacional e de portfolio. Ele nao foi auditado e nao deve ser usado em producao para custodiar fundos reais.

## Problema Que Resolve

Em trabalhos remotos, freelancing e prestacao de servicos, cliente e prestador precisam de uma forma confiavel de acompanhar pagamentos, entregas e disputas. Escrow resolve esse problema mantendo o pagamento bloqueado ate que as condicoes combinadas sejam cumpridas.

Nesta versao, a API:

- cadastra usuarios e carteiras Ethereum;
- cria acordos de escrow;
- registra milestones;
- verifica transacoes na Sepolia via Web3.py;
- muda o escrow para `FUNDED` quando um deposito e confirmado;
- permite aprovar milestones;
- bloqueia pagamentos em disputa;
- protege resolucao de disputa com uma API key administrativa.

## Como Funciona o Escrow Blockchain

1. O cliente cria um escrow informando prestador, valor, descricao e prazo.
2. A API salva o acordo no banco com status `CREATED`.
3. O cliente envia ETH na Sepolia para o endereco configurado em `ESCROW_RECEIVER_ADDRESS`.
4. A API recebe o `tx_hash` e consulta a blockchain usando `WEB3_PROVIDER_URL`.
5. A API valida remetente, destinatario, valor, recibo e numero de confirmacoes.
6. Se a transacao estiver correta, o escrow muda para `FUNDED`.
7. Milestones podem ser aprovadas pelo cliente.
8. Em caso de disputa, o escrow muda para `DISPUTED` e operacoes de pagamento ficam bloqueadas.

## Arquitetura

```text
app/
  api/routes/        FastAPI routers
  core/              enums, errors, security helpers
  models/            SQLAlchemy ORM models
  repositories/      database access layer
  schemas/           Pydantic request/response models
  services/          business rules and blockchain integration
  cli.py             Typer CLI commands
  main.py            FastAPI application entrypoint
```

Camadas principais:

- API: recebe requests HTTP e delega para services.
- Schemas: validam payloads com Pydantic.
- Services: aplicam regras de negocio.
- Repositories: isolam acesso ao banco.
- Models: definem tabelas SQLAlchemy.
- BlockchainService: integra com Ethereum/Sepolia via Web3.py.
- TransactionSyncService: sincroniza depositos pendentes via CLI.

Mais detalhes em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Tecnologias

- Python 3.11+
- FastAPI
- Web3.py
- SQLAlchemy 2.x
- Alembic
- SQLite local ou PostgreSQL via Docker
- Pydantic v2
- Pytest
- Typer
- Docker e Docker Compose

## Instalacao Local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Alternativa usando requirements:

```powershell
pip install -r requirements-dev.txt
```

A API ficara disponivel em:

- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Configuracao `.env`

Exemplo minimo para rodar localmente com SQLite:

```env
DATABASE_URL=sqlite:///./pychain_escrow.db
WEB3_PROVIDER_URL=https://sepolia.example-provider.io/v3/YOUR_KEY
ESCROW_RECEIVER_ADDRESS=0x0000000000000000000000000000000000000000
ADMIN_API_KEY=change-this-admin-key
REQUIRED_CONFIRMATIONS=1
```

Nunca coloque seed phrase, private key ou mnemonic no `.env`.

## Rodando com Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

O Compose sobe:

- `app`: FastAPI em http://127.0.0.1:8000
- `db`: PostgreSQL 16

O container da API executa `alembic upgrade head` antes de iniciar o servidor.

## Testes

```powershell
pytest
```

Os testes cobrem:

- criacao e busca de usuarios;
- validacao de endereco Ethereum;
- criacao, cancelamento e disputa de escrows;
- milestones e limites de valor;
- aprovacao de milestone;
- Web3.py mockado para transacoes validas, incorretas, nao confirmadas e inexistentes.

## CLI

```powershell
python -m app.cli create-demo-data
python -m app.cli check-tx 0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
python -m app.cli sync-transactions
python -m app.cli sync-transactions --loop --interval 30
```

Tambem ha um entrypoint instalavel:

```powershell
pychain-escrow --help
```

## Exemplos de API

Criar usuario:

```bash
curl -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Client",
    "email": "alice@example.com",
    "wallet_address": "0x1111111111111111111111111111111111111111"
  }'
```

Criar escrow:

```bash
curl -X POST http://127.0.0.1:8000/escrows \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": 1,
    "provider_wallet_address": "0x2222222222222222222222222222222222222222",
    "description": "Build and deploy a backend integration",
    "total_amount_eth": "1.50",
    "deadline_at": "2026-06-01T12:00:00Z",
    "milestones": [
      {"description": "Database and API contract", "amount_eth": "0.50"},
      {"description": "Implementation and tests", "amount_eth": "0.70"},
      {"description": "Documentation", "amount_eth": "0.30"}
    ]
  }'
```

Confirmar deposito:

```bash
curl -X POST http://127.0.0.1:8000/escrows/1/confirm-deposit \
  -H "Content-Type: application/json" \
  -d '{"tx_hash": "0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}'
```

Abrir disputa:

```bash
curl -X POST http://127.0.0.1:8000/escrows/1/open-dispute \
  -H "Content-Type: application/json" \
  -d '{"opened_by_wallet": "0x1111111111111111111111111111111111111111", "reason": "Delivery mismatch"}'
```

Resolver disputa como admin:

```bash
curl -X POST http://127.0.0.1:8000/escrows/1/resolve-dispute \
  -H "Content-Type: application/json" \
  -H "X-Admin-API-Key: change-this-admin-key" \
  -d '{"target_status": "IN_PROGRESS", "resolution_note": "Continue after review"}'
```

Verificar pagamento diretamente:

```bash
curl -X POST http://127.0.0.1:8000/blockchain/verify-payment \
  -H "Content-Type: application/json" \
  -d '{
    "tx_hash": "0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "expected_from": "0x1111111111111111111111111111111111111111",
    "expected_to": "0x0000000000000000000000000000000000000000",
    "expected_amount_eth": "1.50"
  }'
```

## Conectando com Sepolia

1. Crie uma conta em um provedor RPC, como Alchemy, Infura ou QuickNode.
2. Gere uma URL HTTPS para Ethereum Sepolia.
3. Configure `WEB3_PROVIDER_URL` no `.env`.
4. Configure `ESCROW_RECEIVER_ADDRESS` com uma carteira de teste.
5. Envie Sepolia ETH da carteira do cliente para `ESCROW_RECEIVER_ADDRESS`.
6. Use o `tx_hash` em `/escrows/{id}/confirm-deposit`.

Esta versao nao assina transacoes e nao usa chave privada. Ela apenas verifica transacoes publicas.

## Estados

Escrow:

- `CREATED`
- `FUNDED`
- `IN_PROGRESS`
- `COMPLETED`
- `DISPUTED`
- `CANCELLED`

Milestone:

- `PENDING`
- `APPROVED`
- `PAID`
- `DISPUTED`

## Documentacao Tecnica

- [Architecture](docs/ARCHITECTURE.md)
- [Blockchain Flow](docs/BLOCKCHAIN_FLOW.md)
- [Security](docs/SECURITY.md)
- [Roadmap](docs/ROADMAP.md)

## Projeto Legado

O arquivo [blockchain.py](blockchain.py) foi preservado como referencia do estudo inicial de blockchain em Flask. A nova aplicacao profissional vive em `app/` e substitui a proposta original por uma API backend focada em escrow e integracao com rede publica de teste.

## Roadmap Curto

- Smart contract real de escrow.
- Suporte a USDC/ERC20.
- Indexador assincrono com Celery ou RQ.
- Autenticacao de usuarios.
- Dashboard frontend.
- Multiplos arbitradores.
- Monitoramento e alertas.

## Licenca

Este repositorio pode ser usado como projeto educacional e portfolio. Ajuste a licenca conforme sua estrategia de publicacao no GitHub.
