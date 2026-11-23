================================
PHASE 2: ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   Node.js + Express 4 (sqlite3 5, SQL manual)
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 4 | HIGH: 4 | MEDIUM: 5 | LOW: 5

## Architecture Snapshot
- Domain: LMS / e-commerce de cursos com checkout (usuario, matricula, pagamento, auditoria), relatorio financeiro administrativo e remocao de usuarios
- Persistence: SQLite em memoria (`:memory:`) via driver `sqlite3` com API de callbacks; SQL manual dentro dos handlers; schema e seed criados no boot; 5 tabelas (`users`, `courses`, `enrollments`, `payments`, `audit_logs`) sem foreign keys
- Current architecture: Monolitica em poucos arquivos - a classe `AppManager` concentra conexao, schema, seed, rotas HTTP, regras de negocio e SQL; `utils.js` e um utility dump com configuracao, segredos, cache global e "criptografia"
- Main hotspots: `src/AppManager.js` (setupRoutes, checkout e relatorio financeiro), `src/utils.js` (config, globalCache, badCrypto), `src/app.js` (bootstrap)

## Findings

### [CRITICAL] God Class AppManager concentra conexao, schema, seed, rotas, regras e SQL
File: src/AppManager.js:4-139
Pattern: God Class / God Module
Description: Uma unica classe abre a conexao (`constructor`, linhas 5-8), cria o schema e popula seeds (`initDb`, linhas 10-23), registra todas as rotas HTTP e executa regra de checkout, relatorio financeiro e remocao de usuario (`setupRoutes`, linhas 25-138).
Evidence: `this.db = new sqlite3.Database(':memory:')` (7); `CREATE TABLE ...` e `INSERT INTO ...` (12-21); `app.post('/api/checkout', ...)` (28), `app.get('/api/admin/financial-report', ...)` (80), `app.delete('/api/users/:id', ...)` (131), todos com SQL e regra de negocio inline.
Impact: Infraestrutura, dominio e HTTP ficam acoplados num unico modulo; impossivel testar checkout ou relatorio sem subir Express e banco, e qualquer mudanca de rota arrisca a persistencia. Severidade padrao do catalogo (CRITICAL).
Recommendation: Decompor em `config/` (settings), `lib/database` (conexao + schema/seed), `models/` (users, courses, enrollments/payments), `services/` (checkout), `controllers/` e `routes/`, com composicao em `app.js` e boot em `server.js`.

### [CRITICAL] Rotas administrativas, destrutivas e de compra sem autenticacao/autorizacao
File: src/AppManager.js:28-137
Pattern: Missing Authentication / Authorization
Description: Nenhuma rota possui middleware ou checagem de identidade/papel. Rotas afetadas:
- `GET /api/admin/financial-report` - src/AppManager.js:80 (expoe nomes de alunos, valores pagos e receita por curso);
- `DELETE /api/users/:id` - src/AppManager.js:131 (remove qualquer usuario por id);
- `POST /api/checkout` - src/AppManager.js:28 (publica por natureza, mas quando o email ja existe associa matricula e pagamento a conta existente sem verificar senha: `processPaymentAndEnroll(user.id)` em src/AppManager.js:74).
Evidence: `app.get('/api/admin/financial-report', (req, res) => {` e `app.delete('/api/users/:id', (req, res) => {` registrados diretamente, sem guard; no checkout, o ramo `else { processPaymentAndEnroll(user.id); }` ignora `req.body.pwd`.
Impact: Qualquer cliente HTTP le dados financeiros e pessoais, apaga usuarios e cria compras/matriculas em nome de terceiros apenas conhecendo o email. Severidade padrao do catalogo (CRITICAL).
Recommendation: Aplicar o padrao 13 do playbook: middleware centralizado deny-by-default (401 sem credencial, 403 com papel insuficiente) com matriz rota -> politica: admin para `/api/admin/*` e `DELETE /api/users/:id`; `POST /api/checkout` publica, mas exigindo verificacao de senha (ou sessao autenticada) quando o email ja pertence a uma conta.

