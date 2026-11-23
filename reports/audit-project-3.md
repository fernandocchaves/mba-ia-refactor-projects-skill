================================
PHASE 2: ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python 3 + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLite)
Files:   17 analyzed | ~1164 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 7 | LOW: 4

## Architecture Snapshot
- Domain: API de gerenciamento de tarefas (Task Manager) com usuarios, tasks, categorias e relatorios de produtividade
- Persistence: SQLite (`sqlite:///tasks.db`) via ORM Flask-SQLAlchemy; tabelas `users`, `tasks`, `categories`; schema criado por `db.create_all()` no boot
- Current architecture: Parcialmente organizada / pseudo-MVC: existem pastas `models/`, `routes/`, `services/` e `utils/`, mas as rotas concentram validacao, regra de negocio, acesso a dados e serializacao; `services/` e `utils/` quase nao sao usados
- Main hotspots: `routes/task_routes.py` (299 linhas), `routes/report_routes.py` (223 linhas, mistura relatorios e CRUD de categorias), `routes/user_routes.py` (211 linhas), `models/user.py`, `app.py`, `services/notification_service.py`, `utils/helpers.py`
- Cobertura arquitetural obrigatoria (catalogo itens 1, 2, 3 e 9): todos avaliados e registrados abaixo (God Module, Business Logic in Routes, Data Access from HTTP Layer, Global Mutable State)

## Findings

### [CRITICAL] Nenhuma rota exige autenticacao e o login emite token falso
File: routes/user_routes.py:185-211
Pattern: Missing Authentication / Authorization
Description: Nao existe middleware, decorator ou checagem de credencial em nenhum blueprint. O `/login` valida a senha mas devolve um token fake que nunca e verificado, e `POST /users` aceita `role` vindo do payload, permitindo auto-cadastro como `admin`. Rotas afetadas (todas publicas):
  - routes/task_routes.py:11 `GET /tasks`
  - routes/task_routes.py:65 `GET /tasks/<id>`
  - routes/task_routes.py:85 `POST /tasks`
  - routes/task_routes.py:156 `PUT /tasks/<id>`
  - routes/task_routes.py:225 `DELETE /tasks/<id>`
  - routes/task_routes.py:240 `GET /tasks/search`
  - routes/task_routes.py:273 `GET /tasks/stats`
  - routes/user_routes.py:10 `GET /users` (lista dados pessoais de todos os usuarios)
  - routes/user_routes.py:27 `GET /users/<id>`
  - routes/user_routes.py:42 `POST /users` (role arbitrario em routes/user_routes.py:52 e 71-72)
  - routes/user_routes.py:92 `PUT /users/<id>` (qualquer cliente altera `role`/`active` de qualquer usuario, linhas 119-125)
  - routes/user_routes.py:134 `DELETE /users/<id>` (exclusao em cascata das tasks do usuario)
  - routes/user_routes.py:153 `GET /users/<id>/tasks`
  - routes/user_routes.py:185 `POST /login` (token fake na linha 210)
  - routes/report_routes.py:12 `GET /reports/summary`
  - routes/report_routes.py:103 `GET /reports/user/<id>`
  - routes/report_routes.py:157 `GET /categories`
  - routes/report_routes.py:167 `POST /categories`
  - routes/report_routes.py:190 `PUT /categories/<id>`
  - routes/report_routes.py:211 `DELETE /categories/<id>`
  - registro dos blueprints sem guard: app.py:18-20
Evidence: `'token': 'fake-jwt-token-' + str(user.id)` (routes/user_routes.py:210); `role = data.get('role', 'user')` seguido de `user.role = role` (routes/user_routes.py:52, 78); nenhum `before_request` ou decorator de auth em app.py.
Impact: Qualquer cliente anonimo le, altera e apaga usuarios, tasks e categorias, consulta relatorios com e-mails e se promove a `admin`. O "token" e previsivel e nao tem assinatura.
Recommendation: Aplicar o padrao 13 do playbook: emitir token assinado com expiracao no login, middleware centralizado deny-by-default (401 sem credencial, 403 por papel), matriz rota -> politica cobrindo todas as rotas acima; `POST /users` publico deve forcar `role='user'` (somente admin define papel); `PUT /users/<id>` restrito ao proprio usuario ou admin, e `role`/`active` somente por admin.

