# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Autenticação

Defina `SECRET_KEY` antes de subir. Sem ela, os tokens são invalidados a cada reinício.

```bash
TOKEN=$(curl -s -X POST localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email":"admin@loja.com","senha":"admin123"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')
curl -H "Authorization: Bearer $TOKEN" localhost:5000/relatorios/vendas
```

Toda rota declara uma política em `src/routes/*` (`public`, `authenticated`, `owner_or_admin` ou `admin`), e `src/middlewares/auth.py` aplica essa política em `before_request`. Uma rota sem política impede a aplicação de subir.
