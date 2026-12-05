# Checklist de Validação

Use este checklist ao final da Fase 3 para comprovar que a análise, a auditoria e a refatoração atenderam aos requisitos do desafio.

## Como preencher

- marque `[x]` apenas quando houver evidência concreta;
- mantenha `[ ]` quando o item não foi validado;
- acrescente notas curtas quando houver limitação, risco residual ou validação parcial;
- se um item não se aplicar à stack, explique brevemente o motivo.

## Template obrigatório

````markdown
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
````

## Evidências esperadas

### Fase 1 — Análise

- linguagem e framework inferidos a partir de manifesto, imports e boot da aplicação;
- domínio descrito com base em rotas, entidades e nomenclatura;
- contagem de arquivos consistente com a codebase realmente inspecionada.

### Fase 2 — Auditoria

- relatório emitido no formato do template;
- findings com arquivo e faixa de linhas;
- ordenação por severidade;
- no mínimo cinco findings totais;
- presença de seção ou apontamento de APIs deprecated quando aplicável;
- registro explícito da pergunta `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`.

### Fase 3 — Refatoração

- árvore final da aplicação mostrando organização MVC;
- configuração removida do código hardcoded e concentrada em módulo apropriado;
- models, routes/views e controllers claramente separados;
- error handling centralizado em middleware, handler ou camada equivalente;
- ponto de entrada/composition root identificável;
- evidência de boot e de resposta de endpoints preservados;
- quando houver finding de `Global Mutable State` envolvendo cache: evidência de que o cache foi **removido** (sem leituras reais) ou ficou **limitado** (teto de entradas e/ou TTL vindos da config, com teste de evicção). Um `new Map()`/`dict()` sem limite apenas movido para o composition root **não** resolve o finding;
- quando houver finding de `Missing Authentication / Authorization`: matriz rota → política e smoke test mostrando, para **cada** rota protegida, `401` sem credencial, `403` com papel insuficiente e sucesso com papel correto. Se alguma rota citada no finding ainda responder sem credencial, o item "Endpoints originais respondem corretamente" não pode ser marcado e o finding deve constar como pendente.

## Exemplo preenchido

````markdown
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
````
