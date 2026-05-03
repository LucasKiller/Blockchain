# Security

PyChain Escrow e um projeto educacional e de portfolio. Ele demonstra boas praticas iniciais, mas nao e seguro para producao nem auditado para custodiar fundos reais.

## Principios Implementados

- Validacao de entrada com Pydantic.
- Validacao de endereco Ethereum com Web3.py.
- Validacao de hash de transacao.
- Separacao entre API, schemas, services, repositories e models.
- Nenhuma private key, seed phrase ou mnemonic e salva.
- Endpoints administrativos usam `X-Admin-API-Key`.
- Transacoes sao comparadas por remetente, destinatario, valor e confirmacao.

## Riscos de Blockchain

Transacoes blockchain sao irreversiveis. Um erro de endereco, rede ou valor pode causar perda permanente de fundos. O backend deve sempre validar:

- rede correta;
- chain id esperado;
- remetente esperado;
- destinatario esperado;
- valor exato;
- status do receipt;
- confirmacoes minimas.

## Chaves Privadas

Este projeto nao usa chaves privadas. Isso e intencional. Em sistemas reais:

- nunca salve seed phrase no banco;
- nunca commite private key;
- prefira carteiras externas, MPC, HSM ou servicos de custodia;
- limite permissoes de qualquer chave operacional;
- use rotacao e monitoramento.

## Reentrancia

Esta versao nao possui smart contract, entao nao ha superficie direta de reentrancia on-chain. Ainda assim, qualquer evolucao com contrato deve considerar:

- checks-effects-interactions;
- `ReentrancyGuard`;
- pull payments;
- limites de gas;
- auditoria externa;
- testes de fuzzing.

## Admin API Key

`ADMIN_API_KEY` e apenas uma protecao simples para demonstracao. Para producao, substitua por:

- autenticacao forte;
- RBAC;
- auditoria de acoes administrativas;
- rotacao de credenciais;
- rate limiting;
- logs imutaveis para resolucao de disputa.

## Por Que Nao Usar em Producao

- Nao existe smart contract auditado.
- Nao existe assinatura segura de transacoes.
- Nao existe sistema completo de identidade.
- Nao existe motor de disputas robusto.
- Nao ha monitoramento, alertas ou protecao contra abuso.
- Nao ha cobertura de todos os cenarios de rede e reorganizacao de blocos.

## Proximos Passos de Seguranca

- Criar smart contract e testes com Foundry ou Hardhat.
- Auditar contrato.
- Validar chain id antes de aceitar transacoes.
- Aumentar confirmacoes por rede e valor.
- Adicionar autenticacao JWT/OAuth.
- Implementar RBAC para admin e arbitradores.
- Adicionar rate limiting.
- Adicionar logs estruturados e trilha de auditoria.
- Monitorar transacoes e eventos on-chain.

