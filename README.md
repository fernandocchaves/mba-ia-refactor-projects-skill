# Criação de Skills — Refatoração Arquitetural Automatizada

Ao longo do curso você aprendeu o que são Skills e como elas permitem que um agente de IA atue como um especialista em tarefas específicas. Agora imagine o seguinte cenário: você herdou 3 projetos legados com problemas de arquitetura, segurança e qualidade de código. Revisar e corrigir tudo manualmente levaria dias.

Neste desafio, você vai criar uma Skill que automatiza esse processo — analisando, auditando e refatorando qualquer projeto para o padrão MVC, independente da tecnologia.

## Objetivo

Você deve entregar uma Skill capaz de:

- Analisar uma codebase detectando linguagem, framework e arquitetura atual
- Identificar anti-patterns e code smells, classificando por severidade com arquivo e linha exatos
- Gerar um relatório de auditoria estruturado com todos os achados
- Refatorar o projeto para o padrão MVC (Model-View-Controller), eliminando os problemas encontrados
- Validar o resultado garantindo que a aplicação continua funcionando após as mudanças

A skill deve ser agnóstica de tecnologia, funcionando com diferentes linguagens e frameworks.

## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Tecnologias obrigatórias

- **Ferramenta:** uma das três opções abaixo (não são aceitas outras ferramentas):
  - Claude Code
  - Gemini CLI
  - OpenAI Codex
- **Recurso:** Custom Skills (ou o equivalente na ferramenta escolhida)
- **Formato dos arquivos de referência:** Markdown
- **Projetos-alvo:** Python/Flask (2 projetos) e Node.js/Express (1 projeto) (fornecidos no repositório base)

> **Nota sobre a ferramenta:** Os exemplos deste documento usam o Claude Code (`.claude/skills/`) como referência, pois é a ferramenta utilizada no curso. Se você optar por Gemini CLI ou Codex, adapte o nome da pasta e o comando de invocação conforme a convenção dela — o conceito de skill e a estrutura interna (SKILL.md + arquivos de referência) permanecem os mesmos.

## Requisitos

### 1. Análise Manual dos Projetos

Antes de criar a skill, você deve entender os problemas que ela vai resolver.

**Tarefas:**

- Analisar o projeto `code-smells-project/` (Python/Flask — API de E-commerce)
- Analisar o projeto `ecommerce-api-legacy/` (Node.js/Express — LMS API com fluxo de checkout)
- Analisar o projeto `task-manager-api/` (Python/Flask — API de Task Manager)

Para cada projeto, identificar e documentar no mínimo 5 problemas, incluindo pelo menos:

- 1 de severidade CRITICAL ou HIGH
- 2 de severidade MEDIUM
- 2 de severidade LOW

Documentar os achados na seção "Análise Manual" do seu `README.md`

> **Dica:** Não precisa encontrar todos os problemas — foque nos que têm maior impacto arquitetural. Use os projetos como insumo para entender quais padrões sua skill precisa detectar.

> **Por que 3 projetos?** Dois são Python/Flask (com níveis de organização diferentes) e um é Node.js/Express. Sua skill precisa funcionar nos 3 para provar que é verdadeiramente agnóstica de tecnologia — lidando tanto com código completamente desestruturado quanto com projetos que já possuem alguma separação de camadas.

### 2. Criação da Skill

Agora que você conhece os problemas, crie uma skill que os detecte, gere um relatório de auditoria e corrija automaticamente.

**Tarefas:**

Criar a skill dentro do projeto `code-smells-project/` e implementar o SKILL.md com 3 fases sequenciais:

- **Fase 1 — Análise:** Detectar stack, mapear arquitetura atual, imprimir resumo
- **Fase 2 — Auditoria:** Cruzar código contra catálogo de anti-patterns, gerar relatório, pedir confirmação
- **Fase 3 — Refatoração:** Reestruturar para o padrão MVC, validar que funciona

Criar arquivos de referência em Markdown que forneçam à skill o conhecimento necessário para executar as 3 fases. Os arquivos devem cobrir **obrigatoriamente** as seguintes áreas de conhecimento:

| Área de conhecimento | O que deve conter |
|---|---|
| Análise de projeto | Heurísticas para detecção de linguagem, framework, banco de dados e mapeamento de arquitetura |
| Catálogo de anti-patterns | Anti-patterns com sinais de detecção e classificação de severidade |
| Template de relatório | Formato padronizado do relatório de auditoria (Fase 2) |
| Guidelines de arquitetura | Regras do padrão MVC alvo (camadas Models, Views/Routes e Controllers, responsabilidades de cada uma) |
| Playbook de refatoração | Padrões concretos de transformação para cada anti-pattern (com exemplos de código) |

