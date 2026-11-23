# Playbook de Refatoração

Este playbook mapeia anti-patterns frequentes para transformações concretas. Use-o na Fase 3.

## Como aplicar

Para cada finding aprovado:

1. identifique o anti-pattern correspondente;
2. escolha a transformação compatível com a stack;
3. mova a responsabilidade para a camada correta;
4. atualize imports, wiring e testes/smoke tests;
5. valide que o comportamento principal continua funcionando.

## Padrões de transformação

### 1. Extrair SQL da rota para Model ou Repository

Quando usar:

- SQL literal aparece em rota/controller;
- acesso a dados está espalhado.

Antes:

```python
@app.route("/users/<int:user_id>")
def get_user(user_id):
    row = db.execute(f"SELECT * FROM users WHERE id = {user_id}").fetchone()
    return jsonify(dict(row))
```

Depois:

```python
def find_user_by_id(user_id):
    return db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

@user_bp.route("/users/<int:user_id>")
def get_user(user_id):
    row = user_controller.get_user(user_id)
    return jsonify(row)
```

### 2. Extrair lógica de negócio da rota para Controller

Quando usar:

- endpoint contém condicionais extensas, cálculos e side effects.

Antes:

```javascript
app.post("/checkout", (req, res) => {
  // valida curso, cria usuário, matrícula, pagamento e log no mesmo handler
});
```

Depois:

```javascript
router.post("/checkout", checkoutRoute);

function checkoutRoute(req, res) {
  const result = checkoutController.execute(req.body);
  return res.status(result.statusCode).json(result.body);
}
```

### 3. Quebrar God Class em módulos por domínio

Quando usar:

- uma classe concentra rotas, persistência, seed e relatórios.

Antes:

```javascript
class AppManager {
  initDb() {}
  setupRoutes(app) {}
  generateFinancialReport() {}
  checkout() {}
}
```

Depois:

```javascript
// routes/checkoutRoutes.js
// controllers/checkoutController.js
// repositories/paymentRepository.js
// services/reportService.js
```

### 4. Migrar segredos hardcoded para configuração segura

Quando usar:

- chaves, credenciais ou tokens estão no código.

Antes:

```python
app.config["SECRET_KEY"] = "super-secret-key-123"
SMTP_PASSWORD = "senha123"
```

Depois:

```python
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
```

### 5. Trocar hash inseguro por algoritmo moderno

Quando usar:

- `md5`, `sha1`, base64 ou função caseira para senha.

Antes:

```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```

Depois:

```python
from werkzeug.security import generate_password_hash, check_password_hash

self.password = generate_password_hash(pwd)
return check_password_hash(self.password, pwd)
```

### 6. Substituir API deprecated por alternativa moderna

Quando usar:

- biblioteca/framework já recomenda outra API.

Antes:

```python
user = User.query.get(user_id)
```

Depois:

```python
user = db.session.get(User, user_id)
```

Observação:

- sempre confirmar a recomendação com o ecossistema do projeto;
- registrar a substituição no relatório quando detectada.

### 7. Consolidar validações duplicadas em função ou schema reutilizável

Quando usar:

- regras iguais aparecem em create/update ou em múltiplos endpoints.

Antes:

```python
if len(title) < 3:
    return jsonify({"error": "Título muito curto"}), 400
if len(title) > 200:
    return jsonify({"error": "Título muito longo"}), 400
```

Depois:

```python
def validate_title(title):
    if not 3 <= len(title) <= 200:
        raise ValidationError("Título deve ter entre 3 e 200 caracteres")
```

### 8. Substituir estado global por dependência explícita

Quando usar:

- cache, conexão ou acumulador global afeta múltiplas requisições.

Antes:

```javascript
let globalCache = {};
let totalRevenue = 0;
```

Depois:

```javascript
class CacheService {
  constructor() {
    this.cache = new Map();
  }
}
```

### 9. Reduzir N+1 com eager loading, join ou consulta agregada

Quando usar:

- uma lista faz query adicional por item.

Antes:

