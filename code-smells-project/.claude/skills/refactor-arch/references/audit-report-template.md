# Template de Relatório de Auditoria

Use este formato na Fase 2. O relatório deve ser legível por humanos e acionável para a Fase 3.

Antes de pedir confirmação para a Fase 3, salve o relatório em um artefato Markdown na pasta `../reports/` do repositório, usando sempre o padrão:

- `../reports/audit-project-<n>.md`

Substitua `<n>` pelo identificador numérico do projeto em execução, inferido a partir do contexto, da ordem do lote analisado ou da convenção definida pelo usuário.

## Template padrão

````markdown
================================
PHASE 2: ARCHITECTURE AUDIT REPORT
================================
Project: <nome-do-projeto>
Stack:   <linguagem + framework>
Files:   <quantidade> analyzed | <linhas aproximadas> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Architecture Snapshot
- Domain: <domínio inferido>
- Persistence: <tecnologia de dados>
- Current architecture: <classificação prática>
- Main hotspots: <arquivos ou módulos>

## Findings

### [<SEVERITY>] <título curto>
File: <arquivo>:<linha-inicial>-<linha-final>
Pattern: <anti-pattern detectado>
Description: <o que foi encontrado objetivamente>
Evidence: <trecho resumido ou comportamento observado>
Impact: <por que isso importa>
Recommendation: <correção prática e direta>

### [<SEVERITY>] <título curto>
File: <arquivo>:<linha-inicial>-<linha-final>
Pattern: <anti-pattern detectado>
Description: <...>
Evidence: <...>
Impact: <...>
Recommendation: <...>

## Deprecated APIs
- API: <nome>
  File: <arquivo>:<linha>
  Reason: <por que é considerada obsoleta>
  Modern alternative: <substituto recomendado>

## Refactoring Priorities
1. <prioridade 1>
2. <prioridade 2>
3. <prioridade 3>

================================
Total: <n> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
````

## Formato de saída no CLI

Ao imprimir o relatório no terminal:

- preserve os separadores com `================================`;
- mantenha o cabeçalho `PHASE 2 ARCHITECTURE AUDIT REPORT`;
- mostre o total de findings ao final;
- salve o mesmo conteúdo no arquivo correspondente em `../reports/audit-project-<n>.md`;
- em seguida, exiba a pergunta de confirmação exatamente neste formato:

```text
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## Regras de preenchimento

- Sempre ordenar findings por severidade: `CRITICAL` -> `HIGH` -> `MEDIUM` -> `LOW`.
- Dentro da mesma severidade, ordenar por impacto no negócio ou no funcionamento.
- Não usar afirmações vagas como "código ruim" ou "arquitetura ruim".
- Não omitir arquivo e linha.
- Não misturar dois impactos diferentes em um único finding sem necessidade.

## Critérios de qualidade do relatório

O relatório final precisa permitir que outra pessoa:

- entenda rapidamente a stack e a arquitetura atual;
- identifique os riscos mais urgentes;
- saiba exatamente onde agir na Fase 3;
- aprove ou rejeite a refatoração com base em evidências.

## Exemplo curto de finding

````markdown
### [CRITICAL] Hardcoded Secret
File: app.py:7-7
Pattern: Hardcoded Secrets / Sensitive Configuration
Description: A aplicação define `SECRET_KEY` diretamente no código-fonte.
Evidence: `app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"`
Impact: Exposição de segredo facilita comprometimento de sessão e vazamento operacional.
Recommendation: Mover o valor para variável de ambiente e carregar por configuração segura.
````
