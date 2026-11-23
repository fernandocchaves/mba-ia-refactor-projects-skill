// Autenticacao/autorizacao centralizada (playbook, padrao 13).
// Cada rota declara a politica com `access(...)`; `assertAllRoutesHavePolicy`
// impede o boot se alguma rota for registrada sem politica (deny-by-default).
const crypto = require("crypto");

const { ACCESS_POLICY } = require("../config/constants");
const { AppError } = require("../lib/errors");

function safeEqual(a, b) {
  const left = Buffer.from(String(a));
  const right = Buffer.from(String(b));
  return left.length === right.length && crypto.timingSafeEqual(left, right);
}

function extractCredential(req) {
  const header = req.header("Authorization") || "";
  const [scheme, token] = header.split(" ");
  if (scheme && scheme.toLowerCase() === "bearer" && token) {
    return token.trim();
  }
  // Compatibilidade com a primeira versao refatorada.
  return req.header("X-Admin-Token") || null;
}

function access(policy, settings) {
  if (!Object.values(ACCESS_POLICY).includes(policy)) {
    throw new Error(`Politica de acesso desconhecida: ${policy}`);
  }

  function enforceAccess(req, _res, next) {
    if (policy === ACCESS_POLICY.PUBLIC) {
      next();
      return;
    }

    const credential = extractCredential(req);
    if (!credential) {
      next(new AppError("Credencial ausente", 401));
      return;
    }
    if (!settings.adminToken) {
      next(new AppError("Acesso administrativo desabilitado neste ambiente", 403));
      return;
    }
    if (!safeEqual(credential, settings.adminToken)) {
      next(new AppError("Credencial invalida", 401));
      return;
    }

    req.principal = { role: ACCESS_POLICY.ADMIN };
    next();
  }

  enforceAccess.accessPolicy = policy;
  return enforceAccess;
}

function assertAllRoutesHavePolicy(router) {
  const missing = router.stack
    .filter((layer) => layer.route)
    .filter(
      (layer) => !layer.route.stack.some((routeLayer) => routeLayer.handle.accessPolicy)
    )
    .map((layer) => `${Object.keys(layer.route.methods).join(",").toUpperCase()} ${layer.route.path}`);

  if (missing.length > 0) {
    throw new Error(`Rotas sem politica de acesso: ${missing.join(", ")}`);
  }
}

module.exports = { access, assertAllRoutesHavePolicy };
