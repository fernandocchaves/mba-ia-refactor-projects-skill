================================
PHASE 2: ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1 (flask-cors 5.0.1)
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 6 | HIGH: 3 | MEDIUM: 4 | LOW: 3

## Architecture Snapshot
- Domain: E-commerce API (produtos, usuarios, pedidos, relatorios de vendas)
- Persistence: SQLite via `sqlite3`, SQL manual concatenado, conexao global unica
- Current architecture: Monolitica em 4 arquivos, sem separacao clara de camadas (rotas e SQL administrativo em `app.py`, regras + HTTP + side effects em `controllers.py`, SQL de todos os dominios em `models.py`, schema/seed/conexao em `database.py`)
- Main hotspots: `models.py`, `controllers.py`, `app.py`, `database.py`

## Findings

### [CRITICAL] Execucao arbitraria de SQL sem autenticacao
File: app.py:59-78
Pattern: Injection Risk / Missing Authentication
Description: o endpoint `POST /admin/query` recebe SQL no corpo e executa diretamente no banco, inclusive comandos de escrita, sem qualquer credencial.
Evidence: `cursor.execute(query)` com `query = dados.get("sql", "")`; comandos que nao comecam com SELECT recebem `db.commit()`.
Impact: qualquer cliente HTTP le, altera ou destroi toda a base (incluindo a tabela `usuarios` com senhas).
Recommendation: remover o endpoint ou restringi-lo a papel `admin` via middleware central (playbook, padrao 13), aceitando apenas leitura.

### [CRITICAL] Reset destrutivo do banco exposto publicamente
File: app.py:47-57
Pattern: Missing Authentication / Authorization
Description: o endpoint `POST /admin/reset-db` apaga todas as tabelas de negocio sem protecao.
Evidence: executa `DELETE FROM itens_pedido`, `pedidos`, `produtos` e `usuarios` e faz commit.
Impact: uma unica chamada anonima apaga toda a base.
Recommendation: exigir papel `admin` via middleware central e mover a operacao para model/controller.

### [CRITICAL] SQL injection espalhado na camada de dados
File: models.py:28-28, models.py:47-50, models.py:57-61, models.py:68-68, models.py:92-92, models.py:109-111, models.py:126-129, models.py:140-166, models.py:174-192, models.py:279-281, models.py:289-299
Pattern: Injection Risk / Unsafe Query Construction
Description: praticamente todas as queries sao montadas por concatenacao com dados vindos da requisicao.
Evidence: login `"... WHERE email = '" + email + "' AND senha = '" + senha + "'"`; busca `"nome LIKE '%" + termo + "%'"`; inserts/updates de produto e usuario concatenados.
Impact: bypass de login (`' OR 1=1--`), vazamento e corrupcao de dados.
Recommendation: usar parametros posicionais (`?`) em todas as queries e concentrar o acesso a dados em models.

### [CRITICAL] Senhas em texto puro e expostas na API
File: database.py:26-35, database.py:75-83, models.py:72-103, models.py:109-111
Pattern: Weak Password Storage
Description: a coluna `senha` guarda texto puro, o seed usa senhas fracas e as respostas de usuario serializam a senha.
Evidence: `get_todos_usuarios()` e `get_usuario_por_id()` retornam `"senha": row["senha"]`; login compara senha em SQL.
Impact: qualquer leitura de usuario vaza credenciais reutilizaveis.
Recommendation: hash com `werkzeug.security.generate_password_hash`/`check_password_hash`, migrar senhas legadas e nunca serializar `senha`.

### [CRITICAL] Segredos hardcoded, debug habilitado e vazamento de configuracao sensivel
File: app.py:6-9, app.py:80-88, controllers.py:264-290
Pattern: Hardcoded Secrets / Sensitive Configuration
Description: `SECRET_KEY` literal no codigo, `debug=True` com bind em `0.0.0.0`, e `/health` devolve `secret_key`, `db_path` e `debug`.
Evidence: `app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"`; healthcheck retorna `"secret_key": "minha-chave-super-secreta-123"`.
Impact: a chave que assinaria sessoes/tokens fica publica e versionada; debugger Werkzeug exposto na rede permite execucao remota de codigo.
Recommendation: modulo de config lendo variaveis de ambiente, debug desligado por padrao, host local por padrao e `/health` minimo.

### [CRITICAL] God Module: dados de todos os dominios em um arquivo e controllers multifuncao
File: models.py:1-314, controllers.py:1-292
Pattern: God Class / God Module
Description: `models.py` concentra SQL, serializacao e regras de produtos, usuarios, pedidos, busca e relatorio financeiro; `controllers.py` mistura binding HTTP, validacao, regra de negocio, notificacoes e healthcheck dos quatro dominios.
Evidence: `models.py` vai de `get_todos_produtos()` (linha 4) a `relatorio_vendas()` (linha 235) e `buscar_produtos()` (linha 285); `controllers.py` tem 19 handlers sem coesao de dominio, incluindo `health_check()` com SQL proprio.
Impact: impossivel testar um dominio isoladamente; qualquer mudanca em um fluxo arrisca regressao nos demais.
Recommendation: separar por dominio em `models/` (produto, usuario, pedido), `controllers/` e `routes/`, com `app.py` apenas como composition root (playbook, padroes 1, 2, 3 e 12).