### [CRITICAL] Segredos e credenciais hardcoded no codigo-fonte
File: src/utils.js:1-7
Pattern: Hardcoded Secrets / Sensitive Configuration
Description: O objeto `config` versiona usuario e senha de banco, chave live do gateway de pagamento e usuario SMTP.
Evidence: `dbUser: "admin_master"`, `dbPass: "senha_super_secreta_prod_123"`, `paymentGatewayKey: "pk_live_1234567890abcdef"`, `smtpUser: "no-reply@fullcycle.com.br"`, `port: 3000`.
Impact: Qualquer pessoa com acesso ao repositorio obtem credenciais de producao; rotacao exige deploy de codigo. Severidade padrao do catalogo (CRITICAL).
Recommendation: Mover para `config/settings.js` lendo `process.env` (com `.env.example` sem valores reais), sem defaults secretos; remover chaves nao utilizadas.

### [CRITICAL] Armazenamento de senha com pseudo-hash reversivel, senha padrao e seed em texto puro
File: src/utils.js:17-23
Pattern: Weak Password Storage
Description: `badCrypto()` repete os 2 primeiros caracteres do base64 da senha e trunca em 10 caracteres - nao e hash, e uma codificacao deterministica sem salt com colisoes triviais. O checkout usa senha padrao quando `pwd` nao e enviado e o seed grava senha em texto puro.
Evidence: `hash += Buffer.from(pwd).toString('base64').substring(0, 2)` (src/utils.js:20) e `return hash.substring(0, 10)` (22); `let hash = badCrypto(p || "123456")` (src/AppManager.js:68); seed `VALUES ('Leonan', 'leonan@fullcycle.com.br', '123')` (src/AppManager.js:18).
Impact: Senhas que comecam com o mesmo prefixo geram o mesmo "hash"; contas criadas sem senha compartilham a senha `123456`; vazamento do banco equivale a vazamento das credenciais. Severidade padrao do catalogo (CRITICAL).
Recommendation: Usar `crypto.scrypt`/`bcrypt`/`argon2` com salt aleatorio; exigir senha com tamanho minimo (rejeitar ausencia em vez de usar default); seed sem senha utilizavel.

### [HIGH] Log com numero de cartao e chave do gateway de pagamento
File: src/AppManager.js:45-45
Pattern: Unstructured Logging / Sensitive Logs
Description: O checkout imprime no stdout o numero completo do cartao e a chave live do gateway a cada requisicao.
Evidence: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`);`
Impact: Dados de cartao (PAN) e segredo de pagamento vazam para logs e agregadores, violando PCI-DSS. Catalogo eleva para HIGH quando ha dado sensivel no log.
Recommendation: Remover o log; se necessario, registrar apenas evento estruturado sem PAN (no maximo ultimos 4 digitos) e nunca a chave.

### [HIGH] Regra de negocio de checkout e relatorio implementada nos handlers HTTP
File: src/AppManager.js:28-129
Pattern: Business Logic in Routes / Controllers
Description: Os handlers decidem aprovacao de pagamento, criam usuario, orquestram matricula/pagamento/auditoria/cache e agregam receita por curso, tudo dentro de closures de rota.
Evidence: `let status = cc.startsWith("4") ? "PAID" : "DENIED";` (46); criacao condicional de usuario com hash (66-75); closure `processPaymentAndEnroll` com 4 side effects (43-64); agregacao `courseData.revenue += payment.amount` e montagem de `students` (89-122).
Impact: Regra de pagamento e calculo financeiro nao podem ser reutilizados nem testados sem HTTP; mudancas no contrato quebram o dominio e vice-versa. Severidade padrao do catalogo (HIGH).
Recommendation: Extrair `CheckoutService.execute()` (validacao, decisao de pagamento, criacao de usuario, matricula, pagamento, auditoria) e mover a agregacao do relatorio para model/service; controllers apenas fazem binding e serializacao.