### [CRITICAL] Senhas com MD5 sem salt e hash devolvido pela API
File: models/user.py:16-32
Pattern: Weak Password Storage
Description: `set_password()`/`check_password()` usam `hashlib.md5` sem salt e `to_dict()` serializa o campo `password`. O hash vaza em `GET /users/<id>` (routes/user_routes.py:33), `POST /users` (routes/user_routes.py:85), `PUT /users/<id>` (routes/user_routes.py:129) e na resposta do login (routes/user_routes.py:209). A politica aceita senhas com 4 caracteres (routes/user_routes.py:64, 115) e o seed grava senhas triviais (`1234`, `abcd`, `pass` em seed.py:19, 26, 33).
Evidence: `self.password = hashlib.md5(pwd.encode()).hexdigest()` (models/user.py:29); `'password': self.password` (models/user.py:21).
Impact: MD5 sem salt e quebrado por rainbow tables em segundos; como o hash e exposto pela propria API, qualquer cliente obtem a credencial efetiva dos usuarios, inclusive do admin.
Recommendation: Usar `werkzeug.security.generate_password_hash`/`check_password_hash` (pbkdf2/scrypt), remover `password` de qualquer serializacao, elevar o tamanho minimo de senha e re-hash das senhas legadas no proximo login.

### [CRITICAL] Segredos e credenciais hardcoded no codigo
File: app.py:11-13
Pattern: Hardcoded Secrets / Sensitive Configuration
Description: `SECRET_KEY` e a URI do banco estao fixos em app.py, e o servico de notificacao embute host, usuario e senha SMTP (services/notification_service.py:7-10).
Evidence: `app.config['SECRET_KEY'] = 'super-secret-key-123'` (app.py:13); `self.email_user = 'taskmanager@gmail.com'` e `self.email_password = 'senha123'` (services/notification_service.py:9-10).
Impact: Segredos versionados ficam acessiveis a qualquer pessoa com acesso ao repositorio; a SECRET_KEY conhecida permite forjar qualquer assinatura futura e a senha SMTP permite abusar da conta de e-mail.
Recommendation: Criar modulo `config/settings.py` lendo `SECRET_KEY`, `DATABASE_URL` e `SMTP_*` de variaveis de ambiente, sem valores sensiveis padrao; rotacionar as credenciais expostas.

### [CRITICAL] Servidor em modo debug exposto em 0.0.0.0 e CORS irrestrito
File: app.py:15-34
Pattern: Hardcoded Secrets / Sensitive Configuration
Description: A aplicacao sobe com `debug=True` escutando em todas as interfaces e habilita CORS para qualquer origem, ambos fixos no codigo.
Evidence: `app.run(debug=True, host='0.0.0.0', port=5000)` (app.py:34); `CORS(app)` sem lista de origens (app.py:15).
Impact: O debugger interativo do Werkzeug permite execucao remota de codigo para quem alcancar a porta em caso de excecao; CORS aberto deixa qualquer site consumir a API a partir do navegador da vitima.
Recommendation: Ler `DEBUG`, `HOST` e `PORT` de configuracao com padrao seguro (`debug` desligado, `127.0.0.1`) e restringir CORS a origens configuradas (`CORS(app, origins=settings.CORS_ORIGINS)`).