> **Nota:** Você tem liberdade para organizar os arquivos de referência como preferir — pode usar os nomes e a quantidade de arquivos que fizer sentido para sua skill. O importante é que todas as 5 áreas de conhecimento estejam cobertas. O nome da skill (`refactor-arch`) e o arquivo `SKILL.md` são obrigatórios e não devem ser alterados. O path da skill segue a convenção da ferramenta escolhida (no Claude Code, por exemplo, é `.claude/skills/refactor-arch/`).

**Requisitos da skill:**

- Deve ser agnóstica de tecnologia — deve funcionar corretamente nos 3 projetos fornecidos, independente da stack ou nível de organização
- O catálogo de anti-patterns deve conter no mínimo 8 anti-patterns com severidade distribuída (CRITICAL, HIGH, MEDIUM, LOW)
- O catálogo deve incluir detecção de APIs deprecated — identificar uso de APIs obsoletas e recomendar o equivalente moderno
- O playbook deve ter no mínimo 8 padrões de transformação com exemplos de código antes/depois
- A Fase 2 deve pausar e pedir confirmação antes de modificar qualquer arquivo
- A Fase 3 deve validar o resultado (boot da aplicação + endpoints funcionando)

### 3. Execução da Skill

Execute sua skill nos 3 projetos e valide que ela funciona em todas as stacks.

#### Projeto 1 — code-smells-project (Python/Flask)

Invocar a skill no Claude Code:

```bash
claude "/refactor-arch"
```

> **Nota:** O comando acima é o exemplo com Claude Code. Se você estiver usando Gemini CLI ou Codex, utilize o comando equivalente para invocar uma skill na sua ferramenta.

- Verificar que a Fase 1 detecta corretamente a stack e imprime o resumo
- Verificar que a Fase 2 encontra no mínimo 5 dos problemas documentados na sua análise manual
- Confirmar a execução da Fase 3
- Verificar que a Fase 3:
  - Cria a estrutura de diretórios baseada em MVC
  - A aplicação inicia sem erros
  - Os endpoints originais continuam respondendo
- Salvar o relatório de auditoria (output da Fase 2) em `reports/audit-project-1.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 2 — ecommerce-api-legacy (Node.js/Express)

Prove que sua skill é reutilizável em outro projeto de backend, mas com stack diferente.

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `ecommerce-api-legacy/`
- Invocar a skill:

```bash
cd ../ecommerce-api-legacy
claude "/refactor-arch"
```

- Verificar que as 3 fases executam corretamente neste projeto
- Salvar o relatório em `reports/audit-project-2.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 3 — task-manager-api (Python/Flask)

Agora o teste com um projeto Python/Flask que já possui alguma organização de camadas (models, routes, services, utils).

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `task-manager-api/`
- Invocar a skill:

```bash
cd ../task-manager-api
claude "/refactor-arch"
```

- Verificar que:
  - A Fase 1 detecta corretamente Python/Flask como stack e identifica o domínio de Task Manager
  - A Fase 2 identifica problemas mesmo em um projeto parcialmente organizado
  - A Fase 3 melhora a estrutura sem quebrar a aplicação (todos os endpoints devem continuar respondendo)
- Salvar o relatório em `reports/audit-project-3.md`
- Commitar o código refatorado do projeto no repositório

> **Nota:** Este projeto já possui alguma separação de camadas, mas isso não significa que a arquitetura está adequada. A skill deve identificar tanto problemas de código (segurança, performance, qualidade) quanto oportunidades de melhoria arquitetural. Se houver mudanças estruturais necessárias, a skill deve propô-las e executá-las.

#### Validação

Para cada projeto refatorado, valide o seguinte checklist:

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente
```

> **Dica:** Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Entregável

Repositório público no GitHub (fork do repositório base) contendo:

- Skill completa em `.claude/skills/refactor-arch/` (dentro dos 3 projetos)
- Código refatorado dos 3 projetos (resultado da execução da Fase 3, commitado no repositório)
- Relatórios de auditoria em `reports/` (3 arquivos)
- `README.md` atualizado

### Estrutura do repositório

Faça um fork do repositório base contendo os três projetos com code smells.

> **Nota:** A estrutura abaixo usa Claude Code como exemplo (`.claude/skills/`). Se estiver usando outra ferramenta, adapte os caminhos conforme a convenção dela.

```
desafio-skills/
├── README.md                              # Sua documentação
│
├── code-smells-project/                   # Projeto 1 — Python/Flask (API de E-commerce)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← SUA SKILL AQUI
│   │           ├── SKILL.md
│   │           └── (arquivos de referência)
│   ├── app.py
│   ├── controllers.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
│
├── ecommerce-api-legacy/                  # Projeto 2 — Node.js/Express (LMS API com checkout)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── src/
│   │   ├── app.js
│   │   ├── AppManager.js
│   │   └── utils.js
│   ├── api.http
│   └── package.json
│
├── task-manager-api/                      # Projeto 3 — Python/Flask (API de Task Manager)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
└── reports/                               # Relatórios gerados
    ├── audit-project-1.md                 # Saída da Fase 2 no projeto 1
    ├── audit-project-2.md                 # Saída da Fase 2 no projeto 2
    └── audit-project-3.md                 # Saída da Fase 2 no projeto 3
