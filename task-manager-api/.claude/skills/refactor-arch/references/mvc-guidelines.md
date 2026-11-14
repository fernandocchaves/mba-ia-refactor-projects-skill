# Guidelines de Arquitetura MVC

Este documento define o alvo arquitetural da Fase 3. O objetivo é separar responsabilidades com clareza, sem acoplamento rígido a uma tecnologia específica.

## Princípios

- cada camada deve ter uma responsabilidade principal;
- dependências devem fluir da borda para o núcleo, nunca o contrário;
- lógica de negócio não deve ficar presa na camada HTTP;
- acesso a dados não deve ficar espalhado em rotas;
- detalhes de framework devem ficar nas extremidades da aplicação.

## Camadas alvo

### Models

Responsabilidades:

- representar entidades, agregados ou estruturas persistidas;
- encapsular regras próximas ao dado;
- centralizar acesso à persistência quando não houver repositórios dedicados;
- definir relacionamentos, schema, mapeamento e invariantes simples.

Não deve:

- conhecer HTTP, `request`, `response`, status code ou serialização web;
- emitir logs de UI/API;
- fazer orquestração de casos de uso complexos.

### Views / Routes

Responsabilidades:

- receber requisição;
- validar formato de entrada;
- converter input para estruturas internas;
- chamar controller ou serviço de aplicação;
- devolver resposta HTTP padronizada.

Não deve:

- executar query manual complexa;
- conter regra de negócio extensa;
- conhecer detalhes internos de infraestrutura além do necessário para o contrato HTTP.

### Controllers

Responsabilidades:

- coordenar o caso de uso;
- aplicar fluxo de negócio;
- chamar models, repositories ou serviços necessários;
- traduzir erros de domínio para respostas apropriadas via camada de rota.

Não deve:

- misturar bootstrap de aplicação;
- concentrar persistência, logging, validação de borda e regras não relacionadas;
- depender de estado global mutável.

## Componentes auxiliares permitidos

### Services

Use quando:

- houver integração externa;
- um caso de uso tocar múltiplas entidades;
- o controller começar a acumular orquestração demais.

### Repositories / Data Access Layer

Use quando:

- o acesso a dados estiver complexo;
- houver múltiplas queries por domínio;
- for preciso desacoplar persistência de regra de negócio.

### Middlewares / Filters / Guards

Use para:

- autenticação;
- autorização;
- tratamento centralizado de erro;
- logging e correlação de requisição;
- rate limiting ou políticas transversais.

## Estruturas sugeridas

### Python / Flask

```text
src/
  app.py
  config/
  models/
  controllers/
  routes/
  services/
  repositories/
  utils/
```

### Node.js / Express

```text
src/
  app.js
  config/
  models/
  controllers/
  routes/
  services/
  repositories/
  middlewares/
```

Observação: `services/`, `repositories/` e `middlewares/` são opcionais. Crie apenas se ajudarem a reduzir acoplamento.

## Regras de distribuição de responsabilidades

- parsing e validação de request: `routes` ou camada de entrada;
- coordenação do fluxo: `controllers`;
- persistência e entidades: `models` e/ou `repositories`;
- integrações externas: `services`;
- configuração e wiring: bootstrap/composition root.

## Sinais de que o alvo MVC ainda não foi atingido

- rota com mais lógica de negócio do que delegação;
- model retornando payload HTTP;
- controller executando SQL literal;
- helper genérico carregando regras de domínio;
- configuração sensível espalhada pela aplicação;
- múltiplas camadas fazendo a mesma validação.

## Critério de aceite arquitetural

Ao final da Fase 3, deve ser possível identificar:

- onde entram as requisições;
- onde vivem as regras de negócio;
- onde a persistência é tratada;
- como a aplicação inicializa;
- como funcionalidades futuras podem ser adicionadas sem editar um único arquivo gigante.
