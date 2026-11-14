# PHASE 2: ARCHITECTURE AUDIT REPORT

Project: task-manager-api  
Stack: Python + Flask + Flask-SQLAlchemy  
Files: 10 analyzed | ~820 lines of code

## Summary

CRITICAL: 1 | HIGH: 2 | MEDIUM: 2 | LOW: 2

## Architecture Snapshot

- Domain: Task Manager API com usuarios, tasks, categorias e relatorios
- Persistence: SQLite com `Flask-SQLAlchemy`
- Current architecture: Parcialmente organizada em `models/`, `routes/`, `services/` e `utils/`, mas com forte acoplamento e regras espalhadas nas rotas
- Main hotspots: `routes/task_routes.py`, `routes/user_routes.py`, `routes/report_routes.py`, `models/user.py`, `app.py`, `services/notification_service.py`

## Findings

### [CRITICAL] Autenticacao fake e ausencia de protecao real nas rotas
File: `routes/user_routes.py:185-211`, `app.py:18-20`
Pattern: Missing Authentication / Authorization
Description: o login retorna um token falso e nenhuma rota usa autenticacao ou autorizacao de fato para proteger operacoes sensiveis.
Evidence: o endpoint `/login` devolve `fake-jwt-token-<id>` e os blueprints de usuarios, tasks e relatorios sao registrados sem qualquer middleware de seguranca.
Impact: qualquer cliente pode ler, criar, atualizar e excluir dados sensiveis sem controle de acesso real.
Recommendation: implementar autenticacao real, middleware de autorizacao por papel e proteger endpoints administrativos e de escrita.

### [HIGH] Senhas com MD5 e hash exposto nas respostas da API
File: `models/user.py:16-32`
Pattern: Weak Password Storage
Description: o modelo usa MD5 para armazenar senha e ainda devolve o hash no `to_dict()`.
Evidence: `set_password()` e `check_password()` usam `hashlib.md5`, e `to_dict()` inclui o campo `password`.
Impact: credenciais ficam vulneraveis a brute force e o hash ainda e exposto para clientes da API.
Recommendation: migrar para `werkzeug.security` ou equivalente forte e nunca serializar senha ou hash nas respostas.

### [HIGH] Credenciais SMTP hardcoded em servico de notificacao
File: `services/notification_service.py:7-19`
Pattern: Hardcoded Secrets / Sensitive Configuration
Description: o servico de notificacao embute host, usuario e senha diretamente no codigo.
Evidence: `email_user = 'taskmanager@gmail.com'` e `email_password = 'senha123'` estao hardcoded e usados em `server.login(...)`.
Impact: expoe segredos operacionais e torna trivial o comprometimento do canal de notificacao.
Recommendation: mover credenciais para configuracao de ambiente e encapsular envio de email por adaptador seguro.

### [MEDIUM] N+1 queries e serializacao pesada na listagem de tasks
File: `routes/task_routes.py:14-59`
Pattern: N+1 Query / Inefficient Data Fetching
Description: a listagem carrega todas as tasks e faz consultas adicionais de usuario e categoria dentro do loop.
Evidence: para cada task, o codigo executa `User.query.get(...)` e `Category.query.get(...)`.
Impact: o desempenho degrada rapidamente com o crescimento da base e aumenta custo de resposta.
Recommendation: usar eager loading ou joins e consolidar a serializacao em camada propria.

### [MEDIUM] Criacao automatica de schema no boot da aplicacao
File: `app.py:30-31`
Pattern: Runtime Schema Management
Description: o schema do banco e criado toda vez que a aplicacao sobe.
Evidence: `with app.app_context(): db.create_all()` roda no bootstrap principal.
Impact: mistura responsabilidade de migracao com runtime, dificulta deploy previsivel e mascara problemas de setup.
Recommendation: mover criacao/migracao de schema para comando explicito de setup ou ferramenta de migracao.

### [LOW] Regras e validacoes duplicadas entre rotas, models e helpers
File: `routes/task_routes.py:30-39`, `routes/task_routes.py:110-145`, `routes/user_routes.py:171-180`, `models/task.py:38-60`, `utils/helpers.py:57-108`
Pattern: Duplicated Validation / Rule Drift
Description: validacoes de status, prioridade, datas e calculo de overdue aparecem repetidas em varios pontos.
Evidence: as mesmas regras sao reimplementadas em `task_routes.py`, `user_routes.py`, `models/task.py` e `utils/helpers.py`.
Impact: aumenta custo de manutencao e o risco de comportamento inconsistente entre endpoints.
Recommendation: centralizar validacao e regras de negocio em services/schemas reutilizaveis.

### [LOW] Imports e utilitarios mortos aumentam ruido da codebase
File: `app.py:7-7`, `routes/task_routes.py:7-7`, `routes/user_routes.py:6-6`, `routes/report_routes.py:7-8`, `utils/helpers.py:2-7`
Pattern: Dead Code / Unused Imports
Description: diversos modulos importam bibliotecas que nao sao usadas e `utils/helpers.py` concentra funcoes sem integracao clara com o fluxo principal.
Evidence: ha imports como `os`, `sys`, `json`, `time`, `math`, `hashlib` e helpers como `generate_id()` e `sanitize_string()` sem uso efetivo relevante.
Impact: reduz clareza, aumenta ruido cognitivo e dificulta distinguir o que realmente participa do comportamento da aplicacao.
Recommendation: remover imports/funcoes mortas e manter apenas utilitarios realmente usados pela aplicacao.

## Deprecated APIs

- API: `Query.get()`
  File: `routes/task_routes.py:42`, `routes/task_routes.py:51`, `routes/task_routes.py:67`, `routes/task_routes.py:117`, `routes/task_routes.py:122`, `routes/task_routes.py:158`, `routes/task_routes.py:188`, `routes/task_routes.py:195`, `routes/task_routes.py:227`, `routes/user_routes.py:29`, `routes/user_routes.py:94`, `routes/user_routes.py:136`, `routes/user_routes.py:155`, `routes/report_routes.py:105`, `routes/report_routes.py:192`, `routes/report_routes.py:213`
  Reason: `Query.get()` e uma API legada no ecossistema SQLAlchemy 2.x e tende a ser substituida.
  Modern alternative: usar `db.session.get(Model, id)` ou equivalentes orientados a session.

## Refactoring Priorities

1. Implementar autenticacao/autorizacao real e remover o token fake.
2. Migrar configuracoes e segredos para modulo de config, eliminando MD5 e credenciais hardcoded.
3. Reorganizar regras de negocio para services/controllers e reduzir N+1, duplicacao e uso de APIs legadas.

================================
Total: 7 findings
================================