```python
tasks = Task.query.all()
for task in tasks:
    user = User.query.get(task.user_id)
```

Depois:

```python
tasks = Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()
```

### 10. Centralizar tratamento de erros

Quando usar:

- há `except:` ou `catch` genéricos espalhados.

Antes:

```python
try:
    ...
except:
    return jsonify({"error": "Erro interno"}), 500
```

Depois:

```python
@app.errorhandler(ValidationError)
def handle_validation_error(err):
    return jsonify({"error": str(err)}), 400
```

### 11. Padronizar contrato HTTP

Quando usar:

- rotas retornam strings, JSON heterogêneo e campos abreviados.

Antes:

```javascript
return res.status(400).send("Bad Request");
```

Depois:

```javascript
return res.status(400).json({ error: "Dados inválidos", code: "VALIDATION_ERROR" });
```

### 12. Mover bootstrap e wiring para composition root

Quando usar:

- boot da aplicação também cria schema, seeds, rotas e regras de domínio.

Antes:

```python
app = Flask(__name__)
db.init_app(app)
db.create_all()
app.run(debug=True)
```

Depois:

```python
def create_app():
    app = Flask(__name__)
    configure_app(app)
    register_blueprints(app)
    register_error_handlers(app)
    return app
```

### 13. Middleware de autenticação e autorização centralizado (deny-by-default)

Quando usar:

- a auditoria registrou `Missing Authentication / Authorization` em qualquer severidade;
- rotas que listam dados pessoais, alteram estado ou expõem relatórios respondem sem credencial;
- existe login, mas ele não emite credencial verificável (token fake, ou devolve só o usuário);
- a proteção existe apenas em parte das rotas (por exemplo, só em `/admin/*`).

Regra central: **o escopo da correção é toda rota citada no finding, não apenas as administrativas.** Proteger `/admin/*` com um header estático e deixar listagens, mudanças de status e relatórios abertos **não** resolve o finding.

Passo 1 — Montar a matriz de acesso a partir da auditoria, antes de codar:

| Rota | Política | Motivo |
|---|---|---|
| `POST /login`, `POST /usuarios` (cadastro), `GET /health` | `public` | entrada do fluxo de autenticação / monitoramento |
| `GET /produtos` (catálogo) | `public` | dado não sensível |
| `GET /usuarios` | `role:admin` | lista dados pessoais |
| `GET /usuarios/<id>`, `GET /pedidos/usuario/<id>` | `owner_or_admin` | dado do próprio usuário |
| `POST /pedidos` | `authenticated` | identidade vem do token, não do corpo |
| `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/*`, `/admin/*` | `role:admin` | operação administrativa ou dado agregado |

- toda rota citada no campo `Description`/`Evidence` do finding precisa aparecer na matriz com política diferente de `public`;
- toda rota da aplicação precisa ter uma linha: rota sem política é falha, não "pública por omissão".

Passo 2 — Implementar um único ponto de enforcement, com política declarada junto da rota e **negação por padrão**:

Antes:

```python
def ensure_admin_access():
    if request.headers.get("X-Admin-Token") != current_app.config["ADMIN_TOKEN"]:
        raise ForbiddenError("Acesso negado")

@api_bp.get("/usuarios")          # aberta
def list_users(): ...

@api_bp.post("/admin/reset-db")   # protegida só aqui, dentro do controller
def reset_database():
    ensure_admin_access()
    ...
```

Depois (Flask):