### [HIGH] SQL executado diretamente dentro dos handlers HTTP
File: src/AppManager.js:37-133
Pattern: Data Access from HTTP Layer
Description: Todas as rotas chamam `this.db.get/run/all` com SQL literal dentro do handler.
Evidence: `SELECT * FROM courses WHERE id = ? AND active = 1` (37), `SELECT id FROM users WHERE email = ?` (40), `INSERT INTO enrollments` (50), `INSERT INTO payments` (54), `INSERT INTO audit_logs` (57), `INSERT INTO users` (69), `SELECT * FROM courses` (83), `SELECT * FROM enrollments WHERE course_id = ?` (92), `SELECT name, email FROM users` (104), `SELECT amount, status FROM payments` (106), `DELETE FROM users WHERE id = ?` (133).
Impact: Persistencia espalhada pela camada HTTP impede troca de banco, reuso de queries e testes isolados; `SELECT *` acopla a resposta ao schema. Severidade padrao do catalogo (HIGH).
Recommendation: Criar models (`userModel`, `courseModel`, `enrollmentModel`) com metodos nomeados e colunas explicitas; controllers/services consomem apenas esses metodos.

### [HIGH] Estado global mutavel compartilhado entre requisicoes
File: src/utils.js:9-15
Pattern: Global Mutable State
Description: `globalCache` e `totalRevenue` sao variaveis de modulo mutaveis; o cache cresce sem limite a cada checkout e e exportado; a conexao SQLite e um singleton em memoria sem ciclo de vida (criado no construtor, nunca fechado).
Evidence: `let globalCache = {};` (9), `let totalRevenue = 0;` (10), `globalCache[key] = data;` (14), `module.exports = { ..., globalCache, totalRevenue }` (25); uso em `logAndCache(\`last_checkout_${userId}\`, course.title)` (src/AppManager.js:59); `this.db = new sqlite3.Database(':memory:')` (src/AppManager.js:7).
Impact: Dados de usuarios distintos ficam acumulados em memoria do processo (vazamento de memoria e de informacao entre requisicoes); `totalRevenue` exportado por valor induz a erro (nunca e atualizado); estado impede testes isolados. Severidade padrao do catalogo (HIGH).
Recommendation: Eliminar `totalRevenue`; se o cache for necessario, criar instancia escopada (injetada a partir de `createApp`) com limite/TTL; conexao gerenciada por modulo de banco com abertura/fechamento explicitos.

### [MEDIUM] Checkout sem transacao atomica
File: src/AppManager.js:50-75
Pattern: Missing Transaction Boundary (integridade de dados)
Description: Criacao de usuario, matricula, pagamento e auditoria sao `db.run` independentes; falha intermediaria nao desfaz etapas anteriores.
Evidence: `INSERT INTO users` (69) -> `INSERT INTO enrollments` (50) -> `INSERT INTO payments` (54) -> `INSERT INTO audit_logs` (57); em erro apenas `return res.status(500)` (51, 55, 70), sem rollback.
Impact: Usuarios sem matricula, matriculas sem pagamento e trilha de auditoria incompleta. Padrao nao listado no catalogo; MEDIUM por ser risco de integridade sem exposicao de seguranca direta.
Recommendation: Envolver o caso de uso em `BEGIN/COMMIT/ROLLBACK` dentro do service, serializando transacoes na conexao unica (fila/mutex), ou usar `db.serialize` + transacao explicita.

### [MEDIUM] Relatorio financeiro com N+1 queries
File: src/AppManager.js:89-126
Pattern: N+1 Query / Inefficient Data Fetching
Description: Para cada curso e feita uma query de matriculas e, para cada matricula, duas queries adicionais (usuario e pagamento).
Evidence: `courses.forEach` (89) -> `SELECT * FROM enrollments WHERE course_id = ?` (92) -> `enrollments.forEach` (102) -> `SELECT name, email FROM users WHERE id = ?` (104) -> `SELECT amount, status FROM payments WHERE enrollment_id = ?` (106); contadores manuais `coursesPending`/`enrPending` (86, 93, 117-121).
Impact: 1 + C + 2E consultas por chamada; latencia cresce linearmente com matriculas; ordem dos alunos e nao deterministica. Severidade padrao do catalogo (MEDIUM).
Recommendation: Uma unica query com `LEFT JOIN enrollments/users/payments` agregada no model.

### [MEDIUM] Exclusao de usuario deixa matriculas e pagamentos orfaos
File: src/AppManager.js:131-137
Pattern: Missing Referential Integrity (integridade de dados)
Description: `DELETE FROM users` sem remover dependencias, sem foreign keys no schema (12-16), sem verificar existencia e respondendo sucesso mesmo em erro ou id inexistente.
Evidence: `this.db.run("DELETE FROM users WHERE id = ?", [id], (err) => { res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco."); });`
Impact: Registros orfaos distorcem o relatorio financeiro (alunos `Unknown` com receita contabilizada); cliente nao distingue sucesso de falha. Padrao nao listado no catalogo; MEDIUM por integridade.
Recommendation: Definir FKs com `ON DELETE CASCADE` (e `PRAGMA foreign_keys = ON`) ou remover dependencias em transacao; validar id, retornar 404 quando inexistente.