### [HIGH] Regra de negocio implementada dentro das rotas
File: routes/task_routes.py:85-223
Pattern: Business Logic in Routes / Controllers
Description: Os handlers fazem validacao de dominio, montagem de entidades, calculo de atraso, estatisticas e exclusao em cascata diretamente na borda HTTP. Outros pontos: calculo de overdue e serializacao manual em routes/task_routes.py:11-63; estatisticas em routes/task_routes.py:273-299; validacao e criacao de usuario em routes/user_routes.py:42-90; cascata manual de exclusao em routes/user_routes.py:134-151; agregacoes do relatorio geral e por usuario em routes/report_routes.py:12-101 e 103-155.
Evidence: `create_task()` valida titulo, status, prioridade, existencia de usuario/categoria, faz parse de data e normaliza tags (routes/task_routes.py:92-144) antes de persistir; `summary_report()` executa 13 contagens e dois loops de agregacao (routes/report_routes.py:15-68).
Impact: A regra fica duplicada e acoplada ao Flask, nao pode ser reutilizada nem testada isoladamente e qualquer mudanca exige editar varios handlers.
Recommendation: Criar controllers por dominio (`task_controller`, `user_controller`, `report_controller`, `category_controller`) que orquestram os casos de uso; rotas apenas fazem binding de entrada, chamam o controller e serializam a resposta.

### [HIGH] Acesso a dados direto na camada HTTP
File: routes/task_routes.py:14-281
Pattern: Data Access from HTTP Layer
Description: Todos os handlers executam `Model.query` e `db.session` diretamente. Ocorrencias: routes/task_routes.py:14, 42, 51, 67, 117, 122, 147-148, 152, 158, 188, 195, 218, 222, 227, 232-233, 237, 247-266, 275-281; routes/user_routes.py:12, 29, 35, 67, 81-82, 88, 94, 109, 128, 131, 136, 140-146, 150, 155, 159, 197; routes/report_routes.py:15-30, 46-56, 105, 109, 159, 163, 183-184, 187, 192, 205, 208, 213, 218-219, 222.
Evidence: `tasks = Task.query.all()` e `user = User.query.get(t.user_id)` dentro de `get_tasks()`; `db.session.add(task); db.session.commit()` em `create_task()` (routes/task_routes.py:147-148).
Impact: Rotas ficam acopladas ao ORM e ao ciclo de transacao, impedindo trocar persistencia, centralizar commit/rollback e testar a borda HTTP sem banco.
Recommendation: Mover consultas e transacoes para models/controllers (ou repositorios), deixando as rotas sem nenhuma referencia a `db` ou `Model.query`.

### [HIGH] Modulos de rota acumulam multiplos dominios e responsabilidades
File: routes/report_routes.py:1-223
Pattern: God Class / God Module
Description: `report_routes.py` hospeda no blueprint `reports` tanto relatorios (linhas 12-155) quanto todo o CRUD de categorias (linhas 157-223), alem de agregacao, persistencia e serializacao. `routes/task_routes.py:1-299` concentra validacao, persistencia, serializacao, regra de overdue e estatisticas de tasks no mesmo arquivo.
Evidence: `@report_bp.route('/categories', methods=['POST'])` (routes/report_routes.py:167) ao lado de `@report_bp.route('/reports/summary')` (routes/report_routes.py:12); 8 imports nao coesos em routes/task_routes.py:1-7.
Impact: Severidade reduzida de CRITICAL (padrao do catalogo) para HIGH porque nenhum dos modulos mistura bootstrap e configuracao e o maior tem 299 linhas; ainda assim, a falta de coesao dificulta localizar regras, gera conflitos de manutencao e esconde o dominio de categorias dentro de relatorios.
Recommendation: Separar `category_routes.py` + `category_controller.py`, manter `report_routes.py` apenas com relatorios e quebrar task_routes em rota fina + controller + regras no model.