### [HIGH] Rotas sensiveis sem controle de acesso
File: app.py:14-28, controllers.py:167-186
Pattern: Missing Authentication / Authorization
Description: nenhuma rota exige credencial e o login nao emite token, entao nao existe identidade nem papel para autorizar. Rotas afetadas:
  - `GET /usuarios` (app.py:18) — lista dados pessoais de todos os usuarios;
  - `GET /usuarios/<id>` (app.py:19) — dados de qualquer usuario;
  - `GET /pedidos` (app.py:24) — todos os pedidos de todos os clientes;
  - `GET /pedidos/usuario/<usuario_id>` (app.py:25) — pedidos de qualquer usuario;
  - `PUT /pedidos/<pedido_id>/status` (app.py:26) — qualquer cliente aprova/cancela pedidos;
  - `GET /relatorios/vendas` (app.py:28) — faturamento da loja;
  - `POST /pedidos` (app.py:23) — cria pedido em nome de qualquer `usuario_id` do corpo;
  - `POST/PUT/DELETE /produtos` (app.py:14-16) — qualquer cliente altera o catalogo;
  - `/admin/*` (ver findings CRITICAL acima).
Evidence: rotas registradas com `app.add_url_rule` sem middleware/guard; `login()` devolve apenas o objeto do usuario (controllers.py:176-180).
Impact: qualquer cliente consulta dados pessoais e financeiros e altera o estado do sistema. Classificado como HIGH (abaixo do padrao CRITICAL do catalogo) porque as rotas destrutivas `/admin/*` ja estao cobertas pelos dois findings CRITICAL acima; este finding cobre exposicao de leitura e alteracao de status, sem destruicao de dados.
Recommendation: aplicar o padrao 13 do playbook: login emitindo token assinado com expiracao, `before_request` central deny-by-default com politica declarada por rota (`public`, `authenticated`, `owner_or_admin`, `admin`) cobrindo todas as rotas listadas, e smoke test 401/403/2xx por rota protegida.

### [HIGH] Camada HTTP acessando banco e executando regra de negocio
File: app.py:47-78, controllers.py:188-220, controllers.py:237-255, controllers.py:264-274
Pattern: Data Access from HTTP Layer / Business Logic in Routes
Description: handlers de rota abrem cursor e executam SQL diretamente, e controllers HTTP disparam side effects de negocio (notificacoes de email/SMS/push, regras pos-mudanca de status).
Evidence: `reset_database()` e `executar_query()` em `app.py` usam `get_db().cursor()`; `health_check()` executa `SELECT COUNT(*)` no controller; `criar_pedido()` e `atualizar_status_pedido()` decidem notificacoes dentro do handler.
Impact: a borda HTTP fica acoplada ao schema e as regras nao podem ser reutilizadas nem testadas sem requisicao.
Recommendation: rotas apenas fazem binding/serializacao, controllers orquestram, models encapsulam SQL e notificacoes vao para um servico dedicado (playbook, padroes 1 e 2).

### [HIGH] Conexao SQLite global compartilhada entre threads
File: database.py:4-12
Pattern: Global Mutable State
Description: uma unica conexao global e criada com `check_same_thread=False` e reutilizada por todas as requisicoes; schema e seed rodam dentro de `get_db()`.
Evidence: `global db_connection`; `sqlite3.connect(db_path, check_same_thread=False)`.
Impact: concorrencia insegura entre requisicoes, transacoes de uma requisicao vazando para outra e efeito colateral de inicializacao escondido no acesso a dados.
Recommendation: conexao por requisicao via `flask.g` + `teardown_appcontext`, e `init_db()` explicito no composition root (playbook, padrao 8).

### [MEDIUM] Integridade referencial fraca no fluxo de pedidos
File: controllers.py:188-206, database.py:36-53
Pattern: Duplicated Validation / Rule Drift
Description: `criar_pedido()` aceita `usuario_id` sem validar existencia e as tabelas `pedidos`/`itens_pedido` nao tem foreign keys; `quantidade` nao e validada como inteiro positivo.
Evidence: apenas `if not usuario_id` e `if not itens`; schema sem `FOREIGN KEY`.
Impact: pedidos orfaos, quantidades negativas aumentando estoque e relatorios inconsistentes.
Recommendation: validar usuario, produto e quantidade no controller, adicionar FKs e criar pedido em transacao unica.