```

**O que você vai criar:**

- `.claude/skills/refactor-arch/` — A skill completa (SKILL.md + arquivos de referência)
- Código refatorado dos 3 projetos — resultado da execução da Fase 3, commitado no repositório
- `reports/audit-project-{1,2,3}.md` — Relatório de auditoria de cada projeto
- `README.md` — Documentação do seu processo

**O que já vem pronto:**

- `code-smells-project/` — API de E-commerce Python/Flask com code smells intencionais
- `ecommerce-api-legacy/` — LMS API Node.js/Express (com fluxo de checkout) e problemas de implementação
- `task-manager-api/` — API de Task Manager Python/Flask com organização parcial e problemas de segurança/qualidade

> **Dica:** Cada projeto contém problemas intencionais de diferentes severidades (CRITICAL, HIGH, MEDIUM, LOW), incluindo falhas de segurança, violações arquiteturais e problemas de qualidade de código. Parte do desafio é identificá-los por conta própria através da análise manual do código.

### README.md deve conter

**A) Seção "Análise Manual":**

- Lista dos problemas identificados manualmente em cada projeto
- Classificação por severidade
- Justificativa de por que cada problema é relevante

**B) Seção "Construção da Skill":**

- Decisões de design: como estruturou o SKILL.md e os arquivos de referência
- Quais anti-patterns incluiu no catálogo e por quê
- Como garantiu que a skill é agnóstica de tecnologia
- Desafios encontrados e como resolveu

**C) Seção "Resultados":**

- Resumo dos relatórios de auditoria dos 3 projetos (quantos findings por severidade em cada)
- Comparação antes/depois da estrutura de cada projeto
- Checklist de validação preenchido para cada projeto
- Screenshots ou logs mostrando as aplicações rodando após refatoração
- Observações sobre como a skill se comportou em stacks diferentes

**D) Seção "Como Executar":**

- Pré-requisitos (a ferramenta escolhida — Claude Code, Gemini CLI ou Codex — instalada e configurada)
- Comandos para executar a skill em cada projeto
- Como validar que a refatoração funcionou

### Ordem de execução sugerida

**1. Analisar os projetos manualmente**

Leia o código dos três projetos e documente os problemas encontrados.

**2. Criar a skill**

Escreva o SKILL.md e os arquivos de referência.

**3. Executar nos 3 projetos**

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.

**4. Iterar**

Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Critérios de Aceite

A skill deve atingir os seguintes mínimos em **todos os 3 projetos**:

| Critério | Requisito |
|---|---|
| Fase 1 detecta stack corretamente | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 encontra >= 5 findings | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 inclui pelo menos 1 CRITICAL ou HIGH | OBRIGATÓRIO (3/3 projetos) |
| Fase 3 aplicação funciona após refatoração | OBRIGATÓRIO (3/3 projetos) |

**IMPORTANTE:** Todos os critérios devem ser atingidos nos 3 projetos, não apenas em um!

> **Sobre o projeto 3 (task-manager-api):** Este projeto já possui alguma organização. "aplicação funciona" significa que a API inicia sem erros e todos os endpoints continuam respondendo corretamente.

## A) Análise Manual

### Projeto 1 — `code-smells-project/`

- **[CRITICAL] Execução arbitrária de SQL sem autenticação**: o endpoint `POST /admin/query` executa SQL recebido do cliente em `app.py`, permitindo leitura, alteração ou destruição completa do banco. Esse é o risco mais grave porque compromete confidencialidade, integridade e disponibilidade.
- **[HIGH] Senhas em texto puro e expostas pela API**: o schema e os seeds armazenam `senha` sem hash em `database.py`, e os serializers em `models.py` retornam esse campo nas respostas. O problema é relevante porque expõe credenciais imediatamente e inviabiliza qualquer requisito mínimo de segurança.
- **[MEDIUM] Pedidos sem integridade referencial forte**: `criar_pedido()` aceita `usuario_id` sem validar a existência do usuário, e as tabelas `pedidos`/`itens_pedido` em `database.py` não definem foreign keys. Isso é relevante porque abre espaço para registros órfãos e relatórios inconsistentes.
- **[MEDIUM] Conexão SQLite global compartilhada**: `database.py` mantém uma conexão singleton com `check_same_thread=False`, o que mistura estado global com acesso concorrente. O impacto aparece em manutenção e confiabilidade, especialmente quando a aplicação cresce ou recebe requisições paralelas.
- **[LOW] Validações duplicadas em controllers**: as regras de criação e atualização de produto são repetidas em `controllers.py`, com listas e mensagens muito parecidas em `criar_produto()` e `atualizar_produto()`. Isso é relevante porque aumenta custo de manutenção e favorece divergência entre fluxos equivalentes.
- **[LOW] Logging e notificações improvisadas com `print()`**: `controllers.py` usa `print()` para logs operacionais, erros e até “envio” de email/SMS/push. O problema é de baixa severidade, mas reduz legibilidade, observabilidade e dificulta trocar a implementação por serviços reais.

### Projeto 2 — `ecommerce-api-legacy/`

- **[CRITICAL] Rotas administrativas e destrutivas sem autenticação/autorização**: `AppManager.js` expõe `GET /api/admin/financial-report` e `DELETE /api/users/:id` sem qualquer proteção. Isso é crítico porque qualquer cliente pode acessar dados sensíveis e remover usuários.
- **[CRITICAL] Segredos hardcoded e dados sensíveis de pagamento em logs**: `utils.js` contém credenciais e chave do gateway no código, enquanto `AppManager.js` loga o cartão e a chave do gateway durante o checkout. O achado é relevante porque combina vazamento de segredo com exposição de dados financeiros.
- **[MEDIUM] Checkout sem transação atômica**: o fluxo grava matrícula, pagamento e auditoria em passos independentes dentro de `AppManager.js`. Isso é relevante porque uma falha intermediária deixa o banco em estado parcial, com inconsistência entre pagamento e matrícula.
- **[MEDIUM] Classe concentradora de responsabilidades**: `AppManager.js` acumula schema, seed, regras de checkout, relatório financeiro e rotas HTTP. O problema importa porque dificulta testes, manutenção e evolução do sistema, caracterizando uma “God Class”.
- **[LOW] Contrato da API pouco claro por nomes abreviados**: o checkout usa campos como `usr`, `eml`, `pwd`, `c_id` e `card` em `AppManager.js`. Isso é relevante em qualidade porque reduz legibilidade, piora a ergonomia da API e aumenta chance de uso incorreto.
- **[LOW] Respostas HTTP inconsistentes e mensagens informais**: a mesma API mistura `send("Bad Request")`, `send("Erro DB")`, `json({ msg: "Sucesso" })` e até a mensagem “ficaram sujos no banco” em `AppManager.js`. É um problema de baixa severidade, mas afeta padronização, consumo por clientes e profissionalismo do contrato.

### Projeto 3 — `task-manager-api/`

- **[CRITICAL] Autenticação falsa e rotas sem proteção real**: `user_routes.py` devolve um token fake no login e as rotas de usuários, tasks e relatórios não validam autenticação/autorização. Isso é crítico porque qualquer cliente consegue operar recursos sensíveis sem controle de acesso.
- **[HIGH] Armazenamento e exposição inseguros de senha**: `models/user.py` usa MD5 para senha e o método `to_dict()` inclui o hash nas respostas, sendo reutilizado em `user_routes.py`. O problema é altamente relevante porque enfraquece o armazenamento de credenciais e ainda vaza esse dado pela API.
- **[MEDIUM] Performance ruim por N+1 e ausência de paginação**: `task_routes.py` lista todas as tasks e, dentro do loop, consulta usuário e categoria individualmente. Isso é relevante porque degrada desempenho conforme o volume cresce e torna o endpoint pouco escalável.
- **[MEDIUM] Criação automática de schema no boot da aplicação**: `app.py` executa `db.create_all()` ao importar/subir a aplicação. O achado importa porque mistura inicialização com runtime, dificulta migrações controladas e torna o deploy menos previsível.
- **[LOW] Regras e constantes duplicadas em vários pontos**: validações de `status`, `priority`, `title` e cálculo de `overdue` aparecem repetidas em `task_routes.py`, `models/task.py` e `utils/helpers.py`. Isso é relevante porque aumenta ruído e facilita inconsistência entre camadas.
- **[LOW] Código morto e imports não utilizados**: `utils/helpers.py` concentra várias funções e constantes pouco ou nada reaproveitadas, enquanto módulos como `app.py`, `task_routes.py` e `user_routes.py` importam bibliotecas sem uso efetivo. É um problema de baixa severidade, mas reduz clareza e indica falta de organização.

### Conformidade do requisito mínimo da análise manual

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Atende ao mínimo exigido? |
|---|---:|---:|---:|---:|---:|---|
| `code-smells-project` | 1 | 1 | 2 | 2 | 6 | Sim |
| `ecommerce-api-legacy` | 2 | 0 | 2 | 2 | 6 | Sim |
| `task-manager-api` | 1 | 1 | 2 | 2 | 6 | Sim |

Critério atendido em todos os projetos:

- mínimo de `5 problemas` documentados por projeto;
- mínimo de `1 problema` com severidade `CRITICAL` ou `HIGH`;
- mínimo de `2 problemas` com severidade `MEDIUM`;
- mínimo de `2 problemas` com severidade `LOW`.

## B) Construção da Skill

### Decisões de design

- Estruturei a skill `refactor-arch` em 3 fases sequenciais no `SKILL.md`: análise, auditoria e refatoração com validação. Isso força o agente a primeiro entender a codebase, depois produzir evidência auditável e só então editar arquivos.
- Separei o conhecimento em arquivos de referência especializados para evitar um `SKILL.md` monolítico. Cada documento cobre uma responsabilidade clara: heurísticas de análise, catálogo de anti-patterns, template de auditoria, guidelines MVC, playbook de refatoração e checklist de validação.
- Mantive o `app.py`/entry point como composição final do projeto refatorado, mas deixei a skill livre para adaptar nomes e estruturas conforme a stack. O objetivo é separar responsabilidades, não impor uma convenção rígida de arquivos.
- A saída do terminal foi desenhada para espelhar o fluxo do CLI do desafio: `PHASE 1`, `PHASE 2`, pausa obrigatória com confirmação humana, e `PHASE 3` com estrutura final e validação.

### Anti-patterns incluídos e por quê

- Incluí anti-patterns de arquitetura como `God Class / God Module`, `Business Logic in Routes / Controllers` e `Data Access from HTTP Layer` porque são sinais diretos de quebra de MVC.
- Incluí riscos de segurança como `Hardcoded Secrets`, `Injection Risk`, `Missing Authentication / Authorization` e `Weak Password Storage` porque aparecem com frequência em projetos legados e têm impacto crítico.
- Incluí problemas de manutenção e evolução como `Global Mutable State`, `Duplicated Validation`, `Broad Exception Handling`, `Dead Code` e `Inconsistent API Contract` porque costumam impedir refatorações seguras.
- Adicionei `Deprecated API Usage` explicitamente para atender ao requisito do desafio e para forçar a skill a apontar equivalentes modernos quando encontrar APIs legadas.

### Como garanti que a skill é agnóstica de tecnologia

- As heurísticas de análise foram descritas por sinais de linguagem, framework, persistência e arquitetura, em vez de dependerem de uma única stack.
- O catálogo de anti-patterns foi definido em termos de comportamento e responsabilidade arquitetural, e não apenas de sintaxe Python ou Node.js.
- O playbook traz exemplos concretos em mais de uma linguagem e orienta adaptações por ecossistema, permitindo aplicar o mesmo raciocínio a Flask, Express e stacks similares.
- Os guidelines MVC focam em camadas e fluxo de dependência, não em nomes fixos de arquivos. Isso permitiu que a skill fosse copiada para os 3 projetos do desafio sem alterar sua lógica central.

### Desafios encontrados e como resolvi

- O principal desafio foi equilibrar generalidade com acionabilidade. Para resolver isso, dividi a skill em arquivos curtos e especializados, evitando instruções genéricas demais.
- Outro desafio foi garantir a pausa obrigatória antes da refatoração. Resolvi isso deixando a pergunta de confirmação explicitamente escrita no `SKILL.md` e no template de auditoria.
- Houve também um ajuste na apresentação da `Fase 2`: a saída inicial não trazia o prefixo `PHASE 2`. Corrigi o template da auditoria para imprimir esse cabeçalho de forma padronizada.
- Durante a execução real no `code-smells-project`, a criação automática dos arquivos da refatoração falhou na primeira tentativa. Corrigi a abordagem, criei a estrutura `src/` manualmente e validei o resultado com diagnósticos e smoke tests HTTP.

## C) Resultados

### Resumo dos relatórios de auditoria

| Projeto | Status | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---:|---:|---:|---:|---:|
| `code-smells-project` | Executado e refatorado | 4 | 2 | 2 | 2 | 10 |
| `ecommerce-api-legacy` | Executado e refatorado | 2 | 1 | 2 | 2 | 7 |
| `task-manager-api` | Executado e refatorado | 1 | 2 | 2 | 2 | 7 |

> Observação: os relatórios persistidos da Fase 2 foram gerados em `reports/audit-project-1.md`, `reports/audit-project-2.md` e `reports/audit-project-3.md`.

### Comparação antes/depois da estrutura

**Projeto 1 — `code-smells-project`**

- Antes:

```text
code-smells-project/
├── app.py
├── controllers.py
├── models.py
├── database.py
└── requirements.txt
```

- Depois:

```text
code-smells-project/
├── app.py
├── src/
│   ├── config/settings.py
│   ├── controllers/
│   │   ├── admin_controller.py
│   │   ├── order_controller.py
│   │   ├── product_controller.py
│   │   ├── system_controller.py
│   │   └── user_controller.py
│   ├── middlewares/error_handler.py
│   ├── models/
│   │   ├── database.py
│   │   ├── order_model.py
│   │   ├── product_model.py
│   │   └── user_model.py
│   ├── routes/api_routes.py
│   └── app.py
└── requirements.txt
```

**Projeto 2 — `ecommerce-api-legacy`**

- Antes:

```text
ecommerce-api-legacy/
├── src/
│   ├── app.js
│   ├── AppManager.js
│   └── utils.js
├── api.http
└── package.json
```

- Depois:

```text
ecommerce-api-legacy/
├── src/
│   ├── config/settings.js
│   ├── controllers/apiController.js
│   ├── lib/
│   │   ├── database.js
│   │   └── errors.js
│   ├── models/
│   │   ├── courseModel.js
│   │   ├── enrollmentModel.js
│   │   └── userModel.js
│   ├── routes/apiRoutes.js
│   ├── services/checkoutService.js
│   ├── app.js
│   └── server.js
├── api.http
└── package.json
```

**Projeto 3 — `task-manager-api`**

- Antes:

```text
task-manager-api/
├── app.py
├── database.py
├── seed.py
├── requirements.txt
├── models/
├── routes/
├── services/
└── utils/
```

- Depois:

```text
task-manager-api/
├── app.py
├── database.py
├── seed.py
├── requirements.txt
├── config/
│   ├── __init__.py
│   └── settings.py
├── controllers/
│   ├── __init__.py
│   ├── report_controller.py
│   ├── system_controller.py
│   ├── task_controller.py
│   └── user_controller.py
├── middlewares/
│   ├── __init__.py
│   ├── auth.py
│   └── error_handler.py
├── models/
│   ├── __init__.py
│   ├── category.py
│   ├── task.py
│   └── user.py
├── routes/
│   ├── __init__.py
│   ├── report_routes.py
│   ├── task_routes.py
│   └── user_routes.py
├── services/
│   ├── __init__.py
│   └── notification_service.py
└── utils/
    ├── __init__.py
    └── helpers.py
