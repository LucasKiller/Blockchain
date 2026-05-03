# Blockchain Flow

Este documento descreve o fluxo de pagamento blockchain do PyChain Escrow.

## Fluxo Atual

1. Um usuario cliente e criado com uma carteira Ethereum.
2. O cliente cria um escrow informando prestador, valor, descricao e prazo.
3. O escrow nasce com status `CREATED`.
4. O cliente envia ETH na Sepolia para `ESCROW_RECEIVER_ADDRESS`.
5. O cliente informa o `tx_hash` em `/escrows/{id}/confirm-deposit`.
6. A API consulta a transacao e o recibo via Web3.py.
7. A API valida:
   - formato do hash;
   - remetente igual a carteira do cliente;
   - destinatario igual a `ESCROW_RECEIVER_ADDRESS`;
   - valor em wei igual ao valor esperado;
   - receipt com status de sucesso;
   - numero minimo de confirmacoes.
8. Se tudo estiver correto, o escrow muda para `FUNDED`.

## Confirmacao de Deposito

O endpoint principal e:

```text
POST /escrows/{id}/confirm-deposit
```

Payload:

```json
{
  "tx_hash": "0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
```

O backend compara a transacao on-chain com os dados do escrow. A comparacao de valor e feita em wei para evitar erro de ponto flutuante.

## Milestones

Milestones representam entregas parciais. Ao aprovar uma milestone:

- status da milestone muda de `PENDING` para `APPROVED`;
- `approved_at` e preenchido;
- escrow muda para `IN_PROGRESS`.

Nesta versao, a aprovacao registra a intencao de pagamento. A liberacao real on-chain fica para a versao com smart contract.

## Disputas

Quando uma disputa e aberta:

- escrow muda para `DISPUTED`;
- milestones nao podem ser aprovadas;
- cancelamento direto e bloqueado;
- apenas admin pode resolver disputa.

Resolucao usa:

```text
POST /escrows/{id}/resolve-dispute
Header: X-Admin-API-Key
```

## Como Seria com Smart Contract

Uma versao de producao deveria mover a custodia para um smart contract:

- `createEscrow(client, provider, amount, deadline)`
- `deposit()` payable
- `approveMilestone(milestoneId)`
- `releasePayment(milestoneId)`
- `openDispute()`
- `resolveDispute(outcome)`

O backend passaria a indexar eventos como:

- `EscrowCreated`
- `Deposited`
- `MilestoneApproved`
- `PaymentReleased`
- `DisputeOpened`
- `DisputeResolved`

## Limitacoes da Versao Atual

- Nao ha smart contract custodial.
- A custodia e representada por um endereco receiver configurado.
- A API nao assina transacoes.
- Nao ha suporte a ERC20/USDC.
- O sync nao varre historico completo de carteira.
- `ADMIN_API_KEY` e uma protecao simples, nao um sistema completo de identidade.

