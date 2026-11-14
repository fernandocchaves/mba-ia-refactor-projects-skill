const { settings } = require("./config/settings");
const { createApp } = require("./app");

async function start() {
  const app = await createApp();
  app.listen(settings.port, () => {
    console.log(`Frankenstein LMS rodando na porta ${settings.port}...`);
  });
}

start().catch((error) => {
  console.error("Falha ao iniciar aplicacao", error);
  process.exit(1);
});
