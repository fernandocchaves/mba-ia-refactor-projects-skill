# PHASE 2: ARCHITECTURE AUDIT REPORT

Project: code-smells-project  
Stack: Python + Flask  
Files: 4 analyzed | ~780 lines of code

## Summary

CRITICAL: 4 | HIGH: 2 | MEDIUM: 2 | LOW: 2

## Architecture Snapshot

- Domain: E-commerce API (produtos, usuarios, pedidos)
- Persistence: SQLite com `sqlite3` e SQL manual
- Current architecture: Monolitica em 4 arquivos, sem separacao clara de camadas
- Main hotspots: `app.py`, `controllers.py`, `models.py`, `database.py`

## Findings

### [CRITICAL] Execucao arbitraria de SQL sem autenticacao
File: `app.py:59-78`
Pattern: Injection Risk / Unsafe Query Construction
Description: o endpoint `/admin/query` recebe SQL do corpo da requisicao e executa diretamente no banco.
Evidence: `cursor.execute(query)` usa entrada do cliente sem allowlist, parametrizacao ou autenticacao.
Impact: permite leitura, alteracao e destruicao completa dos dados por qualquer cliente HTTP.
Recommendation: remover o endpoint de producao ou restringi-lo com autenticacao forte, autorizacao e comandos permitidos.

### [CRITICAL] Reset destrutivo do banco exposto publicamente
File: `app.py:47-57`
Pattern: Missing Authentication / Authorization
Description: o endpoint `/admin/reset-db` apaga todas as tabelas de negocio sem qualquer protecao.
Evidence: a rota executa `DELETE FROM itens_pedido`, `pedidos`, `produtos` e `usuarios`.
Impact: uma unica chamada apaga toda a base da aplicacao.
Recommendation: remover fora de ambiente local ou proteger com autenticacao e perfil administrativo.

### [CRITICAL] SQL injection espalhado na camada de dados
File: `models.py:43-68`, `models.py:105-110`, `models.py:285-299`
Pattern: Injection Risk / Unsafe Query Construction
Description: diversas queries sao montadas por concatenacao de strings com dados vindos da requisicao.
Evidence: inserts, updates, deletes, login e busca textual usam interpolacao manual em SQL.
Impact: invasor pode burlar login, vazar dados e corromper registros.
Recommendation: migrar todas as queries para parametros posicionais e encapsular acesso a dados em modelos/repositorios.

### [CRITICAL] Senhas em texto puro e exposicao de credenciais na API
File: `database.py:27-34`, `database.py:75-82`, `models.py:72-103`
Pattern: Weak Password Storage
Description: o schema armazena `senha` sem hash, os seeds usam credenciais fracas e os endpoints retornam o campo de senha.
Evidence: `usuarios.senha` e serializers incluem `senha` em listagem e busca.
Impact: comprometimento imediato de contas e vazamento direto de credenciais.
Recommendation: usar hash forte com `werkzeug.security` ou equivalente e nunca serializar senha na resposta.

### [HIGH] Segredos hardcoded, debug habilitado e vazamento de configuracao sensivel
File: `app.py:6-9`, `app.py:80-88`, `controllers.py:264-290`
Pattern: Hardcoded Secrets / Sensitive Configuration
Description: a aplicacao define `SECRET_KEY` no codigo, sobe com `debug=True` e ainda expoe `secret_key`, `db_path` e `debug` no `/health`.
Evidence: a resposta do healthcheck inclui a chave secreta literal.
Impact: amplia superficie de ataque e expoe detalhes operacionais sensiveis.
Recommendation: extrair configuracao para modulo/config e variaveis de ambiente, reduzindo o `/health` ao minimo necessario.

### [HIGH] Rotas sensiveis sem controle de acesso
File: `app.py:18-30`
Pattern: Missing Authentication / Authorization
Description: listagem de usuarios, pedidos, relatorios e alteracao de status estao expostos sem autenticacao ou autorizacao.
Evidence: o roteamento registra operacoes administrativas e sensiveis diretamente, sem middleware, guard ou checagem de perfil.
Impact: qualquer cliente pode consultar dados sensiveis e alterar o estado do sistema.
Recommendation: introduzir autenticacao, autorizacao por papel e protecao centralizada nas rotas.

### [MEDIUM] Integridade referencial fraca no fluxo de pedidos
File: `controllers.py:188-206`, `database.py:36-53`
Pattern: Duplicated Validation / Rule Drift
Description: o controller aceita `usuario_id` sem validar existencia do usuario, e as tabelas de pedidos nao possuem foreign keys.
Evidence: `criar_pedido()` valida itens, mas nao a existencia do usuario; o schema de `pedidos` e `itens_pedido` nao define constraints.
Impact: permite registros orfaos e inconsistencias funcionais em listagens e relatorios.
Recommendation: validar usuario antes da criacao do pedido e adicionar chaves estrangeiras ou camada de persistencia mais segura.

### [MEDIUM] N+1 queries na listagem de pedidos
File: `models.py:171-201`, `models.py:203-233`
Pattern: N+1 Query / Inefficient Data Fetching
Description: cada pedido gera consultas extras para itens e, para cada item, novas consultas para produto.
Evidence: a implementacao abre `cursor2` e `cursor3` dentro de loops para enriquecer a resposta.
Impact: desempenho degrada rapidamente com o crescimento do volume de pedidos.
Recommendation: consolidar consultas com joins ou agregacao por lote antes da serializacao.

### [LOW] Validacoes duplicadas nos fluxos de produto
File: `controllers.py:24-62`, `controllers.py:64-96`
Pattern: Duplicated Validation / Rule Drift
Description: create e update repetem a maior parte das mesmas regras e mensagens de validacao.
Evidence: checagens de `nome`, `preco`, `estoque` e categoria aparecem quase copiadas entre os dois handlers.
Impact: aumenta custo de manutencao e favorece divergencia entre fluxos equivalentes.
Recommendation: extrair validacao para funcao reutilizavel, schema ou camada de controller/service.

### [LOW] Logging e notificacoes improvisadas com `print()`
File: `controllers.py:7-12`, `controllers.py:208-210`, `controllers.py:247-250`
Pattern: Unstructured Logging / Sensitive Logs
Description: a aplicacao usa `print()` para logs, erros e notificacoes simuladas de email/SMS/push.
Evidence: logs operacionais e side effects de notificacao estao misturados ao fluxo HTTP.
Impact: piora observabilidade, dificulta testes e mantem responsabilidades acopladas.
Recommendation: centralizar logging estruturado e mover notificacoes para servicos dedicados.

## Deprecated APIs

- Nenhuma API explicitamente deprecated foi identificada com evidencia suficiente nesta codebase durante a auditoria estatica.

## Refactoring Priorities

1. Isolar e remover exposicoes criticas: `/admin/query`, `/admin/reset-db`, segredos hardcoded e senhas inseguras.
2. Separar responsabilidades em MVC: rotas, controllers, models/repositorios, config e error handling.
3. Corrigir integridade e performance: validacao de usuario, constraints de dados e reducao de N+1.

================================
Total: 10 findings
================================