```

### Checklist de validação

**Projeto 1 — `code-smells-project`**

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente
```

**Projeto 2 — `ecommerce-api-legacy`**

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente
```

**Projeto 3 — `task-manager-api`**

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente
```

### Logs da aplicação rodando após refatoração

Os três projetos refatorados foram executados com banco novo, e **todas as rotas da versão original** foram chamadas, além de casos de segurança que a refatoração deveria bloquear. Nenhum dos logs teve traceback.

**Projeto 1 — `code-smells-project` (Flask): 24/24 verificações OK**

```text
==================================================
SERVIDOR INICIADO
Rodando em http://127.0.0.1:5101
==================================================
OK  GET    /                                      -> 200
OK  GET    /health                                -> 200
OK  GET    /produtos                              -> 200
OK  GET    /produtos/busca?q=a                    -> 200
OK  GET    /produtos/1                            -> 200
OK  POST   /produtos                              -> 201
OK  PUT    /produtos/11                           -> 200
OK  GET    /usuarios                              -> 200
OK  GET    /usuarios/1                            -> 200
OK  POST   /usuarios                              -> 201
OK  POST   /login                                 -> 200
OK  POST   /pedidos                               -> 201
OK  GET    /pedidos                               -> 200
OK  GET    /pedidos/usuario/1                     -> 200
OK  PUT    /pedidos/1/status                      -> 200
OK  GET    /relatorios/vendas                     -> 200
OK  DELETE /produtos/11                           -> 200
-- segurança
OK  POST   /admin/query                           -> 403  sem token deve negar
OK  POST   /admin/reset-db                        -> 403  sem token deve negar
OK  POST   /admin/query                           -> 200  com token
OK  POST   /admin/query                           -> 400  só SELECT
OK  GET    /produtos/busca?q=' OR 1=1--           -> 200  injeção na busca: 0 resultados
OK  POST   /login                                 -> 401  injeção no login
OK  GET    /usuarios/1                            -> 200  senha não exposta

24/24 verificações OK
```

