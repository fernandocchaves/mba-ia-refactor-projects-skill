// Smoke test HTTP da API refatorada (rotas originais + matriz de acesso).
// Uso: ADMIN_TOKEN=<token> node scripts/smoke-test.js http://127.0.0.1:3000
const BASE = process.argv[2] || "http://127.0.0.1:3000";
const ADMIN = process.env.ADMIN_TOKEN;
const results = [];

async function call(method, path, { body, headers = {} } = {}) {
  const response = await fetch(BASE + path, {
    method,
    headers: { "Content-Type": "application/json", ...headers },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await response.text();
  let payload = {};
  try {
    payload = text ? JSON.parse(text) : {};
  } catch (_error) {
    payload = { raw: text };
  }
  return { status: response.status, payload };
}

async function check(method, path, expected, note = "", options = {}) {
  const { status, payload } = await call(method, path, options);
  const ok = status === expected;
  results.push(ok);
  console.log(`${ok ? "OK " : "FAIL"} ${method.padEnd(6)} ${path.padEnd(32)} -> ${status}  ${note}`);
  return payload;
}

function expect(condition, note) {
  results.push(Boolean(condition));
  console.log(`${condition ? "OK " : "FAIL"} ${note}`);
}

const bearer = (token) => ({ Authorization: `Bearer ${token}` });
const buyer = (overrides = {}) => ({
  name: "Guilherme",
  email: "gui@fullcycle.com.br",
  password: "senhaforte",
  courseId: 2,
  cardNumber: "4111222233334444",
  ...overrides,
});

(async () => {
  if (!ADMIN) {
    console.error("Defina ADMIN_TOKEN igual ao do servidor.");
    process.exit(2);
  }

  console.log("-- rotas publicas");
  await check("GET", "/", 200);
  const health = await check("GET", "/health", 200);
  expect(!("cacheKeys" in health), "health sem estado de cache global (cache write-only removido)");

  console.log("-- checkout");
  const created = await check("POST", "/api/checkout", 200, "sucesso (nomes descritivos)", { body: buyer() });
  expect(created.success === true && created.data.enrollment_id, "envelope { success, message, data }");
  await check("POST", "/api/checkout", 200, "sucesso (aliases legados usr/eml/pwd/c_id/card)", {
    body: { usr: "Ana", eml: "ana@teste.com", pwd: "senhaforte", c_id: 1, card: "4111222233334444" },
  });
  await check("POST", "/api/checkout", 200, "conta existente + senha correta", { body: buyer({ courseId: 1 }) });
  await check("POST", "/api/checkout", 401, "conta existente + senha errada", { body: buyer({ password: "outrasenha" }) });
  await check("POST", "/api/checkout", 400, "conta existente sem senha", { body: buyer({ password: undefined }) });
  await check("POST", "/api/checkout", 401, "conta do seed (sem senha utilizavel)", {
    body: buyer({ email: "leonan@fullcycle.com.br", password: "qualquer123" }),
  });
  await check("POST", "/api/checkout", 400, "senha curta", { body: buyer({ email: "x@teste.com", password: "123" }) });
  await check("POST", "/api/checkout", 400, "email invalido", { body: buyer({ email: "semarroba" }) });
  await check("POST", "/api/checkout", 400, "pagamento recusado", {
    body: buyer({ email: "joao@teste.com", cardNumber: "5111222233334444" }),
  });
  await check("POST", "/api/checkout", 404, "curso inexistente", { body: buyer({ email: "y@teste.com", courseId: 99 }) });
  await check("POST", "/api/checkout", 400, "payload vazio", { body: {} });

  console.log("-- checkouts concorrentes (transacoes serializadas)");
  const concurrent = await Promise.all(
    [1, 2, 3, 4, 5].map((n) =>
      call("POST", "/api/checkout", { body: buyer({ email: `paralelo${n}@teste.com` }) })
    )
  );
  expect(concurrent.every((r) => r.status === 200), `5 checkouts simultaneos -> ${concurrent.map((r) => r.status).join(",")}`);

  console.log("-- matriz de acesso (admin)");
  for (const [method, path] of [["GET", "/api/admin/financial-report"], ["DELETE", "/api/users/2"]]) {
    await check(method, path, 401, "sem credencial");
    await check(method, path, 401, "credencial invalida", { headers: bearer("token-forjado") });
  }
  const report = await check("GET", "/api/admin/financial-report", 200, "admin (Bearer)", { headers: bearer(ADMIN) });
  const docker = report.data.find((c) => c.course === "Docker");
  expect(docker && docker.students.length === 6 && docker.revenue === 6 * 497, "relatorio: Docker com 6 alunos pagos");
  await check("GET", "/api/admin/financial-report", 200, "admin (X-Admin-Token legado)", { headers: { "X-Admin-Token": ADMIN } });

  console.log("-- exclusao de usuario");
  await check("DELETE", "/api/users/abc", 400, "id invalido", { headers: bearer(ADMIN) });
  await check("DELETE", "/api/users/999", 404, "inexistente", { headers: bearer(ADMIN) });
  await check("DELETE", "/api/users/2", 200, "admin remove usuario e dependencias", { headers: bearer(ADMIN) });
  const after = await check("GET", "/api/admin/financial-report", 200, "relatorio apos exclusao", { headers: bearer(ADMIN) });
  const dockerAfter = after.data.find((c) => c.course === "Docker");
  expect(dockerAfter.students.length === 5, "matricula do usuario removido saiu do relatorio (sem orfaos)");

  await check("GET", "/nao-existe", 404, "rota inexistente");

  const passed = results.filter(Boolean).length;
  console.log(`\n${passed}/${results.length} verificacoes OK`);
  process.exit(passed === results.length ? 0 : 1);
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