### [MEDIUM] N+1 queries e listagens sem paginacao
File: routes/task_routes.py:14-59
Pattern: N+1 Query / Inefficient Data Fetching
Description: A listagem de tasks carrega todas as linhas e, para cada task, executa `User.query.get()` e `Category.query.get()`. O mesmo padrao aparece em routes/user_routes.py:12-22 (`len(u.tasks)` dispara lazy load por usuario), routes/report_routes.py:53-68 (query de tasks por usuario) e routes/report_routes.py:159-164 (count por categoria). Nenhuma listagem tem paginacao ou limite.
Evidence: `user = User.query.get(t.user_id)` (routes/task_routes.py:42) e `cat = Category.query.get(t.category_id)` (routes/task_routes.py:51) dentro do `for t in tasks`.
Impact: Com N tasks sao 1 + 2N queries; o tempo de resposta e o consumo de memoria crescem linearmente com a base.
Recommendation: Usar `joinedload`/`selectinload` nos relacionamentos `Task.user`/`Task.category`, agregacoes com `GROUP BY` e paginacao (`page`/`per_page`) nas listagens.

### [MEDIUM] Estado mutavel em memoria no servico de notificacoes
File: services/notification_service.py:4-48
Pattern: Global Mutable State
Description: `NotificationService` guarda o historico de notificacoes numa lista em memoria (`self.notifications`) que so cresce e e consultada por `get_notifications()`; o servico tambem acopla credenciais e transporte SMTP.
Evidence: `self.notifications = []` (services/notification_service.py:6) e `self.notifications.append({...})` (services/notification_service.py:31-36).
Impact: Severidade reduzida de HIGH (padrao do catalogo) para MEDIUM porque no codigo legado a classe nao e instanciada em nenhum ponto (nao ha compartilhamento entre requisicoes hoje). Se for instanciada como singleton de modulo, vira estado global nao thread-safe, perdido a cada restart, divergente entre workers e com crescimento de memoria ilimitado.
Recommendation: Persistir notificacoes no banco (ou remover o historico em memoria), instanciar o servico por requisicao/injecao e receber configuracao SMTP do modulo de config.

### [MEDIUM] Criacao de schema executada no import da aplicacao
File: app.py:30-31
Pattern: Runtime Schema Management (fora do catalogo; severidade MEDIUM pela escala de severidade)
Description: `db.create_all()` roda em nivel de modulo sempre que `app.py` e importado, inclusive pelo seed (seed.py:2), que em seguida apaga todos os dados sem confirmacao (seed.py:11-14).
Evidence: `with app.app_context(): db.create_all()` (app.py:30-31).
Impact: Mistura bootstrap com migracao, nao evolui schema existente (colunas novas nunca sao criadas), torna o import com efeito colateral e dificulta testes e deploy previsivel.
Recommendation: Usar application factory (`create_app()`), mover a criacao de schema para comando explicito (`init_db`/seed) ou Flask-Migrate/Alembic.

### [MEDIUM] Validacoes e regra de overdue duplicadas em varias camadas
File: routes/task_routes.py:30-39
Pattern: Duplicated Validation / Rule Drift
Description: A regra de atraso (due_date < agora e status fora de done/cancelled) esta copiada em routes/task_routes.py:30-39, 71-80, 283-287; routes/user_routes.py:171-180; routes/report_routes.py:33-43, 132-135; models/task.py:50-60. Validacao de titulo/status/prioridade aparece em routes/task_routes.py:96-114 e 166-184, models/task.py:38-48 e utils/helpers.py:57-108. Regex de e-mail em routes/user_routes.py:61, 106 e utils/helpers.py:21; lista de roles em routes/user_routes.py:71, 120 e utils/helpers.py:111.
Evidence: `if t.status != 'done' and t.status != 'cancelled':` repetido em 6 locais; `Task.is_overdue()` existe mas nunca e chamado.
Impact: Correcao em um ponto nao se propaga aos demais; create e update ja divergem (update aceita `len(None)` e mensagens diferentes de helpers), gerando comportamento inconsistente.
Recommendation: Centralizar regras no model (`Task.is_overdue()`, constantes de dominio) e um unico validador de payload reutilizado por create/update.