**Projeto 2 — `ecommerce-api-legacy` (Express): 9/9 verificações OK**

```text
Frankenstein LMS rodando na porta 3101...
OK  GET    /                                      -> 200
OK  GET    /health                                -> 200
OK  POST   /api/checkout                          -> 200  sucesso (corpo do api.http)
    {"msg": "Sucesso", "enrollment_id": 2}
OK  POST   /api/checkout                          -> 400  senha fraca recusada pela nova validação
OK  POST   /api/checkout                          -> 400  payload incompleto
OK  GET    /api/admin/financial-report            -> 403  sem token deve negar
OK  GET    /api/admin/financial-report            -> 200  com token
OK  DELETE /api/users/1                           -> 403  sem token deve negar
OK  DELETE /api/users/1                           -> 200  com token

9/9 verificações OK
```

A regra de recusa de cartão foi mantida. Com senha válida e cartão iniciado em 5, a resposta é `{"success":false,"message":"Pagamento recusado"}` com HTTP 400. O número do cartão não aparece mais no log do servidor.

**Projeto 3 — `task-manager-api` (Flask + SQLAlchemy): 28/28 verificações OK**

```text
OK  GET    /                                      -> 200
OK  GET    /health                                -> 200
OK  GET    /tasks                                 -> 401  sem token deve negar
OK  POST   /login                                 -> 200  admin do seed (token emitido, hash não exposto)
OK  POST   /login                                 -> 401  senha errada
OK  GET    /tasks                                 -> 200
OK  GET    /tasks/1                               -> 200
OK  POST   /tasks                                 -> 201
OK  PUT    /tasks/11                              -> 200
OK  GET    /tasks/search?q=smoke                  -> 200
OK  GET    /tasks/stats                           -> 200
OK  DELETE /tasks/11                              -> 200
OK  GET    /users                                 -> 200
OK  GET    /users/1                               -> 200
OK  POST   /users                                 -> 201
OK  PUT    /users/4                               -> 200
OK  GET    /users/1/tasks                         -> 200
OK  DELETE /users/4                               -> 200
OK  GET    /reports/summary                       -> 200
OK  GET    /reports/user/1                        -> 200
OK  GET    /categories                            -> 200
OK  POST   /categories                            -> 201
OK  PUT    /categories/5                          -> 200
OK  DELETE /categories/5                          -> 200
-- papéis
OK  POST   /login                                 -> 200  usuário comum
OK  GET    /users                                 -> 403  usuário comum não lista usuários
OK  GET    /reports/summary                       -> 403
OK  GET    /tasks                                 -> 401  token forjado

28/28 verificações OK
```

