# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Autenticação (versão refatorada)

Defina `SECRET_KEY` antes de subir. Faça login com `POST /login` e envie `Authorization: Bearer <token>`. Usuários do seed:

- `joao@email.com` / `joao@1234` (admin);
- `pedro@email.com` / `pedro@1234` (manager);
- `maria@email.com` / `maria@1234` (user).

O cadastro público (`POST /users`) cria sempre `user`. Toda rota declara `@public` ou `@require_auth(...)`, e uma rota sem política impede a aplicação de subir.

Smoke test (com banco recém-populado e a API rodando):

```bash
python scripts/smoke_test.py http://127.0.0.1:5000
```