```python
# middlewares/auth.py
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

PUBLIC, AUTHENTICATED, OWNER_OR_ADMIN = "public", "authenticated", "owner_or_admin"

def access(policy, roles=None, owner_arg=None):
    """Declara a política da rota; é lida pelo enforcement central."""
    def decorator(view):
        view.access_policy = {"policy": policy, "roles": set(roles or ()), "owner_arg": owner_arg}
        return view
    return decorator

def generate_token(user):
    return _serializer().dumps({"sub": user["id"], "role": user["tipo"]})

def enforce_access():
    """Registrado com app.before_request: roda antes de TODA rota."""
    view = current_app.view_functions.get(request.endpoint)
    if view is None:            # 404/405: deixa o Flask responder
        return
    rule = getattr(view, "access_policy", None)
    if rule is None:            # rota sem política declarada = configuração inválida
        raise ForbiddenError("Rota sem politica de acesso")
    if rule["policy"] == PUBLIC:
        return
    g.current_user = _authenticate_bearer()          # 401 se ausente/inválido/expirado
    if rule["roles"] and g.current_user["role"] not in rule["roles"]:
        raise ForbiddenError("Acesso negado")         # 403
    if rule["policy"] == OWNER_OR_ADMIN:
        owner_id = request.view_args.get(rule["owner_arg"])
        if g.current_user["role"] != "admin" and g.current_user["id"] != owner_id:
            raise ForbiddenError("Acesso negado")

# app.py (composition root)
app.before_request(enforce_access)

# routes
@api_bp.get("/usuarios")
@access(AUTHENTICATED, roles={"admin"})
def list_users(): ...
```

Equivalente em Express:

```javascript
// middlewares/auth.js
function access(policy, { roles = [], ownerParam } = {}) {
  return (req, res, next) => {
    if (policy === "public") return next();
    const user = authenticateBearer(req);               // lança 401
    if (roles.length && !roles.includes(user.role)) throw new ForbiddenError();
    if (policy === "owner_or_admin" && user.role !== "admin" && String(user.id) !== req.params[ownerParam]) {
      throw new ForbiddenError();
    }
    req.user = user;
    next();
  };
}

// routes: a política é argumento obrigatório de cada rota
router.get("/users", access("authenticated", { roles: ["admin"] }), userController.list);
// fallback deny-by-default para rotas montadas sem política
router.use(requireDeclaredPolicy);
```

Regras de implementação:

- login deve emitir credencial assinada e com expiração (JWT, `itsdangerous`, sessão server-side); nunca devolver só o objeto do usuário;
- assinar com `SECRET_KEY` vinda de configuração, nunca com chave hardcoded;
- identidade e papel vêm do token validado, não do corpo da requisição (`usuario_id` no payload só é aceito se for o próprio usuário ou se o chamador for admin);
- 401 = credencial ausente/inválida/expirada; 403 = autenticado sem permissão;
- deixar passar `OPTIONS` (preflight CORS) e rotas inexistentes (404/405) sem exigir token;
- falhar o boot (`create_app`) se alguma rota registrada não tiver política, para que rotas novas não nasçam abertas;
- remover tokens estáticos compartilhados (`X-Admin-Token`) quando a autorização por papel os substituir, ou mantê-los apenas para automação documentada;
- checagens de ownership que dependem do recurso (ex.: pedido pertence ao usuário) ficam no controller, usando `g.current_user` / `req.user`.

Passo 3 — Validar a cobertura de forma objetiva (obrigatório para considerar o finding resolvido):

- iterar sobre o mapa de rotas (`app.url_map` / `router.stack`) e falhar se alguma rota não tiver política declarada;
- para **cada** rota da matriz com política diferente de `public`, registrar no smoke test:
  - sem credencial → `401`;
  - token forjado ou expirado → `401`;
  - papel insuficiente (ex.: cliente em rota admin, ou cliente acessando recurso de outro usuário) → `403`;
  - papel correto → status de sucesso original (`200`/`201`);
- rotas `public` continuam respondendo sem credencial.

Anti-exemplo (não aceitar como correção do finding):

- proteger apenas `/admin/*` e manter `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status` ou `GET /relatorios/*` respondendo `200` sem credencial;
- checagem de acesso copiada dentro de cada controller, sem enforcement central — basta esquecer uma chamada para reabrir a rota.

## Estratégia de validação após transformação

- subir a aplicação com a nova estrutura;
- validar imports e wiring;
- chamar healthcheck ou endpoint raiz;
- exercitar um endpoint de leitura e um de escrita;
- registrar se a validação foi automatizada ou manual.

## Regra prática

Prefira várias transformações pequenas e seguras a uma reescrita total sem rede de segurança.
