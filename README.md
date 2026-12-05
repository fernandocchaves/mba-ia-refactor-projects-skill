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
- **Correção pós-revisão (controle de acesso parcial):** na primeira execução, o finding HIGH "Rotas sensíveis sem controle de acesso" do `audit-project-1.md` foi corrigido só nos dois endpoints `/admin/*`, com um `X-Admin-Token` estático. `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status` e `GET /relatorios/vendas` continuavam respondendo `200` sem credencial. A causa estava na skill: o playbook não tinha um padrão de autenticação e o catálogo não tratava proteção parcial como sinal do anti-pattern. Para resolver isso:
  - acrescentei ao `refactoring-playbook.md` o **padrão 13 — Middleware de autenticação e autorização centralizado (deny-by-default)**. Ele tem três passos: matriz rota → política montada a partir da auditoria, enforcement único em `before_request`/`app.use` e validação 401/403/2xx por rota protegida. Também traz um anti-exemplo explícito ("proteger só `/admin/*` não resolve o finding");
  - o `anti-pattern-catalog.md` passou a listar a proteção parcial e o login sem credencial como sinais de detecção;
  - o `SKILL.md` e o `validation-checklist.md` passaram a exigir que todas as rotas citadas no finding sejam cobertas e comprovadas;
  - restaurei o código legado do `code-smells-project` a partir do commit inicial e rodei a skill de novo, nas três fases. A Fase 2 agora lista cada rota exposta no finding HIGH, e a Fase 3 aplicou o padrão 13 em todas elas. Os resultados estão nas seções abaixo.
- **Cobertura arquitetural e consistência entre os 3 relatórios (mesma iteração):** ao revisar a reexecução, encontrei três problemas na skill. Os relatórios quase não tinham findings de arquitetura MVC (God Class, regra de negócio e SQL na camada HTTP), embora o enunciado defina severidade a partir de MVC/SOLID. As severidades divergiam do catálogo. E os relatórios 2 e 3 não seguiam o template (faltavam os separadores e a pergunta de confirmação). Para corrigir:
  - o `SKILL.md` passou a exigir, na Fase 2, que os itens 1, 2, 3 e 9 do catálogo (God Class, Business Logic in Routes, Data Access from HTTP Layer, Global Mutable State) sejam sempre avaliados, que a severidade padrão do catálogo seja usada (ou a divergência justificada no `Impact`) e que findings de autenticação listem cada rota afetada;
  - o catálogo ganhou o item 16, **Magic Numbers / Hardcoded Business Rules** (LOW), que o enunciado cita como exemplo de LOW;
  - reexecutei as Fases 1 e 2 dos três projetos sobre o código legado do commit inicial (`git archive 6d1ce62`, sem tocar no working tree) e regerei os três relatórios no template;
  - cruzei cada finding novo com o código já refatorado. O que não estava resolvido entrou numa Fase 3 incremental, descrita a seguir. Nos projetos 2 e 3, a estrutura MVC da primeira execução foi mantida e só os pontos pendentes foram corrigidos;
  - **Projeto 2:**
    - autenticação passou para um middleware declarado por rota, com 401 para credencial ausente ou inválida;
    - checkout com email já cadastrado passou a exigir a senha da conta, e acabou a senha padrão;
    - transações foram serializadas: antes, 4 de 5 checkouts simultâneos falhavam com `SQLITE_ERROR: cannot start a transaction within a transaction`;
    - o controller não abre mais transação;
    - o contrato ganhou nomes descritivos (mantendo os aliases legados) e envelope `{ success, message, data }`;
    - magic numbers viraram constantes e a configuração morta foi removida;
  - **Projeto 3:**
    - qualquer pessoa conseguia se cadastrar como `admin` via `POST /users` (CRITICAL); isso foi fechado;
    - usuário comum não altera nem remove task de outro usuário;
    - CORS ficou configurável e fechado por padrão;
    - hashes MD5 legados são migrados no login;
    - senha mínima subiu para 8 caracteres;
    - o estado global do serviço de notificação foi removido;
    - entradas inválidas respondem 400 em vez de 500;
    - `datetime.utcnow()` foi substituído (deprecated desde o Python 3.12) e `Model.query` (API legada) virou `db.select`;
    - a regra de atraso ficou com uma única fonte;
    - categorias ganharam módulo próprio;
    - entrou paginação opcional;
    - datas passaram a sair em ISO 8601;
    - dependências mortas foram removidas e o `flask-cors` subiu de 4.0.0 para 6.0.1 (vulnerabilidades conhecidas);
    - 404/405 deixaram de virar 500.