### Observações sobre o comportamento da skill em stacks diferentes

- Em `code-smells-project` a skill funcionou melhor em um monólito Flask pequeno, porque a separação para `config`, `models`, `controllers`, `routes` e `middlewares` era bastante direta.
- Em `ecommerce-api-legacy` a transformação principal foi quebrar a `AppManager` em camadas explícitas, extraindo configuração, acesso a dados, regras de checkout e rotas sem perder o fluxo original do sistema.
- Em `task-manager-api` a skill atuou mais como endurecimento arquitetural do que como reescrita total, adicionando autenticação real, `controllers`, `middlewares`, `config` e correções de segurança/performance sobre uma base já parcialmente organizada.
- A principal diferença entre stacks apareceu no tipo de ajuste necessário: no Express o ganho maior veio da decomposição do monólito; no Flask parcialmente organizado, o ganho maior veio da consolidação de responsabilidades e da remoção de fragilidades de segurança.

## D) Como Executar

### Pré-requisitos

- Ferramenta escolhida instalada e configurada. Neste repositório, o desenvolvimento e a execução foram realizados com **OpenAI Codex**, mantendo a estrutura compatível com o formato de skills do **Claude Code** usado como referência no enunciado.
- A convenção de skills disponível no projeto: `.claude/skills/refactor-arch/`.
- Dependências do projeto-alvo instaláveis via `pip` ou `npm`, conforme a stack.
- Ambiente local com Python 3 para os projetos Flask e Node.js para o projeto Express.

