# Architecture

PyChain Escrow segue uma arquitetura em camadas para manter API, regra de negocio, banco de dados e integracao blockchain separados.

## Visao Geral

```text
Client / CLI
    |
FastAPI routes
    |
Pydantic schemas
    |
Application services
    |
Repositories
    |
SQLAlchemy models
    |
SQLite or PostgreSQL

BlockchainService
    |
Web3.py
    |
Ethereum Sepolia RPC
```

## API

As rotas em `app/api/routes` sao finas. Elas recebem requests, aplicam dependencias do FastAPI e delegam para services.

Rotas principais:

- `POST /users`
- `GET /users/{id}`
- `GET /users/by-wallet/{wallet_address}`
- `POST /escrows`
- `GET /escrows`
- `GET /escrows/{id}`
- `POST /escrows/{id}/confirm-deposit`
- `POST /escrows/{id}/cancel`
- `POST /escrows/{id}/open-dispute`
- `POST /escrows/{id}/resolve-dispute`
- `POST /escrows/{id}/milestones`
- `GET /escrows/{id}/milestones`
- `POST /milestones/{id}/approve`
- `GET /blockchain/network`
- `GET /blockchain/tx/{tx_hash}`
- `POST /blockchain/verify-payment`

## Schemas

`app/schemas` contem modelos Pydantic para requests e responses. Eles validam:

- enderecos Ethereum;
- hashes de transacao;
- valores positivos;
- formatos de email;
- enums de status.

## Services

`app/services` contem a regra de negocio.

- `EscrowService`: cria escrows, confirma depositos, cancela, abre e resolve disputas.
- `MilestoneService`: cria, lista e aprova milestones.
- `BlockchainService`: consulta rede, transacoes e verifica pagamentos.
- `TransactionSyncService`: sincroniza depositos com hash registrado.

Services tambem garantem regras como:

- nao confirmar deposito duas vezes;
- nao aprovar milestone em escrow disputado;
- nao ultrapassar o valor total do escrow com milestones;
- nao cancelar escrow finalizado.

## Repositories

`app/repositories` isola acesso ao banco. Isso reduz acoplamento entre services e queries SQLAlchemy.

Repositorios atuais:

- `UserRepository`
- `EscrowRepository`
- `MilestoneRepository`

## Database

`app/models` define os modelos SQLAlchemy:

- `User`
- `Escrow`
- `Milestone`
- `BlockchainTransaction`

O projeto usa SQLite por padrao para desenvolvimento local e PostgreSQL no Docker Compose. Alembic esta configurado para migrations.

## Blockchain Integration

`BlockchainService` usa Web3.py para:

- obter informacoes da rede;
- buscar transacao por hash;
- buscar recibo;
- calcular confirmacoes;
- converter ETH/wei;
- validar remetente, destinatario e valor.

Nenhuma chave privada e carregada pela aplicacao.

## Transaction Sync

O comando abaixo executa uma sincronizacao:

```powershell
python -m app.cli sync-transactions
```

O modo continuo pode ser usado em um worker:

```powershell
python -m app.cli sync-transactions --loop --interval 30
```

Nesta versao, o sync verifica escrows que possuem `deposit_tx_hash` registrado e ainda estao em `CREATED`. Em uma evolucao real, o indexador poderia consultar eventos de smart contract ou logs ERC20.

