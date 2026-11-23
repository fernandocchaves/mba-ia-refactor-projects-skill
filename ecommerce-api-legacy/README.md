# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Autenticação (versão refatorada)

Defina `ADMIN_TOKEN` antes de subir. `GET /api/admin/financial-report` e `DELETE /api/users/:id` exigem `Authorization: Bearer $ADMIN_TOKEN`: sem credencial ou com credencial inválida respondem `401`, e sem `ADMIN_TOKEN` configurado respondem `403`. O checkout é público, mas se o email já pertencer a uma conta, a senha dela é obrigatória.

Cada rota declara sua política em `src/routes/apiRoutes.js`. Uma rota sem política impede a aplicação de subir.

Smoke test (com a API rodando):

```bash
ADMIN_TOKEN=<o mesmo do servidor> node scripts/smoke-test.js http://127.0.0.1:3000
```
