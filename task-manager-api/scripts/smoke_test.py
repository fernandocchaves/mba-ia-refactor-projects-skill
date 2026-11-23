"""Smoke test HTTP da API refatorada (todas as rotas + papeis + ownership).

Uso (banco recem-populado com `python seed.py`):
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
            return resp.status, json.loads(resp.read() or b"{}"), dict(resp.headers)
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}"), dict(err.headers)


def check(method, path, expected, note="", body=None, token=None):
    status, payload, headers = call(method, path, body, token)
    ok = status == expected
    results.append(ok)
    print(f"{'OK ' if ok else 'FAIL'} {method:6} {path:36} -> {status}  {note}")
    return payload, headers


def expect(condition, note):
    results.append(bool(condition))
    print(f"{'OK ' if condition else 'FAIL'} {note}")


def login(email, password):
    payload, _ = check("POST", "/login", 200, email, {"email": email, "password": password})
    return payload["token"]


print("-- publicas e autenticacao")
check("GET", "/", 200)
check("GET", "/health", 200)
check("GET", "/tasks", 401, "sem token")
check("GET", "/tasks", 401, "token forjado", token="forjado.token.x")
check("POST", "/login", 401, "senha errada", {"email": "joao@email.com", "password": "errada123"})
admin = login("joao@email.com", "joao@1234")       # admin (id 1)
maria = login("maria@email.com", "maria@1234")     # user (id 2)
pedro = login("pedro@email.com", "pedro@1234")     # manager (id 3)

print("-- tasks (admin)")
check("GET", "/tasks", 200, token=admin)
page, headers = check("GET", "/tasks?page=1&per_page=3", 200, "paginacao", token=admin)
expect(len(page) == 3 and headers.get("X-Total-Count") == "10", "page=1&per_page=3 -> 3 itens, X-Total-Count=10")
check("GET", "/tasks?page=0", 400, "paginacao invalida", token=admin)
check("GET", "/tasks/1", 200, token=admin)
created, _ = check("POST", "/tasks", 201, body={"title": "Task smoke", "priority": 2, "user_id": 2}, token=admin)
task_id = created["id"]
check("PUT", f"/tasks/{task_id}", 200, body={"status": "in_progress"}, token=admin)
check("GET", "/tasks/search?q=smoke", 200, token=admin)
check("GET", "/tasks/search?priority=abc", 400, "filtro invalido nao vira 500", token=admin)
stats, _ = check("GET", "/tasks/stats", 200, token=admin)
expect(stats["overdue"] == 2, "stats: 2 tasks atrasadas do seed")
check("DELETE", f"/tasks/{task_id}", 200, token=admin)

print("-- ownership de tasks (usuario comum)")
check("PUT", "/tasks/2", 200, "maria altera a propria task", {"status": "done"}, maria)
check("DELETE", "/tasks/1", 403, "maria nao remove task do joao", token=maria)
check("PUT", "/tasks/1", 403, "maria nao altera task do joao", {"status": "done"}, maria)
check("POST", "/tasks", 403, "maria nao atribui task a outro", {"title": "Outra", "user_id": 1}, maria)
check("POST", "/tasks", 201, "maria cria task para si", {"title": "Minha task", "user_id": 2}, maria)

print("-- usuarios")
check("GET", "/users", 200, token=admin)
check("GET", "/users/1", 200, token=admin)
check("POST", "/users", 403, "cadastro anonimo com role admin",
      {"name": "Hacker", "email": "h@x.com", "password": "senha1234", "role": "admin"})
new_user, _ = check("POST", "/users", 201, "cadastro anonimo (role user)",
                    {"name": "Novo", "email": "novo@email.com", "password": "senha1234"})
expect(new_user["role"] == "user" and "password" not in new_user, "novo usuario e `user` e sem hash na resposta")
check("POST", "/users", 400, "senha curta", {"name": "X", "email": "x@email.com", "password": "123"})
check("POST", "/users", 201, "admin cria manager",
      {"name": "Gerente", "email": "gerente@email.com", "password": "senha1234", "role": "manager"}, admin)
check("PUT", f"/users/{new_user['id']}", 200, body={"name": "Novo Nome"}, token=admin)
check("PUT", f"/users/{new_user['id']}", 400, "email nao-string", {"email": 123}, admin)
check("GET", "/users/1/tasks", 200, token=admin)
check("DELETE", f"/users/{new_user['id']}", 200, token=admin)

print("-- relatorios e categorias")
check("GET", "/reports/summary", 200, token=admin)
check("GET", "/reports/user/1", 200, token=admin)
check("GET", "/categories", 200, token=pedro)
cat, _ = check("POST", "/categories", 201, body={"name": "Smoke", "color": "#123abc"}, token=pedro)
check("PUT", f"/categories/{cat['id']}", 200, body={"name": "Smoke 2"}, token=pedro)
check("PUT", f"/categories/{cat['id']}", 400, "cor invalida", {"color": "azul"}, pedro)
check("DELETE", f"/categories/{cat['id']}", 200, token=pedro)

print("-- papeis")
check("GET", "/users", 403, "usuario comum nao lista usuarios", token=maria)
check("GET", "/users/1", 403, "usuario comum nao le outro usuario", token=maria)
check("GET", "/users/2", 200, "usuario comum le a si mesmo", token=maria)
check("GET", "/reports/summary", 403, token=maria)
check("GET", "/categories", 403, token=maria)
check("DELETE", "/users/3", 403, "manager nao remove usuario", token=pedro)
check("GET", "/nao-existe", 404, "404 continua 404")

print(f"\n{sum(results)}/{len(results)} verificacoes OK")
sys.exit(0 if all(results) else 1)