### Comandos para executar a skill

**Projeto 1 — `code-smells-project`**

```bash
cd code-smells-project
claude "/refactor-arch"
```

**Projeto 2 — `ecommerce-api-legacy`**

```bash
cd ecommerce-api-legacy
claude "/refactor-arch"
```

**Projeto 3 — `task-manager-api`**

```bash
cd task-manager-api
claude "/refactor-arch"
```

### Como subir cada aplicação refatorada

**Projeto 1 — `code-smells-project`** (porta 5000)

```bash
cd code-smells-project
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export ADMIN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(16))')"   # libera /admin/*
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
.venv/bin/python app.py
```

Rotas administrativas exigem o header `X-Admin-Token: $ADMIN_TOKEN`. Variáveis opcionais: `FLASK_PORT`, `FLASK_HOST`, `DB_PATH` e `FLASK_DEBUG`.

**Projeto 2 — `ecommerce-api-legacy`** (porta 3000)

```bash
cd ecommerce-api-legacy
npm ci
export ADMIN_TOKEN="<um-token-forte>"   # libera /api/admin/* e DELETE /api/users/:id
npm start
```

Rotas administrativas exigem o header `X-Admin-Token`. Variáveis opcionais: `PORT`, `DB_PATH` (padrão: banco em memória), `PAYMENT_GATEWAY_PUBLIC_KEY` e `SMTP_USER`. As requisições de exemplo estão em `api.http`.

