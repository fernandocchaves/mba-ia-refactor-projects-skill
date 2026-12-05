# Catálogo de Anti-Patterns

Use este catálogo na Fase 2 para detectar achados arquiteturais, de segurança, desempenho e qualidade.

## Escala de severidade

- `CRITICAL`: falhas graves de segurança ou violações arquiteturais extremas.
- `HIGH`: forte quebra de MVC/SOLID e manutenção muito comprometida.
- `MEDIUM`: padronização ruim, validação ausente, duplicação relevante ou gargalo moderado.
- `LOW`: legibilidade, convenção, nomenclatura e pequenos smells estruturais.

## Anti-patterns obrigatórios

### 1. God Class / God Module

- Severidade padrão: `CRITICAL`
- Descrição: um arquivo concentra rotas, regra de negócio, persistência, configuração e bootstrap.
- Sinais de detecção:
  - arquivo muito grande;
  - handlers HTTP e SQL lado a lado;
  - múltiplos domínios no mesmo módulo;
  - muitos imports não coesos.
- Evidência esperada:
  - classes ou módulos multifunção;
  - alto número de métodos não relacionados.

### 2. Business Logic in Routes / Controllers

- Severidade padrão: `HIGH`
- Descrição: controllers ou rotas fazem cálculo de regra de negócio, transformações complexas e orquestrações longas.
- Sinais de detecção:
  - condicionais extensas em handlers;
  - loops com lógica de domínio;
  - side effects múltiplos no endpoint;
  - criação de objetos de domínio diretamente na borda HTTP.

### 3. Data Access from HTTP Layer

- Severidade padrão: `HIGH`
- Descrição: rotas ou controllers executam queries ou manipulam conexão diretamente.
- Sinais de detecção:
  - SQL literal em arquivos de rota/controller;
  - `db.session`, `cursor.execute`, `sqlite3` ou equivalente dentro de handlers.

### 4. Hardcoded Secrets / Sensitive Configuration

- Severidade padrão: `CRITICAL`
- Descrição: credenciais, chaves, tokens, senhas SMTP ou segredos ficam versionados no código.
- Sinais de detecção:
  - `SECRET_KEY = "..."`;
  - `password = "..."`;
  - tokens `pk_live`, `sk_live`, API keys ou URLs internas sensíveis.

### 5. Injection Risk / Unsafe Query Construction

- Severidade padrão: `CRITICAL`
- Descrição: queries ou comandos usam concatenação de entrada do usuário.
- Sinais de detecção:
  - SQL com `f-string`, template string, concatenação ou interpolação;
  - montagem dinâmica sem parâmetros;
  - endpoints administrativos que executam comandos arbitrários.

### 6. Missing Authentication / Authorization

- Severidade padrão: `CRITICAL`
- Descrição: rotas sensíveis operam sem autenticação real ou sem checagem de perfil.
- Sinais de detecção:
  - endpoints admin públicos;
  - token fake;
  - ausência de middleware/guard em rotas destrutivas;
  - proteção parcial: só rotas `/admin/*` exigem credencial enquanto listagens de dados pessoais, mudanças de estado ou relatórios seguem abertos;
  - login que não emite credencial verificável (devolve só o usuário).
- Correção: padrão 13 do `refactoring-playbook.md`. O finding deve listar todas as rotas afetadas para que a Fase 3 cubra cada uma.

### 7. Weak Password Storage

- Severidade padrão: `CRITICAL`
- Descrição: senha em texto puro, hash fraco ou retorno do hash pela API.
- Sinais de detecção:
  - uso de `md5`, `sha1`, base64, cifra caseira;
  - coluna `password` retornada em serializer;
  - seeds com senhas fracas ou padrão.

### 8. Deprecated API Usage

- Severidade padrão: `MEDIUM`
- Descrição: uso de APIs obsoletas ou desencorajadas pelo framework/ecossistema.
- Sinais de detecção:
  - métodos marcados como deprecated em docs;
  - bibliotecas antigas com substituto oficial;
  - chamadas legadas ainda suportadas, mas com equivalente mais seguro/moderno.