- **Correção pós-revisão (cache sem limite no Projeto 2):** o finding HIGH de estado global do `audit-project-2.md` recomendava um cache escopado "com limite/TTL", mas a Fase 3 só trocou o `globalCache` de módulo por um `new Map()` criado em `createApp` (`src/app.js:17`). O `checkoutService` gravava uma chave `last_checkout_<userId>` por comprador e nunca removia nada, então o cache continuava crescendo sem teto, e o único consumidor era `cache.size` no `/health`. A causa estava de novo na skill: o padrão 8 do playbook usava literalmente `this.cache = new Map()` como "depois". Para resolver isso:
  - reescrevi o **padrão 8 do `refactoring-playbook.md`** com uma regra de decisão: primeiro procurar leituras reais do cache; cache só escrito (ou do qual só se lê `size`/`len`) é estado morto e deve ser **removido**; cache lido de fato vira um `BoundedCache` com `maxEntries` e `ttlMs` vindos da config (ou `cachetools.TTLCache` em Python). O padrão deixa explícito que mover um `Map` sem limite para o composition root não resolve o finding;
  - o `anti-pattern-catalog.md` (item 9, Global Mutable State) ganhou dois sinais de detecção: cache sem teto nem TTL mesmo quando injetado, e cache só escrito;
  - o `validation-checklist.md` passou a exigir evidência de remoção ou de limite (teste de evicção) quando o finding envolve cache;
  - no `ecommerce-api-legacy`, apliquei o caso "cache só escrito": removi o `Map` de `src/app.js`, a escrita em `services/checkoutService.js` e o campo `cacheKeys` do `/health` (que não existia na API original). O smoke test ganhou uma verificação de que o `/health` não expõe mais estado de cache, e `grep -rn cache src/` não retorna nada.

## C) Resultados

### Resumo dos relatórios de auditoria