### [MEDIUM] Erros de banco ignorados ou mascarados
File: src/AppManager.js:37-135
Pattern: Broad Exception Handling
Description: Erros de callback sao descartados ou tratados genericamente: qualquer erro de banco vira 404; erros de auditoria, matriculas, usuarios, pagamentos e delete sao ignorados.
Evidence: `if (err || !course) return res.status(404)` (38); callback de `audit_logs` ignora `err` (57-60); `(err, enrollments) => { let enrPending = enrollments.length;` (92-93) quebra com TypeError se `err`; `err` ignorado em 104, 106 e 133-135; nao ha error handler central nem log estruturado.
Impact: Falhas reais passam despercebidas ou derrubam o processo (excecao em callback assincrono nao e capturada pelo Express). Severidade padrao do catalogo (MEDIUM).
Recommendation: Promisificar o acesso a dados, propagar erros com `next(err)` e um middleware de erro central com classe de erro de dominio (status + mensagem) e log no servidor.

### [MEDIUM] API de callbacks do sqlite3 com aninhamento profundo (callback hell)
File: src/AppManager.js:37-128
Pattern: Deprecated API Usage
Description: O fluxo usa a API de callbacks do `sqlite3` com ate 6 niveis de aninhamento (checkout) e contadores manuais de concorrencia (relatorio), embora Node.js suporte `async/await` nativamente.
Evidence: `db.get` (37) -> `db.get` (40) -> `processPaymentAndEnroll` -> `db.run` (50) -> `self.db.run` (54) -> `self.db.run` (57); mistura de `this`/`self` (26, 52, 54) para contornar escopo de `function`.
Impact: Dificulta tratamento de erro, transacoes e leitura; origem dos bugs de erro ignorado acima. Severidade padrao do catalogo (MEDIUM).
Recommendation: Encapsular `run/get/all/exec` em Promises (ou usar wrapper `sqlite`/`better-sqlite3`) e reescrever os fluxos com `async/await`.

### [LOW] Contrato de entrada com campos abreviados e sem validacao de formato
File: src/AppManager.js:29-35
Pattern: Inconsistent API Contract
Description: O checkout recebe `usr`, `eml`, `pwd`, `c_id`, `card`; valida apenas presenca (nao valida email, id numerico ou cartao) e `pwd` e opcional.
Evidence: `let u = req.body.usr; let e = req.body.eml; let p = req.body.pwd; let cid = req.body.c_id; let cc = req.body.card;` e `if (!u || !e || !cid || !cc) return res.status(400).send("Bad Request");`
Impact: Contrato pouco autoexplicativo e propenso a erro de integracao; variaveis de uma letra reduzem legibilidade. Severidade padrao do catalogo (LOW).
Recommendation: Aceitar nomes descritivos (`name`, `email`, `password`, `courseId`, `cardNumber`) mantendo os legados como alias durante a transicao; validar formato no service.

### [LOW] Respostas HTTP heterogeneas e mensagens informais
File: src/AppManager.js:35-135
Pattern: Inconsistent API Contract
Description: Mistura de `send()` com texto livre e `json()` com chaves diferentes, incluindo mensagem que expoe estado interno do banco.
Evidence: `send("Bad Request")` (35), `send("Curso não encontrado")` (38), `send("Erro DB")` (41, 84), `send("Pagamento recusado")` (48), `json({ msg: "Sucesso", enrollment_id: enrId })` (60), `send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.")` (135).
Impact: Clientes precisam tratar formatos distintos por rota e por status. Severidade padrao do catalogo (LOW).
Recommendation: Envelope padrao (`{ success, message, data }`) para erros e sucesso, emitido por error handler central.

