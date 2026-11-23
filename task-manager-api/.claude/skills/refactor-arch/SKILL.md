---
name: "refactor-arch"
description: "Analisa, audita e refatora projetos para MVC. Invoque ao inspecionar codebases legadas, gerar auditoria com severidade e executar refatoração arquitetural guiada."
---

# Refatoração Arquitetural Automatizada

Esta skill executa uma jornada completa de análise, auditoria e refatoração arquitetural orientada a MVC em codebases legadas.

Use esta skill quando:

- houver necessidade de detectar linguagem, framework, banco e arquitetura atual;
- for preciso auditar anti-patterns, code smells, APIs deprecated e riscos de segurança;
- o objetivo for reestruturar a aplicação para MVC sem ficar presa a uma stack específica;
- a entrega exigir relatório estruturado, confirmação humana antes de editar e validação final da aplicação.

## Resultado esperado

Ao final da execução, a skill deve:

1. detectar stack, framework, banco e organização atual do projeto;
2. produzir um relatório de auditoria com findings classificados por severidade;
3. pausar e pedir confirmação humana antes de qualquer modificação;
4. refatorar a codebase para uma arquitetura MVC coerente com a stack;
5. validar boot da aplicação e endpoints críticos após as mudanças.

## Fontes de verdade

Sempre consulte estes arquivos antes de concluir qualquer fase:

- `references/project-analysis.md`
- `references/anti-pattern-catalog.md`
- `references/audit-report-template.md`
- `references/mvc-guidelines.md`
- `references/refactoring-playbook.md`
- `references/validation-checklist.md`

## Regras mandatórias

- Nunca modifique arquivos durante a Fase 1 ou a Fase 2.
- Nunca pule a confirmação humana entre a Fase 2 e a Fase 3.
- Sempre inclua arquivo e linha exatos em cada finding da auditoria.
- Sempre classifique severidade usando apenas `CRITICAL`, `HIGH`, `MEDIUM` ou `LOW`.
- Sempre detectar e reportar APIs deprecated quando existirem, recomendando alternativa moderna.
- Sempre adaptar a implementação ao ecossistema do projeto em vez de forçar uma estrutura idêntica entre stacks diferentes.
- Sempre preservar comportamento funcional existente, exceto quando a correção de falhas graves exigir ajuste explícito.

## Fase 1 — Análise

Objetivo: entender a stack, o domínio e a arquitetura atual antes de auditar.

Checklist:

1. detectar linguagem principal;
2. detectar framework web e bibliotecas relevantes;
3. identificar banco de dados, ORM, query builder ou acesso direto a dados;
4. mapear estrutura atual de pastas e responsabilidades reais por arquivo;
5. classificar a arquitetura atual em uma categoria prática:
   - monolítica em poucos arquivos;
   - parcialmente organizada;
   - pseudo-MVC;
   - service-oriented sem separação clara;
   - modularizada mas com acoplamento alto.

Saída obrigatória:

