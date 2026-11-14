# PHASE 2: ARCHITECTURE AUDIT REPORT

Project: ecommerce-api-legacy  
Stack: Node.js + Express  
Files: 3 analyzed | ~180 lines of code

## Summary

CRITICAL: 2 | HIGH: 1 | MEDIUM: 2 | LOW: 2

## Architecture Snapshot

- Domain: LMS API com fluxo de checkout, matriculas e relatorio financeiro
- Persistence: SQLite em memoria com `sqlite3`
- Current architecture: Monolito pequeno com `AppManager` concentrando schema, seeds, regras de negocio e rotas HTTP
- Main hotspots: `src/AppManager.js`, `src/utils.js`, `src/app.js`

## Findings

### [CRITICAL] Rotas administrativas e destrutivas sem autenticacao ou autorizacao
File: `src/AppManager.js:80-136`
Pattern: Missing Authentication / Authorization
Description: o relatorio financeiro administrativo e a remocao de usuarios ficam expostos sem qualquer validacao de identidade ou papel.
Evidence: `GET /api/admin/financial-report` e `DELETE /api/users/:id` sao registrados diretamente sem middleware ou checagem de permissao.
Impact: qualquer cliente HTTP pode consultar dados sensiveis e remover usuarios do sistema.
Recommendation: introduzir autenticacao e autorizacao centralizadas antes de expor operacoes administrativas ou destrutivas.

### [CRITICAL] Segredos hardcoded e vazamento de dados sensiveis de pagamento em log
File: `src/utils.js:1-7`, `src/AppManager.js:45-46`
Pattern: Hardcoded Secrets / Sensitive Logging
Description: a aplicacao guarda credenciais e chaves no codigo-fonte e ainda registra dados de cartao e chave do gateway durante o checkout.
Evidence: `dbPass`, `paymentGatewayKey` e `smtpUser` estao hardcoded em `utils.js`; o checkout executa `console.log` com `${cc}` e `${config.paymentGatewayKey}`.
Impact: expoe segredos operacionais e dados financeiros sensiveis, com alto risco de comprometimento e nao conformidade.
Recommendation: mover configuracoes sensiveis para variaveis de ambiente e remover qualquer log de cartao, token ou chave privada.

### [HIGH] Hash de senha inseguro e credenciais fracas no fluxo de cadastro
File: `src/utils.js:17-23`, `src/AppManager.js:68-69`, `src/AppManager.js:18-18`
Pattern: Weak Password Storage
Description: o sistema usa um pseudo-hash customizado fraco e ainda semeia usuario inicial com senha trivial.
Evidence: `badCrypto()` concatena trechos de base64 e retorna apenas 10 caracteres; novos usuarios usam esse hash e o seed inicial grava `'123'`.
Impact: contas podem ser facilmente comprometidas por brute force, previsibilidade ou vazamento do algoritmo.
Recommendation: usar algoritmo apropriado como `bcrypt` ou `argon2`, exigir senhas fortes e remover credenciais fracas de seed.

### [MEDIUM] Checkout sem transacao atomica e com risco de inconsistencias
File: `src/AppManager.js:50-61`, `src/AppManager.js:66-75`
Pattern: Missing Transaction Boundary
Description: criacao de usuario, matricula, pagamento e auditoria acontecem em etapas independentes, sem rollback coordenado.
Evidence: o fluxo encadeia multiplos `db.run()`; se pagamento ou auditoria falharem, as etapas anteriores permanecem gravadas.
Impact: deixa o banco em estado parcial, com matriculas, pagamentos e logs fora de sincronia.
Recommendation: encapsular o checkout em caso de uso com transacao explicita e rollback em falhas intermediarias.

### [MEDIUM] God Class com schema, seed, rotas e negocio no mesmo modulo
File: `src/AppManager.js:4-139`
Pattern: God Class / Mixed Responsibilities
Description: uma unica classe abre conexao, cria schema, popula seeds, registra rotas e executa regras de checkout e relatorios.
Evidence: `constructor()`, `initDb()` e `setupRoutes()` concentram responsabilidades de infraestrutura, dominio e HTTP.
Impact: dificulta testes isolados, aumenta acoplamento e torna a migracao para MVC mais custosa.
Recommendation: separar configuracao, acesso a dados, controllers e rotas em modulos independentes por dominio.

### [LOW] Contrato de entrada pouco legivel por uso de campos abreviados
File: `src/AppManager.js:29-35`
Pattern: Inconsistent API Contract
Description: o checkout recebe parametros com nomes curtos e pouco semanticos.
Evidence: o handler usa `usr`, `eml`, `pwd`, `c_id` e `card` em vez de nomes descritivos.
Impact: piora a ergonomia da API e aumenta a chance de uso incorreto por clientes.
Recommendation: padronizar o payload com nomes autoexplicativos e validacao consistente de entrada.

### [LOW] Respostas HTTP e mensagens sem padronizacao
File: `src/AppManager.js:35-38`, `src/AppManager.js:41-41`, `src/AppManager.js:48-60`, `src/AppManager.js:131-136`
Pattern: Inconsistent Error Handling / API Contract
Description: a API mistura `send()` textual, `json()` parcial e mensagens informais no mesmo fluxo.
Evidence: aparecem respostas como `Bad Request`, `Erro DB`, `Pagamento recusado`, `json({ msg: "Sucesso" })` e `Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.`
Impact: dificulta consumo pelos clientes, reduz previsibilidade do contrato e mistura detalhes internos na resposta.
Recommendation: centralizar o tratamento de erros e padronizar payloads, mensagens e codigos HTTP.

## Deprecated APIs

- Nenhuma API explicitamente deprecated foi identificada com evidencia suficiente nesta auditoria estatica.

## Refactoring Priorities

1. Isolar riscos criticos: proteger rotas administrativas, remover segredos hardcoded e eliminar logs de dados sensiveis.
2. Separar a `AppManager` em camadas MVC com configuracao, rotas, controllers e modulos de persistencia.
3. Tornar o checkout transacional e endurecer autenticacao, senhas e contrato HTTP.

================================
Total: 7 findings
================================