### [LOW] Regras de negocio e limites como literais soltos
File: src/AppManager.js:46-46
Pattern: Magic Numbers / Hardcoded Business Rules
Description: Regra de aprovacao de pagamento, status e defaults aparecem como literais inline e repetidos.
Evidence: `cc.startsWith("4") ? "PAID" : "DENIED"` (46); `'PAID'` repetido (21, 108); senha default `"123456"` (68); `active = 1` (37); `port: 3000` (src/utils.js:6); `for(let i = 0; i < 10000; i++)` (src/utils.js:19).
Impact: Mudanca de regra exige caca a literais; risco de divergencia entre checkout e relatorio. Severidade padrao do catalogo (LOW).
Recommendation: Extrair constantes nomeadas (`PAYMENT_STATUS.PAID/DENIED`, `APPROVED_CARD_PREFIX`, `MIN_PASSWORD_LENGTH`) em modulo de dominio/config.

### [LOW] Codigo morto, imports nao usados e utility dump
File: src/utils.js:1-25
Pattern: Dead Code / Unused Imports / Utility Dump
Description: `utils.js` mistura configuracao, cache, log e "cripto"; varios simbolos nao sao usados.
Evidence: `totalRevenue` importado e nunca usado (src/AppManager.js:2) e nunca atualizado (src/utils.js:10); `globalCache` exportado sem consumidor (25); `dbUser`, `dbPass`, `smtpUser` sem uso (2-5).
Impact: Ruido e falsa impressao de funcionalidade (ex.: receita total). Severidade padrao do catalogo (LOW).
Recommendation: Remover simbolos mortos e dissolver `utils.js` em `config/`, `lib/` e services coesos.

### [LOW] Logging improvisado com console.log
File: src/utils.js:13-13
Pattern: Unstructured Logging / Sensitive Logs
Description: Logs operacionais feitos com `console.log` em texto livre, sem nivel nem contexto.
Evidence: `console.log(\`[LOG] Salvando no cache: ${key}\`)` (src/utils.js:13); `console.log(\`Frankenstein LMS rodando na porta ...\`)` (src/app.js:13).
Impact: Baixa observabilidade e dificil filtrar por severidade. LOW por nao conter dado sensivel (o log sensivel esta registrado separadamente como HIGH).
Recommendation: Centralizar log (logger com niveis) e remover logs de detalhe interno.

## Deprecated APIs
- API: `sqlite3` API de callbacks (`Database#get/run/all`) com aninhamento profundo
  File: src/AppManager.js:37
  Reason: Callbacks aninhados (ate 6 niveis no checkout, 37-63; 4 niveis com contadores manuais no relatorio, 83-128) sao desencorajados desde que o Node.js suporta Promises e `async/await`; o driver nao oferece API de Promise nativa.
  Modern alternative: Wrapper promisificado (`util.promisify` ou classe `DatabaseClient` com `run/get/all/exec` retornando Promise), pacote `sqlite` ou `better-sqlite3`, com fluxos em `async/await`.
- API: `require('sqlite3').verbose()`
  File: src/AppManager.js:1
  Reason: Nao e deprecated, mas habilita stack traces extendidos destinados a debug; avaliado e mantido apenas como observacao.
  Modern alternative: Ativar `verbose()` somente em ambiente de desenvolvimento.
- Express 4 (`express.json()`, `app.listen`) e `Buffer.from` estao em uso suportado; nenhum uso de `new Buffer()`, `body-parser` separado ou outra API formalmente deprecated foi encontrado.

## Refactoring Priorities
1. Seguranca: externalizar segredos (src/utils.js:1-7), remover log de cartao/chave (src/AppManager.js:45), trocar `badCrypto` por scrypt/bcrypt sem senha default (src/utils.js:17-23, src/AppManager.js:68) e aplicar middleware de autenticacao deny-by-default com 401/403 em `/api/admin/financial-report` e `DELETE /api/users/:id`, alem de verificar senha no checkout de email existente.
2. Arquitetura: desmontar a God Class `AppManager` em config, lib/database promisificado, models, checkout service, controllers e routes; eliminar estado global (`globalCache`, `totalRevenue`).
3. Integridade e desempenho: checkout transacional com serializacao de transacoes, FKs com cascade na exclusao de usuario, relatorio com JOIN unico, error handler central e contrato HTTP padronizado (nomes descritivos, envelope unico, constantes de dominio).

================================
Total: 18 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