### [MEDIUM] N+1 queries na listagem de pedidos
File: models.py:171-201, models.py:203-233
Pattern: N+1 Query / Inefficient Data Fetching
Description: cada pedido dispara consulta de itens e cada item dispara consulta de produto; o codigo e duplicado entre as duas funcoes.
Evidence: `cursor2` e `cursor3` abertos dentro dos loops.
Impact: custo cresce com pedidos x itens.
Recommendation: buscar itens com `JOIN produtos` em uma unica query e reutilizar a mesma funcao de montagem (playbook, padrao 9).

### [MEDIUM] Tratamento de erro generico vazando detalhes internos
File: controllers.py:10-12, controllers.py:60-62, controllers.py:218-220, controllers.py:291-292, app.py:77-78
Pattern: Broad Exception Handling
Description: todo handler usa `except Exception as e` e devolve `str(e)` com HTTP 500, inclusive erros de validacao de tipo.
Evidence: `return jsonify({"erro": str(e)}), 500` repetido em todos os controllers.
Impact: mensagens de banco/SQL vazam ao cliente e erros de entrada viram 500.
Recommendation: excecoes de dominio (`ValidationError`, `NotFoundError`, `UnauthorizedError`, `ForbiddenError`) tratadas por error handler central (playbook, padrao 10).

### [MEDIUM] Validacoes duplicadas e divergentes nos fluxos de produto
File: controllers.py:24-62, controllers.py:64-96
Pattern: Duplicated Validation / Rule Drift
Description: create e update repetem as mesmas regras, mas o update esqueceu validacao de tamanho do nome e de categoria.
Evidence: checagens de `nome`, `preco`, `estoque` copiadas; `categorias_validas` apenas no create.
Impact: o update aceita categoria invalida e nome vazio que o create rejeita.
Recommendation: funcao de validacao unica reutilizada por create e update (playbook, padrao 7).

### [LOW] Magic numbers e listas de dominio soltas no codigo
File: models.py:256-262, controllers.py:52-52, controllers.py:242-242, models.py:247-253
Pattern: Magic Numbers / Hardcoded Business Rules
Description: faixas de desconto do relatorio, lista de categorias validas e lista de status aparecem como literais inline.
Evidence: `if faturamento > 10000: desconto = faturamento * 0.1` / `> 5000: 0.05` / `> 1000: 0.02`; `["pendente", "aprovado", "enviado", "entregue", "cancelado"]` inline.
Impact: regra comercial sem nome e valores repetidos em pontos diferentes, faceis de divergir.
Recommendation: extrair constantes nomeadas (`SALES_DISCOUNT_TIERS`, `VALID_STATUSES`, `VALID_CATEGORIES`) junto do dominio.

### [LOW] Logging e notificacoes improvisadas com `print()`
File: controllers.py:8-11, controllers.py:179-182, controllers.py:208-210, controllers.py:247-250, app.py:56-56
Pattern: Unstructured Logging / Sensitive Logs
Description: `print()` para logs, erros e notificacoes simuladas de email/SMS/push, incluindo email do usuario em tentativas de login.
Evidence: `print("Login falhou: " + email)`; `print("ENVIANDO SMS: ...")`.
Impact: observabilidade ruim e dado pessoal no stdout. Mantido em LOW (o catalogo eleva para HIGH com dado sensivel) porque o log contem apenas email, sem senha, token ou dado financeiro.
Recommendation: usar `current_app.logger` sem dados pessoais e isolar notificacoes em servico.

### [LOW] Contrato de resposta inconsistente
File: controllers.py:18-20, controllers.py:68-70, controllers.py:140-142, app.py:63-64
Pattern: Inconsistent API Contract
Description: erros as vezes trazem `"sucesso": False` e as vezes nao; o mesmo tipo de erro (404) muda de formato entre dominios.
Evidence: `{"erro": "Produto nao encontrado", "sucesso": False}` em `buscar_produto()` versus `{"erro": "Produto nao encontrado"}` em `atualizar_produto()` e `{"erro": "Usuario nao encontrado"}` em `buscar_usuario()`.
Impact: clientes precisam tratar formatos diferentes para o mesmo erro.
Recommendation: padronizar `{"erro": ..., "sucesso": false}` via error handler central (playbook, padrao 11).

## Deprecated APIs
- Nenhuma API deprecated identificada: Flask 3.1.1 e flask-cors 5.0.1 sao usados apenas com APIs correntes (`add_url_rule`, `route`, `jsonify`, `request.get_json`), e o modulo `sqlite3` e usado sem chamadas obsoletas.

## Refactoring Priorities
1. Fechar exposicoes criticas: `/admin/query`, `/admin/reset-db`, SQL injection, senhas em texto puro e segredos hardcoded.
2. Autenticacao + autorizacao centralizadas (padrao 13) cobrindo todas as rotas do finding HIGH de controle de acesso.
3. Desmontar o God Module em MVC (config, models, controllers, routes, middlewares, services), eliminando acesso a dados na camada HTTP e a conexao global; depois corrigir integridade, N+1, error handling, validacao, constantes e contrato.

================================
Total: 16 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