### [MEDIUM] Captura generica de excecoes sem log nem classificacao
File: routes/task_routes.py:62-63
Pattern: Broad Exception Handling
Description: Uso de `except:` nu e `except Exception` com retorno 500 generico ou `print`. Ocorrencias: routes/task_routes.py:62, 137, 151-154, 204, 221-223, 236; routes/user_routes.py:87-90, 130, 149; routes/report_routes.py:186, 207, 221; utils/helpers.py:46, 49, 88; services/notification_service.py:23-25.
Evidence: `except:\n    return jsonify({'error': 'Erro interno'}), 500` (routes/task_routes.py:62-63).
Impact: Erros reais (inclusive `KeyboardInterrupt`/`SystemExit` no `except:` nu) sao engolidos sem stack trace, dificultando diagnostico e mascarando bugs de dados.
Recommendation: Error handler centralizado (`@app.errorhandler`) com excecao de dominio (`AppError`) e log estruturado; capturar apenas excecoes especificas (`ValueError`, `SQLAlchemyError`).

### [MEDIUM] Entrada nao validada causa erros 500
File: routes/task_routes.py:240-264
Pattern: Missing Input Validation (escala MEDIUM: "validacao ausente")
Description: Parametros e payloads sao usados sem checagem de tipo: `int(priority)`/`int(user_id)` na busca (routes/task_routes.py:261, 264); comparacao `priority < 1` com string (routes/task_routes.py:113, 182); `len(data['title'])` sem checar tipo (routes/task_routes.py:167); `request.get_json()` sem checagem de `None` em `update_category` (routes/report_routes.py:196-197); `re.match` sobre e-mail nao string (routes/user_routes.py:106); `active` aceito sem validar booleano (routes/user_routes.py:124-125); cor nao validada (routes/report_routes.py:180, 202) apesar de existir `is_valid_color` em utils/helpers.py:52.
Evidence: `GET /tasks/search?priority=abc` levanta `ValueError` nao tratado -> 500.
Impact: Entrada invalida do cliente vira erro interno, polui logs e permite gravar dados inconsistentes.
Recommendation: Validar e converter tipos na camada de entrada (schema/validador unico), retornando 400 com mensagem padronizada.

### [MEDIUM] Uso de APIs deprecated (SQLAlchemy e datetime)
File: routes/task_routes.py:42-51
Pattern: Deprecated API Usage
Description: O projeto usa `Query.get()` (legado no SQLAlchemy 2.x) em 16 pontos e `datetime.utcnow()` (deprecated desde Python 3.12) em 22 linhas (23 ocorrencias), alem da interface legada `Model.query`. Lista completa na secao Deprecated APIs.
Evidence: `User.query.get(t.user_id)` (routes/task_routes.py:42); `default=datetime.utcnow` (models/task.py:15-16).
Impact: Gera `LegacyAPIWarning`/`DeprecationWarning` em runtime e quebra em versoes futuras; `utcnow()` produz datetimes naive, fonte de erros de fuso.
Recommendation: Trocar por `db.session.get(Model, id)` e `datetime.now(timezone.utc)` (com colunas `DateTime(timezone=True)` ou normalizacao consistente).

### [LOW] Logging improvisado com print
File: routes/task_routes.py:149-153
Pattern: Unstructured Logging / Sensitive Logs
Description: Eventos e erros sao registrados com `print`: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24; utils/helpers.py:39-41.
Evidence: `print(f"Erro ao criar task: {str(e)}")` (routes/task_routes.py:153); `print(f"Email enviado para {to}")` (services/notification_service.py:21).
Impact: Sem nivel, timestamp padronizado ou correlacao; mensagens podem incluir e-mail de usuarios (dado pessoal, nao credencial, por isso mantido em LOW).
Recommendation: Usar `app.logger`/`logging` com niveis e sem dados pessoais desnecessarios.

