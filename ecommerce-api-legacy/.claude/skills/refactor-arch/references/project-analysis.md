# Análise de Projeto

Este guia define heurísticas para detectar stack, persistência, arquitetura e hotspots de manutenção antes da auditoria.

## Objetivo

Durante a Fase 1, responder:

- qual é a linguagem principal;
- qual framework está sustentando a aplicação;
- qual tecnologia de persistência é usada;
- como a arquitetura está organizada hoje;
- onde estão os arquivos de maior risco.

## Heurísticas por linguagem e framework

### Python

Sinais comuns:

- `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`
- imports como `flask`, `django`, `fastapi`, `sqlalchemy`, `sqlite3`
- arquivos `app.py`, `wsgi.py`, `manage.py`

Frameworks:

- Flask: `from flask import Flask`, `Blueprint`, `app.route`
- Django: `settings.py`, `manage.py`, `urls.py`, `models.Model`
- FastAPI: `from fastapi import FastAPI`, decorators `@app.get`, `@router.post`

Persistência:

- ORM: `SQLAlchemy`, `peewee`, `Django ORM`
- SQL direto: `sqlite3`, `psycopg2`, strings SQL explícitas
- arquivos de banco local: `.db`, `.sqlite`

### JavaScript / Node.js

Sinais comuns:

- `package.json`, `package-lock.json`, `yarn.lock`
- `require(...)` ou `import ... from`
- arquivos `app.js`, `server.js`, `index.js`

Frameworks:

- Express: `const express = require('express')`, `app.get`, `router.post`
- NestJS: `@Module`, `@Controller`, `@Injectable`
- Koa: `new Koa()`, `ctx`

Persistência:

- ORM/ODM: `sequelize`, `typeorm`, `mongoose`, `prisma`
- SQL direto: `sqlite3`, `pg`, `mysql`, queries em string

### Outras stacks

Quando a linguagem não for imediatamente evidente:

- usar extensão de arquivos;
- ler manifesto de dependências;
- identificar ponto de entrada da aplicação;
- inferir framework por imports, decorators, chamadas de boot e convenções de pasta.

## Heurísticas para detectar banco de dados

Procure:

- drivers (`sqlite3`, `psycopg2`, `pg`, `mysql`, `mongodb`)
- connection strings, URIs, hosts, portas e nomes de arquivo;
- queries SQL literais;
- arquivos de migração, seed ou schema;
- models com relacionamento e colunas.

Classifique a persistência em:

- ORM bem definido;
- ORM misturado com SQL manual;
- SQL manual disperso;
- persistência implícita/estado em memória;
- banco não identificado.

## Mapeamento da arquitetura atual

Classifique o projeto usando as categorias abaixo:

### Monolítica em poucos arquivos

Sinais:

- poucas unidades fonte;
- rotas, regras de negócio e acesso a dados no mesmo arquivo;
- bootstrap com lógica de domínio embutida.

### Parcialmente organizada

Sinais:

- há pastas por tipo (`routes`, `models`, `services`), mas responsabilidades ainda vazam;
- duplicação de regras entre camadas;
- acoplamento forte entre rotas e banco.

### Pseudo-MVC

Sinais:

- nomes sugerem MVC, mas controllers fazem SQL, views conhecem regra de negócio ou models formatam HTTP.

### Modularizada com acoplamento alto

Sinais:

- múltiplos módulos, porém dependências cruzadas, globais compartilhados ou serviços multifunção.

## Hotspots prioritários de leitura

Ao inspecionar uma codebase, priorize:

1. ponto de entrada da aplicação;
2. arquivos de rotas/controllers;
3. modelos e camada de dados;
4. configuração e segredos;
5. seeds, migrations e scripts administrativos;
6. middlewares, helpers e utils com muitas responsabilidades.

## Indicadores de risco arquitetural

Procure especialmente por:

- arquivos com muitas responsabilidades;
- queries SQL dentro de handlers HTTP;
- uso de estado global mutável;
- autenticação fake ou ausente;
- segredos hardcoded;
- tratamento genérico de erro;
- logs com dados sensíveis;
- ausência de validação de entrada;
- N+1 e loops com acesso repetido ao banco;
- imports excessivos ou utilitários gigantes.

## Formato mínimo do resumo da Fase 1

Use este template:

```text
PHASE 1: PROJECT ANALYSIS
Language:
Framework:
Persistence:
Domain:
Architecture:
Source files analyzed:
Primary hotspots:
```

## Critério de completude

A Fase 1 só termina quando houver:

- stack identificada;
- arquitetura classificada;
- persistência mapeada;
- hotspots listados;
- base suficiente para iniciar a auditoria com confiança.
