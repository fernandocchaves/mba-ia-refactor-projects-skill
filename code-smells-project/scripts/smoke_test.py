"""Smoke test HTTP da API refatorada (todas as rotas originais + matriz de acesso).

Uso (com a API rodando em banco novo):
    python scripts/smoke_test.py http://127.0.0.1:5000
"""

import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
results = []


def call(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}")


def check(method, path, expected, note="", body=None, token=None):
    status, payload = call(method, path, body, token)
    ok = status == expected
    results.append(ok)
    print(f"{'OK ' if ok else 'FAIL'} {method:6} {path:38} -> {status}  {note}")
    return payload


def expect(condition, note):
    results.append(bool(condition))
    print(f"{'OK ' if condition else 'FAIL'} {note}")


print("-- rotas publicas")
check("GET", "/", 200)
health = check("GET", "/health", 200)
expect("secret_key" not in health and "db_path" not in health, "/health sem secret_key/db_path")
check("GET", "/produtos", 200)
check("GET", "/produtos/busca?q=Mouse", 200)
check("GET", "/produtos/1", 200)
new_user = check("POST", "/usuarios", 201, "cadastro publico (tipo=admin no corpo e ignorado)",
                 {"nome": "Smoke", "email": "smoke@email.com", "senha": "segredo1", "tipo": "admin"})
smoke_id = new_user["dados"]["id"]

print("-- login")
admin_tok = check("POST", "/login", 200, "admin do seed",
                  {"email": "admin@loja.com", "senha": "admin123"})["token"]
joao_tok = check("POST", "/login", 200, "cliente joao (id 2)",
                 {"email": "joao@email.com", "senha": "123456"})["token"]
smoke = check("POST", "/login", 200, "novo cadastro", {"email": "smoke@email.com", "senha": "segredo1"})
expect(smoke["dados"]["tipo"] == "cliente", "novo cadastro vira cliente")
check("POST", "/login", 401, "senha errada", {"email": "admin@loja.com", "senha": "x"})
check("POST", "/login", 401, "injecao no login", {"email": "' OR 1=1--", "senha": "x"})

forged = admin_tok[:-4] + ("AAAA" if not admin_tok.endswith("AAAA") else "BBBB")

print("-- pedidos (identidade vem do token)")
check("POST", "/pedidos", 401, "sem token", {"itens": [{"produto_id": 2, "quantidade": 1}]})
check("POST", "/pedidos", 201, "joao cria pedido p/ si", {"itens": [{"produto_id": 2, "quantidade": 1}]}, joao_tok)
check("POST", "/pedidos", 403, "joao tenta pedido em nome de maria",
      {"usuario_id": 3, "itens": [{"produto_id": 2, "quantidade": 1}]}, joao_tok)
check("POST", "/pedidos", 201, "admin cria pedido p/ maria",
      {"usuario_id": 3, "itens": [{"produto_id": 3, "quantidade": 1}]}, admin_tok)
check("POST", "/pedidos", 400, "quantidade negativa", {"itens": [{"produto_id": 2, "quantidade": -5}]}, joao_tok)

# metodo, rota, corpo, status de sucesso com papel correto
protected = [
    ("GET", "/usuarios", None, 200),
    ("GET", "/usuarios/1", None, 200),          # joao lendo o admin
    ("GET", "/pedidos", None, 200),
    ("GET", "/pedidos/usuario/3", None, 200),   # joao lendo pedidos da maria
    ("PUT", "/pedidos/1/status", {"status": "aprovado"}, 200),
    ("GET", "/relatorios/vendas", None, 200),
    ("POST", "/produtos", {"nome": "Produto Smoke", "preco": 10, "estoque": 5, "categoria": "geral"}, 201),
    ("PUT", "/produtos/11", {"nome": "Produto Smoke 2", "preco": 12, "estoque": 5, "categoria": "geral"}, 200),
    ("POST", "/admin/query", {"sql": "SELECT id, email FROM usuarios"}, 200),
]

print("-- matriz de acesso: 401 sem token / 401 forjado / 403 cliente / 2xx admin")
for method, path, body, ok_status in protected:
    check(method, path, 401, "sem token", body)
    check(method, path, 401, "token forjado", body, forged)
    check(method, path, 403, "papel insuficiente", body, joao_tok)
    check(method, path, ok_status, "papel correto", body, admin_tok)

print("-- owner_or_admin")
me = check("GET", "/usuarios/2", 200, "joao le a si mesmo", token=joao_tok)
expect("senha" not in me["dados"], "senha nao exposta")
check("GET", "/pedidos/usuario/2", 200, "joao le os proprios pedidos", token=joao_tok)
check("GET", f"/usuarios/{smoke_id}", 200, "admin le qualquer usuario", token=admin_tok)

print("-- relatorio")
report = check("GET", "/relatorios/vendas", 200, token=admin_tok)["dados"]
expect(report["total_pedidos"] == 2 and report["pedidos_aprovados"] == 1, "relatorio conta pedidos por status")

print("-- admin destrutivo e restricoes")
check("POST", "/admin/query", 400, "so SELECT", {"sql": "DELETE FROM usuarios"}, admin_tok)
check("POST", "/admin/query", 400, "multi-statement bloqueado", {"sql": "SELECT 1; DROP TABLE usuarios"}, admin_tok)
inj = check("GET", "/produtos/busca?q=%27%20OR%201%3D1--", 200, "injecao na busca")
expect(inj["total"] == 0, "injecao na busca retorna 0 resultados")
check("DELETE", "/produtos/11", 401, "sem token")
check("DELETE", "/produtos/11", 403, "cliente", token=joao_tok)
check("DELETE", "/produtos/11", 200, "admin", token=admin_tok)
check("POST", "/admin/reset-db", 401, "sem token")
check("POST", "/admin/reset-db", 403, "cliente", token=joao_tok)
check("POST", "/admin/reset-db", 200, "admin", token=admin_tok)
check("GET", "/nao-existe", 404, "404 continua 404")

print(f"\n{sum(results)}/{len(results)} verificacoes OK")
sys.exit(0 if all(results) else 1)