### [LOW] Imports nao usados, codigo morto e dependencias sem uso
File: utils/helpers.py:1-116
Pattern: Dead Code / Unused Imports / Utility Dump
Description: Imports sem uso em app.py:7 (`os`, `sys`, `json`), routes/task_routes.py:7 (`json`, `os`, `sys`, `time`), routes/user_routes.py:6 (`hashlib`, `json`), routes/report_routes.py:7-8 (`format_date`, `calculate_percentage`, `json`), models/task.py:3 (`json`), utils/helpers.py:3-7 (`os`, `json`, `sys`, `math`, `hashlib`). Funcoes e constantes nunca chamadas: todo `utils/helpers.py` (9-116), `Task.validate_status`/`validate_priority`/`is_overdue` (models/task.py:38-60), `User.is_admin` (models/user.py:34-38), `NotificationService` inteiro (services/notification_service.py:4-48). Dependencias sem uso: `marshmallow`, `requests`, `python-dotenv` (requirements.txt:4-6).
Evidence: `from utils.helpers import format_date, calculate_percentage` (routes/report_routes.py:7) sem nenhuma chamada no arquivo.
Impact: Ruido cognitivo, superficie de dependencias maior e falsa impressao de que regras centralizadas estao em uso.
Recommendation: Remover imports e dependencias mortas e integrar (ou apagar) helpers e metodos de model de fato necessarios.

### [LOW] Numeros magicos e regras de dominio como literais
File: routes/task_routes.py:96-114
Pattern: Magic Numbers / Hardcoded Business Rules
Description: Limites e listas de dominio aparecem como literais soltos: tamanho de titulo 3/200 (routes/task_routes.py:96-99, 167-169), prioridade 1-5 e padrao 3 (routes/task_routes.py:104, 113, 182), lista de status (routes/task_routes.py:110, 177), roles (routes/user_routes.py:71, 120), senha minima 4 (routes/user_routes.py:64, 115), cor `#000000` (routes/report_routes.py:180), "alta prioridade" `priority <= 2` (routes/report_routes.py:129), janela de 7 dias (routes/report_routes.py:45), mapa prioridade -> rotulo (routes/report_routes.py:24-28, 84-88). As constantes de utils/helpers.py:110-116 existem mas nao sao usadas.
Evidence: `if status not in ['pending', 'in_progress', 'done', 'cancelled']:` (routes/task_routes.py:110).
Impact: Mudar uma regra exige procurar literais espalhados; alto risco de drift.
Recommendation: Extrair para constantes nomeadas no dominio/config (playbook, padrao 7) e referenciar em todos os pontos.

### [LOW] Contrato de API inconsistente entre endpoints
File: routes/task_routes.py:240-271
Pattern: Inconsistent API Contract
Description: `GET /tasks` retorna `overdue`, `user_name` e `category_name` (routes/task_routes.py:30-57), mas `GET /tasks/search` (linhas 268-269), `POST`/`PUT /tasks` (linhas 150, 220) devolvem apenas `to_dict()` sem esses campos; `GET /users/<id>/tasks` usa um subconjunto proprio (routes/user_routes.py:162-169); `GET /users` omite `password` mas `GET /users/<id>` inclui (routes/user_routes.py:15-22 vs 33); `/health` e `/` retornam dict cru enquanto o resto usa `jsonify` (app.py:22-28); POST/PUT aceitam so `YYYY-MM-DD` (routes/task_routes.py:136, 203) enquanto `parse_date` aceita `DD/MM/YYYY`; datas serializadas com `str()` em vez de ISO 8601.
Evidence: mensagens de erro divergentes para a mesma regra (`Titulo muito curto` vs `Titulo deve ter entre 3 e 200 caracteres`).
Impact: Clientes precisam tratar formatos diferentes para o mesmo recurso, aumentando bugs de integracao.
Recommendation: Um serializador unico por recurso, formato de erro padrao (`{"error", "success"}`) e datas em ISO 8601.