- Exigir no finding:
  - API usada;
  - motivo da obsolescência;
  - alternativa moderna recomendada.
- Exemplos:
  - `Model.query.get(id)` em SQLAlchemy moderno pode ser substituído por `db.session.get(Model, id)`;
  - callbacks profundamente aninhados quando a stack já suporta `async/await`;
  - APIs antigas de configuração em frameworks web.

### 9. Global Mutable State

- Severidade padrão: `HIGH`
- Descrição: estado compartilhado global controla fluxo ou guarda dados de execução.
- Sinais de detecção:
  - caches em objeto global;
  - cache `Map`/`dict` sem teto de entradas nem TTL, mesmo quando injetado (cresce uma chave por usuário/requisição e nunca remove);
  - cache só escrito, nunca lido (apenas `size`/`len` consultado) — estado morto;
  - conexões singleton sem ciclo de vida claro;
  - variáveis mutáveis usadas por múltiplas requisições.

### 10. N+1 Query / Inefficient Data Fetching

- Severidade padrão: `MEDIUM`
- Descrição: uma listagem dispara consultas adicionais por item.
- Sinais de detecção:
  - query dentro de loop;
  - `.get()` ou `.filter()` repetidos em serialização;
  - relatório que monta dados item a item.

### 11. Duplicated Validation / Rule Drift

- Severidade padrão: `MEDIUM`
- Descrição: a mesma regra de validação aparece em vários endpoints ou camadas.
- Sinais de detecção:
  - limites e mensagens repetidos;
  - validações quase idênticas em create/update;
  - lógica de overdue/status espalhada.

### 12. Broad Exception Handling

- Severidade padrão: `MEDIUM`
- Descrição: captura genérica de erro sem tratamento específico, log estruturado ou contexto.
- Sinais de detecção:
  - `except:`;
  - `catch (e) { return 500 }` sem observabilidade;
  - rollback genérico sem classificação da falha.

### 13. Unstructured Logging / Sensitive Logs

- Severidade padrão: `LOW` ou `HIGH`
- Descrição: logging improvisado, inconsistente ou contendo dados sensíveis.
- Sinais de detecção:
  - `print()`/`console.log()` espalhados;
  - cartões, senhas, hashes ou tokens no log;
  - mensagens informais no contrato da API.
- Regra:
  - se houver dado sensível no log, elevar para `HIGH`.

### 14. Dead Code / Unused Imports / Utility Dump

- Severidade padrão: `LOW`
- Descrição: helpers genéricos, imports não usados e funções sem integração real.
- Sinais de detecção:
  - utilitários não referenciados;
  - imports sobrando;
  - módulo helper com funções heterogêneas e pouco reaproveitamento.

### 15. Inconsistent API Contract

- Severidade padrão: `LOW`
- Descrição: respostas, nomes de campos e convenções HTTP mudam sem padrão.
- Sinais de detecção:
  - mistura de `send`, `json`, strings livres e payloads heterogêneos;
  - campos abreviados ou confusos;
  - códigos de status sem consistência.

### 16. Magic Numbers / Hardcoded Business Rules

- Severidade padrão: `LOW`
- Descrição: limites, faixas de desconto, listas de valores válidos e códigos de status aparecem como literais soltos dentro da lógica.
- Sinais de detecção:
  - números sem nome em condicionais (`if total > 10000: desconto = total * 0.1`);
  - listas de categorias/status declaradas inline e repetidas;
  - strings de status comparadas em vários pontos.
- Correção: extrair para constantes nomeadas ou configuração do domínio (playbook, padrão 7).

## Regras de priorização

Se um mesmo trecho se enquadrar em múltiplos anti-patterns:

1. priorize segurança sobre estilo;
2. priorize integridade e risco operacional sobre organização;
3. reporte achados separados apenas quando o impacto for distinto.

## Qualidade do finding

Um finding só é válido quando inclui:

- severidade correta (a padrão deste catálogo; se divergir, com justificativa no `Impact`);
- arquivo e linha;
- evidência objetiva;
- impacto claro;
- recomendação prática.
