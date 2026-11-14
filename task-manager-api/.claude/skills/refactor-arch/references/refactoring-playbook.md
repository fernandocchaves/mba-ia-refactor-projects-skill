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

## Estratégia de validação após transformação

- subir a aplicação com a nova estrutura;
- validar imports e wiring;
- chamar healthcheck ou endpoint raiz;
- exercitar um endpoint de leitura e um de escrita;
- registrar se a validação foi automatizada ou manual.

## Regra prática

Prefira várias transformações pequenas e seguras a uma reescrita total sem rede de segurança.