## Deprecated APIs
- API: `Query.get()` (SQLAlchemy / Flask-SQLAlchemy `Model.query.get(id)`)
  File: routes/task_routes.py:42, routes/task_routes.py:51, routes/task_routes.py:67, routes/task_routes.py:117, routes/task_routes.py:122, routes/task_routes.py:158, routes/task_routes.py:188, routes/task_routes.py:195, routes/task_routes.py:227, routes/user_routes.py:29, routes/user_routes.py:94, routes/user_routes.py:136, routes/user_routes.py:155, routes/report_routes.py:105, routes/report_routes.py:192, routes/report_routes.py:213
  Reason: Marcado como legado no SQLAlchemy 2.0 (emite `LegacyAPIWarning`); o metodo foi movido para a Session.
  Modern alternative: `db.session.get(Model, id)`.
- API: `datetime.utcnow()` (inclusive como `default=`/`onupdate=` de coluna)
  File: models/task.py:15, models/task.py:16 (default e onupdate), models/task.py:52, models/user.py:14, models/category.py:11, routes/task_routes.py:31, routes/task_routes.py:72, routes/task_routes.py:215, routes/task_routes.py:285, routes/user_routes.py:172, routes/report_routes.py:35, routes/report_routes.py:42, routes/report_routes.py:45, routes/report_routes.py:71, routes/report_routes.py:133, utils/helpers.py:38, services/notification_service.py:35, seed.py:66, seed.py:67, seed.py:69, seed.py:70, seed.py:74
  Reason: Deprecated desde Python 3.12 (`DeprecationWarning`, remocao agendada); retorna datetime naive que aparenta ser local.
  Modern alternative: `datetime.now(timezone.utc)` (no default de coluna: `default=lambda: datetime.now(timezone.utc)`), mantendo comparacoes entre datetimes do mesmo tipo (aware ou naive normalizado).
- API: Interface legada `Model.query` do Flask-SQLAlchemy
  File: routes/task_routes.py:14, routes/task_routes.py:247, routes/task_routes.py:275-281, routes/user_routes.py:12, routes/user_routes.py:35, routes/user_routes.py:67, routes/user_routes.py:197, routes/report_routes.py:15-30, routes/report_routes.py:159, seed.py:11-13, seed.py:94-96
  Reason: Flask-SQLAlchemy 3.x documenta `Model.query` como interface legada baseada em `Query` (estilo 1.x); o estilo 2.0 e `select()` executado pela session.
  Modern alternative: `db.session.execute(db.select(Model).filter_by(...)).scalars()` / `db.session.scalar(db.select(db.func.count()).select_from(Model))`.
- API: `flask-cors==4.0.0` e `requests==2.31.0` (versoes desatualizadas com vulnerabilidades conhecidas)
  File: requirements.txt:3, requirements.txt:5
  Reason: flask-cors 4.0.0 tem CVEs corrigidos em versoes posteriores (ex.: CVE-2024-1681, corrigido em 4.0.1); requests 2.31.0 tem CVE-2024-35195 (corrigido em 2.32.0).
  Modern alternative: Atualizar `flask-cors` para a versao estavel atual (>= 6.0) e remover `requests` (nao e usado) ou atualizar para >= 2.32.4.

## Refactoring Priorities
1. Seguranca: autenticacao real com token assinado e middleware deny-by-default cobrindo todas as 20 rotas listadas (incluindo bloqueio de escalada de `role` em `POST/PUT /users`), hash forte de senha sem expor hash, segredos e flags de execucao (`debug`, host, CORS) vindos de configuracao.
2. Arquitetura MVC: rotas finas, controllers por dominio (separando categorias de relatorios), acesso a dados fora da borda HTTP, application factory sem `create_all()` no import, servico de notificacao sem estado em memoria.
3. Qualidade e desempenho: eliminar N+1 e paginar listagens, centralizar validacao/regra de overdue e constantes, error handler unico, logging estruturado, substituir APIs deprecated (`db.session.get`, `datetime.now(timezone.utc)`) e limpar codigo/dependencias mortas.

================================
Total: 18 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
