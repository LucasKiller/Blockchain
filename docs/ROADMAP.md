# Roadmap

## Phase 1 - Backend Foundation

- API REST com FastAPI.
- SQLAlchemy models.
- Validacao com Pydantic.
- SQLite local e PostgreSQL via Docker.
- Verificacao de pagamento Sepolia com Web3.py.
- CLI com Typer.
- Testes Pytest.

## Phase 2 - Smart Contract Escrow

- Criar contrato Solidity de escrow.
- Deposito nativo em ETH.
- Eventos para indexacao.
- Liberação de pagamento por milestone.
- Disputa e resolucao on-chain.
- Testes com Foundry ou Hardhat.

## Phase 3 - ERC20 / USDC

- Suporte a tokens ERC20.
- Validacao de decimals.
- Allowance e transferFrom.
- Indexacao de eventos `Transfer`.
- Suporte a USDC em testnet.

## Phase 4 - Product Features

- Dashboard frontend.
- Historico de acordos por usuario.
- Sistema de reputacao.
- Comentarios e anexos por milestone.
- Notificacoes por email ou webhook.
- Multiplos arbitradores.

## Phase 5 - Async Infrastructure

- Indexador assincrono com Celery ou RQ.
- Jobs recorrentes.
- Retry com backoff.
- Dead-letter queue.
- Observabilidade com logs estruturados.

## Phase 6 - Production Readiness

- Autenticacao JWT/OAuth.
- RBAC.
- Rate limiting.
- Auditoria administrativa.
- Deploy em cloud.
- Monitoramento com Prometheus/Grafana ou OpenTelemetry.
- Alertas de transacoes suspeitas.
- Auditoria externa de smart contract.