| Projeto | Status | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---:|---:|---:|---:|---:|
| `code-smells-project` | Executado e refatorado (reexecutado após revisão) | 6 | 3 | 4 | 3 | 16 |
| `ecommerce-api-legacy` | Executado e refatorado (auditoria reexecutada + Fase 3 incremental) | 4 | 4 | 5 | 5 | 18 |
| `task-manager-api` | Executado e refatorado (auditoria reexecutada + Fase 3 incremental) | 4 | 3 | 7 | 4 | 18 |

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
├── app.py                      # entry point
├── src/
│   ├── app.py                  # composition root (create_app)
│   ├── config/settings.py
│   ├── controllers/
│   │   ├── admin_controller.py
│   │   ├── order_controller.py
│   │   ├── product_controller.py
│   │   ├── system_controller.py
│   │   └── user_controller.py
│   ├── middlewares/
│   │   ├── auth.py             # token assinado + before_request deny-by-default
│   │   └── error_handler.py
│   ├── models/
│   │   ├── database.py
│   │   ├── order_model.py
│   │   ├── product_model.py
│   │   └── user_model.py
│   ├── routes/                 # um blueprint por domínio, política @access em cada rota
│   │   ├── admin_routes.py
│   │   ├── order_routes.py
│   │   ├── product_routes.py
│   │   ├── system_routes.py
│   │   └── user_routes.py
│   └── services/notification_service.py
└── requirements.txt
```

Matriz de acesso aplicada (padrão 13 do playbook). O boot falha se alguma rota registrada não declarar política:

| Rota | Política |
|---|---|
| `GET /`, `GET /health`, `GET /produtos`, `GET /produtos/busca`, `GET /produtos/<id>`, `POST /usuarios`, `POST /login` | pública |
| `POST /pedidos` | autenticado (dono vem do token; cliente não cria pedido para outro usuário) |
| `GET /usuarios/<id>`, `GET /pedidos/usuario/<id>` | dono ou admin |
| `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`, `POST/PUT/DELETE /produtos`, `POST /admin/*` | admin |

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
│   ├── config/
│   │   ├── constants.js            # PAYMENT_STATUS, APPROVED_CARD_PREFIX, MIN_PASSWORD_LENGTH
│   │   └── settings.js
│   ├── controllers/apiController.js
│   ├── lib/
│   │   ├── database.js             # wrapper Promise + withTransaction serializado
│   │   ├── errors.js
│   │   └── password.js             # scrypt com salt + verificação timing-safe
│   ├── middlewares/auth.js         # política por rota, deny-by-default no boot
│   ├── models/
│   │   ├── courseModel.js
│   │   ├── enrollmentModel.js
│   │   └── userModel.js
│   ├── routes/apiRoutes.js
│   ├── services/
│   │   ├── checkoutService.js
│   │   └── userService.js
│   ├── app.js                      # composition root
│   └── server.js                   # entry point
├── scripts/smoke-test.js
├── api.http
└── package.json
```

Matriz de acesso: `GET /`, `GET /health` e `POST /api/checkout` são públicas. No checkout, se o email já pertence a uma conta, a senha dela é exigida (`401` se não conferir). `GET /api/admin/financial-report` e `DELETE /api/users/:id` exigem `Authorization: Bearer <ADMIN_TOKEN>` (`401` sem credencial ou com credencial inválida; `403` se o ambiente não configurou `ADMIN_TOKEN`). Esta API não tem login de usuário final, então não há outro papel além do admin.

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
│   ├── category_controller.py
│   ├── pagination.py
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
│   ├── category_routes.py
│   ├── report_routes.py
│   ├── system_routes.py
│   ├── task_routes.py
│   └── user_routes.py
├── scripts/smoke_test.py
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

Notas do Projeto 1:

- Todos os endpoints originais continuam existindo e respondem com o status original quando chamados com o papel adequado. As rotas que o finding de controle de acesso aponta passaram a exigir `Authorization: Bearer <token>` e respondem `401` sem credencial e `403` com papel insuficiente. Essa mudança de contrato foi intencional e é a correção pedida na revisão.
- O login passou a devolver `token`, `/health` deixou de expor contagens e segredos, e `DELETE /produtos/<id>` responde `409` quando há pedidos vinculados, por causa das foreign keys novas.
- Os 16 findings do `audit-project-1.md` foram tratados na Fase 3 (veja a tabela de rastreabilidade na seção de logs).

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

Notas do Projeto 2:

- Todos os endpoints originais respondem. As rotas admin passaram a exigir `Authorization: Bearer <ADMIN_TOKEN>`; o header legado `X-Admin-Token` continua aceito.
- O checkout mantém os nomes de campo legados como alias. Agora ele exige `password` (antes opcional, com senha padrão) e, para email já cadastrado, a senha da conta.
- As respostas passaram a usar o envelope `{ success, message, data }`. Isso muda o contrato de sucesso do checkout e do relatório, mas os status HTTP foram mantidos.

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

Notas do Projeto 3:

- Todos os endpoints originais respondem com o status original para o papel adequado.
- Mudanças intencionais:
  - cadastro anônimo com `role` privilegiado responde `403`;
  - usuário comum recebe `403` ao alterar ou remover task de outro usuário;
  - a senha mínima agora tem 8 caracteres, e as senhas do seed mudaram;
  - datas saem em ISO 8601.
- Paginação é opcional (`?page=`), então listagens sem o parâmetro continuam devolvendo a lista completa.

### Logs da aplicação rodando após refatoração

Os três projetos refatorados foram executados com banco novo, e **todas as rotas da versão original** foram chamadas, além de casos de segurança que a refatoração deveria bloquear. Nenhum dos logs teve traceback.

**Projeto 1 — `code-smells-project` (Flask): 71/71 verificações OK** (reexecução após a revisão; script versionado em `code-smells-project/scripts/smoke_test.py`)

Cada rota protegida pela matriz de acesso foi chamada quatro vezes: sem token (`401`), com token forjado (`401`), com papel insuficiente (`403`) e com o papel correto (status original).

```text
==================================================
SERVIDOR INICIADO
Rodando em http://127.0.0.1:5101
==================================================
-- rotas publicas
OK  GET    /                                      -> 200  
OK  GET    /health                                -> 200  
OK  /health sem secret_key/db_path
OK  GET    /produtos                              -> 200  
OK  GET    /produtos/busca?q=Mouse                -> 200  
OK  GET    /produtos/1                            -> 200  
OK  POST   /usuarios                              -> 201  cadastro publico (tipo=admin no corpo e ignorado)
-- login
OK  POST   /login                                 -> 200  admin do seed
OK  POST   /login                                 -> 200  cliente joao (id 2)
OK  POST   /login                                 -> 200  novo cadastro
OK  novo cadastro vira cliente
OK  POST   /login                                 -> 401  senha errada
OK  POST   /login                                 -> 401  injecao no login
-- pedidos (identidade vem do token)
OK  POST   /pedidos                               -> 401  sem token
OK  POST   /pedidos                               -> 201  joao cria pedido p/ si
OK  POST   /pedidos                               -> 403  joao tenta pedido em nome de maria
OK  POST   /pedidos                               -> 201  admin cria pedido p/ maria
OK  POST   /pedidos                               -> 400  quantidade negativa
-- matriz de acesso: 401 sem token / 401 forjado / 403 cliente / 2xx admin
OK  GET    /usuarios                              -> 401  sem token
OK  GET    /usuarios                              -> 401  token forjado
OK  GET    /usuarios                              -> 403  papel insuficiente
OK  GET    /usuarios                              -> 200  papel correto
OK  GET    /usuarios/1                            -> 401  sem token
OK  GET    /usuarios/1                            -> 401  token forjado
OK  GET    /usuarios/1                            -> 403  papel insuficiente
OK  GET    /usuarios/1                            -> 200  papel correto
OK  GET    /pedidos                               -> 401  sem token
OK  GET    /pedidos                               -> 401  token forjado
OK  GET    /pedidos                               -> 403  papel insuficiente
OK  GET    /pedidos                               -> 200  papel correto
OK  GET    /pedidos/usuario/3                     -> 401  sem token
OK  GET    /pedidos/usuario/3                     -> 401  token forjado
OK  GET    /pedidos/usuario/3                     -> 403  papel insuficiente
OK  GET    /pedidos/usuario/3                     -> 200  papel correto
OK  PUT    /pedidos/1/status                      -> 401  sem token
OK  PUT    /pedidos/1/status                      -> 401  token forjado
OK  PUT    /pedidos/1/status                      -> 403  papel insuficiente
OK  PUT    /pedidos/1/status                      -> 200  papel correto
OK  GET    /relatorios/vendas                     -> 401  sem token
OK  GET    /relatorios/vendas                     -> 401  token forjado
OK  GET    /relatorios/vendas                     -> 403  papel insuficiente
OK  GET    /relatorios/vendas                     -> 200  papel correto
OK  POST   /produtos                              -> 401  sem token
OK  POST   /produtos                              -> 401  token forjado
OK  POST   /produtos                              -> 403  papel insuficiente
OK  POST   /produtos                              -> 201  papel correto
OK  PUT    /produtos/11                           -> 401  sem token
OK  PUT    /produtos/11                           -> 401  token forjado
OK  PUT    /produtos/11                           -> 403  papel insuficiente
OK  PUT    /produtos/11                           -> 200  papel correto
OK  POST   /admin/query                           -> 401  sem token
OK  POST   /admin/query                           -> 401  token forjado
OK  POST   /admin/query                           -> 403  papel insuficiente
OK  POST   /admin/query                           -> 200  papel correto
-- owner_or_admin
OK  GET    /usuarios/2                            -> 200  joao le a si mesmo
OK  senha nao exposta
OK  GET    /pedidos/usuario/2                     -> 200  joao le os proprios pedidos
OK  GET    /usuarios/4                            -> 200  admin le qualquer usuario
-- relatorio
OK  GET    /relatorios/vendas                     -> 200  
OK  relatorio conta pedidos por status
-- admin destrutivo e restricoes
OK  POST   /admin/query                           -> 400  so SELECT
OK  POST   /admin/query                           -> 400  multi-statement bloqueado
OK  GET    /produtos/busca?q=%27%20OR%201%3D1--   -> 200  injecao na busca
OK  injecao na busca retorna 0 resultados
OK  DELETE /produtos/11                           -> 401  sem token
OK  DELETE /produtos/11                           -> 403  cliente
OK  DELETE /produtos/11                           -> 200  admin
OK  POST   /admin/reset-db                        -> 401  sem token
OK  POST   /admin/reset-db                        -> 403  cliente
OK  POST   /admin/reset-db                        -> 200  admin
OK  GET    /nao-existe                            -> 404  404 continua 404

71/71 verificacoes OK
```

Rastreabilidade dos findings do `audit-project-1.md` para a Fase 3:

| Finding | Severidade | Onde foi resolvido |
|---|---|---|
| Execução arbitrária de SQL sem autenticação | CRITICAL | `routes/admin_routes.py` (`@access(ADMIN)`), `controllers/admin_controller.py` (só SELECT), `models/database.py` (`PRAGMA query_only`) |
| Reset destrutivo exposto | CRITICAL | `routes/admin_routes.py` (`@access(ADMIN)`) |
| SQL injection | CRITICAL | `models/*.py` com parâmetros `?` em todas as queries |
| Senhas em texto puro e expostas | CRITICAL | `models/database.py` (hash `werkzeug` + migração), `models/user_model.py` (serializer sem `senha`) |
| Segredos hardcoded, debug, `/health` vazando | CRITICAL | `config/settings.py` (env), `controllers/system_controller.py` (`/health` mínimo) |
| God Module | CRITICAL | camadas `models/`, `controllers/`, `routes/`, `middlewares/` e `services/`, separadas por domínio |
| Rotas sensíveis sem controle de acesso | HIGH | `middlewares/auth.py` (padrão 13) + `@access` em todas as 19 rotas; o boot falha se faltar política |
| Camada HTTP acessando banco / regra de negócio | HIGH | rotas só fazem binding; SQL em `models/`; notificações em `services/notification_service.py` |
| Conexão SQLite global | HIGH | `models/database.py` (conexão por requisição em `flask.g` + `teardown_appcontext`) |
| Integridade referencial fraca | MEDIUM | FKs no schema; `order_controller.py` valida usuário, itens e quantidade |
| N+1 na listagem de pedidos | MEDIUM | `order_model.list_orders()` com `LEFT JOIN` único |
| Tratamento de erro genérico | MEDIUM | `middlewares/error_handler.py` (exceções de domínio + handler central) |
| Validações duplicadas | MEDIUM | `product_controller._validate_product_payload()` reutilizada no create e no update |
| Magic numbers | LOW | `order_model.py` (`SALES_DISCOUNT_TIERS`, `VALID_STATUSES`, `STATUS_*`), `product_controller.VALID_CATEGORIES` |
| Logging com `print()` | LOW | `current_app.logger` sem dados pessoais; notificações isoladas |
| Contrato inconsistente | LOW | todo erro sai como `{"erro": ..., "sucesso": false}` pelo error handler |

Verificações extras via `app.test_client()`: o boot recusa uma rota registrada sem política (`RuntimeError: Rotas sem politica de acesso: /vazada`), um token expirado recebe `401 Token expirado` e o preflight `OPTIONS` de CORS responde `200` sem token.

**Projeto 2 — `ecommerce-api-legacy` (Express): 29/29 verificações OK** (após a Fase 3 incremental e a remoção do cache sem limite; script versionado em `ecommerce-api-legacy/scripts/smoke-test.js`)

```text
Frankenstein LMS rodando na porta 3101...
-- rotas publicas
OK  GET    /                                -> 200  
OK  GET    /health                          -> 200  
OK  health sem estado de cache global (cache write-only removido)
-- checkout
OK  POST   /api/checkout                    -> 200  sucesso (nomes descritivos)
OK  envelope { success, message, data }
OK  POST   /api/checkout                    -> 200  sucesso (aliases legados usr/eml/pwd/c_id/card)
OK  POST   /api/checkout                    -> 200  conta existente + senha correta
OK  POST   /api/checkout                    -> 401  conta existente + senha errada
OK  POST   /api/checkout                    -> 400  conta existente sem senha
OK  POST   /api/checkout                    -> 401  conta do seed (sem senha utilizavel)
OK  POST   /api/checkout                    -> 400  senha curta
OK  POST   /api/checkout                    -> 400  email invalido
OK  POST   /api/checkout                    -> 400  pagamento recusado
OK  POST   /api/checkout                    -> 404  curso inexistente
OK  POST   /api/checkout                    -> 400  payload vazio
-- checkouts concorrentes (transacoes serializadas)
OK  5 checkouts simultaneos -> 200,200,200,200,200
-- matriz de acesso (admin)
OK  GET    /api/admin/financial-report      -> 401  sem credencial
OK  GET    /api/admin/financial-report      -> 401  credencial invalida
OK  DELETE /api/users/2                     -> 401  sem credencial
OK  DELETE /api/users/2                     -> 401  credencial invalida
OK  GET    /api/admin/financial-report      -> 200  admin (Bearer)
OK  relatorio: Docker com 6 alunos pagos
OK  GET    /api/admin/financial-report      -> 200  admin (X-Admin-Token legado)
-- exclusao de usuario
OK  DELETE /api/users/abc                   -> 400  id invalido
OK  DELETE /api/users/999                   -> 404  inexistente
OK  DELETE /api/users/2                     -> 200  admin remove usuario e dependencias
OK  GET    /api/admin/financial-report      -> 200  relatorio apos exclusao
OK  matricula do usuario removido saiu do relatorio (sem orfaos)
OK  GET    /nao-existe                      -> 404  rota inexistente

29/29 verificacoes OK
```

Verificações extras: o boot recusa uma rota registrada sem política (`Rotas sem politica de acesso: GET /vazada`), e, sem `ADMIN_TOKEN` configurado, as rotas admin respondem `403 Acesso administrativo desabilitado neste ambiente`.

| Finding do `audit-project-2.md` | Severidade | Onde foi resolvido |
|---|---|---|
| God Class `AppManager` | CRITICAL | camadas `config/`, `lib/`, `models/`, `services/`, `controllers/`, `routes/`, `middlewares/` |
| Rotas admin/destrutivas/compra sem autenticação | CRITICAL | `middlewares/auth.js` + política em cada rota; checkout de conta existente exige senha (`services/checkoutService.js`) |
| Segredos hardcoded | CRITICAL | `config/settings.js` (env), sem defaults secretos |
| Pseudo-hash de senha e senha padrão | CRITICAL | `lib/password.js` (scrypt + salt); senha obrigatória, sem default |
| Log com cartão e chave | HIGH | removido; só o error handler loga erros 5xx, sem payload |
| Regra de negócio nos handlers | HIGH | `services/checkoutService.js`, `services/userService.js` |
| SQL nos handlers HTTP | HIGH | `models/*`; o controller não acessa mais o `database` |
| Estado global mutável | HIGH | `globalCache` e `totalRevenue` removidos; o cache era só escrito (nenhuma leitura além de `size`), então foi eliminado em vez de virar um `Map` sem limite (padrão 8 revisado) |
| Checkout sem transação | MEDIUM | `database.withTransaction()` serializado (5 checkouts simultâneos OK) |
| N+1 no relatório | MEDIUM | `enrollmentModel.buildFinancialReport()` com JOIN único |
| Exclusão deixa órfãos | MEDIUM | FKs `ON DELETE CASCADE` + exclusão transacional + 404 |
| Erros ignorados/mascarados | MEDIUM | Promises + `errorHandler` central |
| Callback hell (deprecated) | MEDIUM | `DatabaseClient` com Promises + `async/await` |
| Campos abreviados | LOW | `name/email/password/courseId/cardNumber` (aliases legados aceitos) |
| Respostas heterogêneas | LOW | envelope `{ success, message, data }` em sucesso e erro |
| Magic numbers | LOW | `config/constants.js` |
| Código morto / utility dump | LOW | `utils.js` dissolvido; config sem uso removida |
| `console.log` improvisado | LOW | só o log de boot e o de erro 5xx |

**Projeto 3 — `task-manager-api` (Flask + SQLAlchemy): 50/50 verificações OK** (após a Fase 3 incremental; servidor rodando com `-W error::DeprecationWarning`; script versionado em `task-manager-api/scripts/smoke_test.py`)

```text
-- publicas e autenticacao
OK  GET    /                                    -> 200  
OK  GET    /health                              -> 200  
OK  GET    /tasks                               -> 401  sem token
OK  GET    /tasks                               -> 401  token forjado
OK  POST   /login                               -> 401  senha errada
OK  POST   /login                               -> 200  joao@email.com
OK  POST   /login                               -> 200  maria@email.com
OK  POST   /login                               -> 200  pedro@email.com
-- tasks (admin)
OK  GET    /tasks                               -> 200  
OK  GET    /tasks?page=1&per_page=3             -> 200  paginacao
OK  page=1&per_page=3 -> 3 itens, X-Total-Count=10
OK  GET    /tasks?page=0                        -> 400  paginacao invalida
OK  GET    /tasks/1                             -> 200  
OK  POST   /tasks                               -> 201  
OK  PUT    /tasks/11                            -> 200  
OK  GET    /tasks/search?q=smoke                -> 200  
OK  GET    /tasks/search?priority=abc           -> 400  filtro invalido nao vira 500
OK  GET    /tasks/stats                         -> 200  
OK  stats: 2 tasks atrasadas do seed
OK  DELETE /tasks/11                            -> 200  
-- ownership de tasks (usuario comum)
OK  PUT    /tasks/2                             -> 200  maria altera a propria task
OK  DELETE /tasks/1                             -> 403  maria nao remove task do joao
OK  PUT    /tasks/1                             -> 403  maria nao altera task do joao
OK  POST   /tasks                               -> 403  maria nao atribui task a outro
OK  POST   /tasks                               -> 201  maria cria task para si
-- usuarios
OK  GET    /users                               -> 200  
OK  GET    /users/1                             -> 200  
OK  POST   /users                               -> 403  cadastro anonimo com role admin
OK  POST   /users                               -> 201  cadastro anonimo (role user)
OK  novo usuario e `user` e sem hash na resposta
OK  POST   /users                               -> 400  senha curta
OK  POST   /users                               -> 201  admin cria manager
OK  PUT    /users/4                             -> 200  
OK  PUT    /users/4                             -> 400  email nao-string
OK  GET    /users/1/tasks                       -> 200  
OK  DELETE /users/4                             -> 200  
-- relatorios e categorias
OK  GET    /reports/summary                     -> 200  
OK  GET    /reports/user/1                      -> 200  
OK  GET    /categories                          -> 200  
OK  POST   /categories                          -> 201  
OK  PUT    /categories/5                        -> 200  
OK  PUT    /categories/5                        -> 400  cor invalida
OK  DELETE /categories/5                        -> 200  
-- papeis
OK  GET    /users                               -> 403  usuario comum nao lista usuarios
OK  GET    /users/1                             -> 403  usuario comum nao le outro usuario
OK  GET    /users/2                             -> 200  usuario comum le a si mesmo
OK  GET    /reports/summary                     -> 403  
OK  GET    /categories                          -> 403  
OK  DELETE /users/3                             -> 403  manager nao remove usuario
OK  GET    /nao-existe                          -> 404  404 continua 404

50/50 verificacoes OK
```

Verificações extras via `app.test_client()`: o boot recusa uma rota sem política (`Rotas sem politica de acesso: /vazada`), um hash MD5 legado é aceito no login e migrado para `scrypt`, e um token expirado recebe `401 Token expirado`.

| Finding do `audit-project-3.md` | Severidade | Onde foi resolvido |
|---|---|---|
| Rotas sem autenticação / token falso | CRITICAL | token assinado (`middlewares/auth.py`), `@public`/`@require_auth` em todas as rotas e verificação no boot; cadastro anônimo não cria `admin`/`manager`; usuário comum só altera as próprias tasks |
| MD5 sem salt e hash exposto | CRITICAL | `werkzeug` (scrypt), migração de MD5 no login, `to_dict` sem senha, mínimo de 8 caracteres |
| Segredos hardcoded | CRITICAL | `config/settings.py` (env) |
| Debug em `0.0.0.0` e CORS irrestrito | CRITICAL | debug off e `127.0.0.1` por padrão; `CORS_ORIGINS` explícito (vazio por padrão) |
| Regra de negócio nas rotas | HIGH | rotas finas; lógica em `controllers/` |
| Acesso a dados na camada HTTP | HIGH | nenhuma rota acessa `db`; queries em controllers via `db.select` |
| Módulos de rota com múltiplos domínios | HIGH | `category_routes.py`/`category_controller.py` separados de relatórios; `system_routes.py` |
| N+1 e sem paginação | MEDIUM | `joinedload`/`selectin` + `?page=&per_page=` com `X-Total-Count` |
| Estado mutável no serviço de notificação | MEDIUM | serviço sem estado (`services/notification_service.py`) |
| Schema criado no import | MEDIUM | `init_db()` explícito, chamado pelo `seed.py` |
| Validação/regra de overdue duplicada | MEDIUM | `Task.is_overdue()` + `Task.overdue_clause()` com `OVERDUE_EXCLUDED_STATUSES` |
| `except` genérico | MEDIUM | `middlewares/error_handler.py` (inclui `HTTPException`) |
| Entrada não validada → 500 | MEDIUM | `parse_int`/validações de tipo → 400 |
| APIs deprecated (`query.get`, `utcnow`, `Model.query`, `flask-cors` 4.0.0) | MEDIUM | `db.session.get`, `utils.helpers.utcnow()`, `db.select`, `flask-cors==6.0.1` |
| `print` como log | LOW | `current_app.logger` |
| Código morto e dependências sem uso | LOW | removidos `is_admin`, `validate_*`, `format_date`, `get_notifications`, `marshmallow`, `requests`, `python-dotenv` |
| Magic numbers | LOW | constantes em `utils/helpers.py` (`PRIORITY_LABELS`, `HIGH_PRIORITY_MAX`, `RECENT_ACTIVITY_DAYS`...) |
| Contrato inconsistente | LOW | datas em ISO 8601 e erros padronizados `{error, success:false}`. Respostas de sucesso mantêm o formato original (lista/objeto) por compatibilidade com clientes existentes |

### Observações sobre o comportamento da skill em stacks diferentes

- Em `code-smells-project` a skill funcionou melhor em um monólito Flask pequeno, porque a separação para `config`, `models`, `controllers`, `routes` e `middlewares` era bastante direta.
- Em `ecommerce-api-legacy` a transformação principal foi quebrar a `AppManager` em camadas explícitas, extraindo configuração, acesso a dados, regras de checkout e rotas sem perder o fluxo original do sistema.
- Em `task-manager-api` a skill atuou mais como endurecimento arquitetural do que como reescrita total, adicionando autenticação real, `controllers`, `middlewares`, `config` e correções de segurança/performance sobre uma base já parcialmente organizada.
- A principal diferença entre stacks apareceu no tipo de ajuste necessário: no Express o ganho maior veio da decomposição do monólito; no Flask parcialmente organizado, o ganho maior veio da consolidação de responsabilidades e da remoção de fragilidades de segurança.
- O padrão 13 (autenticação centralizada) se adaptou a cada stack. No Flask monolítico virou `before_request` com política declarada por rota. No Flask parcialmente organizado, o decorator `require_auth` existente foi mantido, mas passou a marcar a política e o boot verifica todas as rotas. No Express virou middleware por rota com a mesma verificação no boot. Nos três casos, uma rota nova sem política impede a aplicação de subir.
- A reexecução da Fase 2 com cobertura arquitetural obrigatória mostrou que uma refatoração estruturalmente correta ainda pode deixar falhas de comportamento. No Express, eram transações concorrentes na conexão única e checkout sem senha para conta existente. No `task-manager-api`, era autocadastro como admin. Por isso, os smoke tests versionados em cada projeto passaram a cobrir papéis, ownership e concorrência, e não apenas o status das rotas.

## D) Como Executar

### Pré-requisitos

- Ferramenta escolhida instalada e configurada. A primeira iteração da skill e a execução nos 3 projetos foram feitas com **OpenAI Codex**. A iteração pós-revisão (padrão 13 no playbook, cobertura arquitetural obrigatória na Fase 2, reexecução das auditorias e reexecução completa no Projeto 1) foi feita com **Claude Code**, usando a mesma pasta `.claude/skills/refactor-arch/`. As duas ferramentas são aceitas pelo enunciado.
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
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"   # assina os tokens
.venv/bin/python app.py
```

Faça login com `POST /login` (`{"email": "admin@loja.com", "senha": "admin123"}` para o admin do seed, ou `joao@email.com` / `123456` para um cliente) e envie o token em `Authorization: Bearer <token>`. Rotas de admin (`/usuarios`, `/pedidos`, `/relatorios/vendas`, escrita em `/produtos`, `/admin/*`) exigem papel `admin`. Já `/usuarios/<id>` e `/pedidos/usuario/<id>` aceitam o próprio usuário ou um admin. Sem `SECRET_KEY`, o processo gera uma chave aleatória e os tokens deixam de valer ao reiniciar. Variáveis opcionais: `FLASK_PORT`, `FLASK_HOST`, `DB_PATH`, `FLASK_DEBUG`, `TOKEN_MAX_AGE_SECONDS` e `CORS_ORIGINS`.

**Projeto 2 — `ecommerce-api-legacy`** (porta 3000)

```bash
cd ecommerce-api-legacy
npm ci
export ADMIN_TOKEN="$(node -e 'console.log(require("crypto").randomBytes(24).toString("hex"))')"   # credencial do papel admin
npm start
```

Rotas administrativas exigem `Authorization: Bearer $ADMIN_TOKEN` (o header legado `X-Admin-Token` continua aceito). Sem credencial ou com credencial inválida a resposta é `401`; sem `ADMIN_TOKEN` configurado, as rotas admin ficam bloqueadas (`403`). O checkout aceita `name`, `email`, `password`, `courseId` e `cardNumber`, e os nomes legados `usr`, `eml`, `pwd`, `c_id` e `card` continuam funcionando. Variáveis opcionais: `PORT` e `DB_PATH` (padrão: banco em memória). As requisições de exemplo estão em `api.http`.

**Projeto 3 — `task-manager-api`** (porta 5000)

```bash
cd task-manager-api
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
.venv/bin/python seed.py      # cria usuários, categorias e tasks de exemplo
.venv/bin/python app.py
```

Faça login com `POST /login` e envie o token em `Authorization: Bearer <token>`. Usuários do seed:

- `joao@email.com` / `joao@1234` (admin);
- `pedro@email.com` / `pedro@1234` (manager);
- `maria@email.com` / `maria@1234` (user).

O cadastro público (`POST /users`) cria sempre `user`; só um admin autenticado cria `manager` ou `admin`. Sem `SECRET_KEY`, o processo gera uma chave aleatória e os tokens deixam de valer ao reiniciar. Variáveis opcionais: `DATABASE_URL`, `FLASK_PORT`, `TOKEN_MAX_AGE_SECONDS`, `CORS_ORIGINS` (lista separada por vírgula) e `SMTP_*`.

### Como validar que a refatoração funcionou

- Confirmar que a Fase 1 detecta corretamente linguagem, framework, domínio e volume da codebase.
- Conferir que a Fase 2 produz relatório com severidade, arquivo e linhas exatas, e pausa antes de editar qualquer arquivo.
- Após a Fase 3, verificar se a estrutura final segue MVC, com configuração, models, routes/views, controllers e tratamento de erro centralizado.
- Subir a aplicação localmente e executar smoke tests nos endpoints principais, como `/`, `/health`, login e ao menos um endpoint de leitura/escrita de negócio.
- Usar os smoke tests versionados, sempre com a aplicação rodando em banco novo:
  - Projeto 1: `python code-smells-project/scripts/smoke_test.py http://127.0.0.1:5000`;
  - Projeto 2: `ADMIN_TOKEN=<o mesmo do servidor> node ecommerce-api-legacy/scripts/smoke-test.js http://127.0.0.1:3000`;
  - Projeto 3: rodar `python seed.py` e depois `python task-manager-api/scripts/smoke_test.py http://127.0.0.1:5000`.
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

- A primeira versão desta skill foi desenvolvida e executada com o **OpenAI Codex**. A iteração pós-revisão foi executada com o **Claude Code**.
- A estrutura também foi deixada preparada para execução no **Claude Code**, com a convenção `.claude/skills/refactor-arch/`, porque o enunciado e os exemplos de avaliação apresentados no desafio usam o Claude como referência.