**Projeto 3 — `task-manager-api`** (porta 5000)

```bash
cd task-manager-api
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
.venv/bin/python seed.py      # cria usuários, categorias e tasks de exemplo
.venv/bin/python app.py
```

Faça login com `POST /login` (`{"email": "joao@email.com", "password": "1234"}`, admin do seed) e envie o token em `Authorization: Bearer <token>`. Sem `SECRET_KEY`, o processo gera uma chave aleatória e os tokens deixam de valer ao reiniciar. Variáveis opcionais: `DATABASE_URL`, `FLASK_PORT`, `TOKEN_MAX_AGE_SECONDS` e `SMTP_*`.

### Como validar que a refatoração funcionou

- Confirmar que a Fase 1 detecta corretamente linguagem, framework, domínio e volume da codebase.
- Conferir que a Fase 2 produz relatório com severidade, arquivo e linhas exatas, e pausa antes de editar qualquer arquivo.
- Após a Fase 3, verificar se a estrutura final segue MVC, com configuração, models, routes/views, controllers e tratamento de erro centralizado.
- Subir a aplicação localmente e executar smoke tests nos endpoints principais, como `/`, `/health`, login e ao menos um endpoint de leitura/escrita de negócio.
- Preencher o checklist de validação do projeto e registrar logs ou screenshots da aplicação rodando.

## Referências

- [Claude Code: Skills](https://docs.anthropic.com/en/docs/claude-code/skills) — Documentação oficial sobre como criar e estruturar Skills
- [Claude Code: Overview](https://docs.anthropic.com/en/docs/claude-code/overview) — Visão geral do Claude Code e suas capacidades
- [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Guia completo da Anthropic sobre construção de Skills
- [Equipping Agents for the Real World with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills) — Blog oficial da Anthropic sobre Agent Skills

---

## Dicas Finais

- **Comece pela análise manual** — entender os problemas profundamente é essencial para criar uma skill que os detecte.
- **O SKILL.md é um prompt** — ele instrui o agente sobre o que fazer, enquanto os arquivos de referência fornecem o conhecimento de domínio.
- **Seja específico nos sinais de detecção** — "código ruim" não ajuda; "query SQL dentro de loop for" é acionável.
- **Teste incrementalmente** — não tente criar a skill perfeita de primeira.
- **A skill deve ser copiável** — se ela só funciona em um projeto específico, está acoplada demais. Teste nos 3 projetos para validar.
- **Projetos diferentes exigem adaptação** — a Fase 3 de um projeto já parcialmente organizado não vai ter as mesmas transformações de um monolito. Sua skill deve se adaptar ao contexto.
- **Pedir confirmação na Fase 2 é obrigatório** — o humano deve revisar o relatório antes de qualquer modificação.
- **Consulte as referências do curso** — revise a documentação oficial da ferramenta escolhida e os materiais das aulas para relembrar a estrutura e anatomia de uma skill.

## Observação Final

- Esta skill foi desenvolvida e executada com o **OpenAI Codex** ao longo deste trabalho.
- A estrutura também foi deixada preparada para execução no **Claude Code**, com a convenção `.claude/skills/refactor-arch/`, porque o enunciado e os exemplos de avaliação apresentados no desafio usam o Claude como referência.