- resumo curto no terminal com stack, domínio, arquitetura e principais hotspots;
- lista inicial de arquivos prioritários para auditoria.
- usar um bloco de saída legível no estilo CLI, por exemplo:

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework e versão, se conhecida>
Dependencies:  <dependências principais>
Domain:        <domínio inferido>
Architecture:  <classificação arquitetural>
Source files:  <quantidade> files analyzed
DB tables:     <tabelas, coleções ou entidades persistidas>
================================
```

## Fase 2 — Auditoria

Objetivo: cruzar o código com o catálogo de anti-patterns e gerar relatório estruturado.

Passos:

1. usar o catálogo de anti-patterns como base de detecção;
2. registrar cada finding com:
   - título;
   - severidade;
   - arquivo e linha;
   - evidência objetiva;
   - impacto;
   - recomendação;
3. incluir anti-patterns arquiteturais, de segurança, qualidade, desempenho e APIs deprecated;
   - a cobertura arquitetural é obrigatória: avaliar sempre os itens 1 a 3 e 9 do catálogo (God Class/Module, Business Logic in Routes, Data Access from HTTP Layer, Global Mutable State) e registrar cada um que tiver evidência, mesmo quando houver muitos findings de segurança;
   - usar a severidade padrão do catálogo; se o contexto justificar outra, explicar o motivo no campo `Impact`;
   - em findings de `Missing Authentication / Authorization`, listar cada rota afetada com arquivo e linha;
4. resumir contagem total por severidade;
5. salvar o relatório da Fase 2 em um arquivo Markdown na pasta `../reports/` do repositório;
6. usar sempre o padrão de nome `audit-project-<n>.md`, onde `<n>` é o identificador numérico do projeto em execução no conjunto avaliado;
7. inferir ou reutilizar esse identificador numérico a partir do contexto da execução, do lote de projetos analisados ou da convenção definida pelo usuário;
8. imprimir o mesmo relatório no terminal usando o template padronizado.

Pausa obrigatória:

Após emitir o relatório, interrompa a execução e pergunte explicitamente:

`Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`

Se a resposta não for afirmativa, encerre sem modificar qualquer arquivo.
Mesmo quando a resposta for negativa, o arquivo de auditoria da Fase 2 deve permanecer salvo em `../reports/`.

## Fase 3 — Refatoração

Objetivo: migrar a aplicação para uma estrutura MVC adequada à tecnologia do projeto.

Passos:

1. usar `mvc-guidelines.md` para definir a estrutura alvo;
2. usar `refactoring-playbook.md` para aplicar transformações concretas;
3. mover responsabilidades para camadas corretas:
   - `Models`: entidades, persistência e regras próximas ao dado;
   - `Views/Routes`: contrato HTTP, serialização, códigos de status e binding de entrada;
   - `Controllers`: coordenação de casos de uso e orquestração do fluxo;
4. criar serviços, utilitários ou adaptadores apenas quando necessário para reduzir acoplamento;
5. eliminar ou reduzir os findings encontrados sem introduzir regressões funcionais;
   - para findings de `Missing Authentication / Authorization`, aplicar o padrão 13 do playbook (middleware centralizado, deny-by-default) cobrindo **toda** rota citada no finding — não apenas as administrativas — e montar a matriz de acesso rota → política antes de editar;
6. atualizar imports, bootstrap e wiring da aplicação;
7. validar boot e endpoints críticos;
8. preencher o checklist formal de validação definido em `validation-checklist.md`.

## Validação obrigatória

Depois da refatoração, execute validação compatível com a stack:

- instalar dependências se necessário;
- subir a aplicação em modo local;
- verificar que o processo inicia sem erro;
- testar endpoint de healthcheck ou endpoint raiz;
- testar ao menos um endpoint representativo por domínio principal;
- para cada rota protegida pela matriz de acesso, comprovar `401` sem credencial, `403` com papel insuficiente e sucesso com papel correto;
- registrar resultado da validação no resumo final.

Se não houver suíte automatizada:

- executar smoke tests manuais via HTTP ou comandos do framework;
- deixar explícitas as lacunas de validação restantes.

Checklist obrigatório:

- sempre preencher o checklist de validação por projeto;
- marcar `[x]` apenas quando houver evidência objetiva;
- manter `[ ]` quando o item não puder ser comprovado;
- citar brevemente limitações ou pendências ao final do checklist.

Saída obrigatória da conclusão:

```text
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore resumida>

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Validation checklist completed
================================
```

## Critérios de qualidade

A solução final deve:

- refletir MVC de forma clara e navegável;
- reduzir acoplamento e duplicação;
- remover ou mitigar riscos de segurança óbvios;
- melhorar nomes, limites de responsabilidade e legibilidade;
- manter a aplicação executável.

## Formato de entrega

Ao concluir a skill em um projeto, entregue:

1. resumo da Fase 1;
2. relatório completo da Fase 2;
3. confirmação humana registrada;
4. resumo da Fase 3 com estrutura final;
5. checklist de validação preenchido;
6. evidências de validação;
7. riscos residuais ou itens não resolvidos.

## Relatórios gerados

Durante a Fase 2, a skill deve sempre gerar um artefato persistido de auditoria em Markdown usando o padrão:

- `../reports/audit-project-<n>.md`

Regras:

- `<n>` deve ser substituído pelo número do projeto em execução;
- o arquivo deve ser gerado independentemente da quantidade total de projetos;
- se a pasta `../reports/` não existir, ela deve ser criada antes de salvar o relatório;
- se o arquivo do projeto já existir, ele deve ser atualizado com a nova saída da Fase 2.

## Exemplo de invocação

```bash
cd code-smells-project
claude "/refactor-arch"
```

## Observação final

Esta skill é agnóstica de tecnologia. O alvo é a separação de responsabilidades do padrão MVC, não a imposição de nomes de arquivos idênticos entre Python, Node.js ou outras stacks.
