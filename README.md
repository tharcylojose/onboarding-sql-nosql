# Sistema de Onboarding — SQL + NoSQL + Python

Projeto de portfólio que demonstra **polyglot persistence**: uso combinado
de PostgreSQL (dados estruturados) e MongoDB (dados flexíveis), integrados
por scripts Python.

Roda 100% local — sem AWS, Azure, GCP ou qualquer conta em nuvem.

## Por que dois bancos?

- **PostgreSQL**: dados com relacionamento fixo (funcionário → departamento
  → cargo). Isso é relacional por natureza e se beneficia de integridade
  referencial.
- **MongoDB**: checklist de onboarding, que varia de cargo pra cargo, e
  feedback de formato livre. Documento flexível evita colunas nullable
  no SQL.

## Arquitetura

```
PostgreSQL (funcionarios, departamentos, cargos, historico_status)
        ↕ ligados por funcionario_id
MongoDB (onboarding_checklist: checklist, feedback, campos_extras)
        ↕
Python (seed, integração, regra de negócio, relatório, dashboard)
```

## Como rodar

### 1. Subir os bancos com Docker

```bash
docker compose up -d
```

Isso sobe o PostgreSQL (porta 5432, já com o schema criado
automaticamente a partir de `sql/schema.sql`) e o MongoDB (porta 27017).

> Não tem Docker? Instale o PostgreSQL e o MongoDB Community Server
> diretamente (postgresql.org e mongodb.com) e rode `sql/schema.sql`
> manualmente com `psql`.

### 2. Instalar dependências Python

```bash
python -m venv venv
source venv/bin/activate  # no Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Testar as conexões

```bash
python python/conexoes.py
```

### 4. Popular os bancos com dados fake

```bash
python python/seed_dados.py
```

### 5. Rodar a integração (junta SQL + NoSQL e aplica regra de negócio)

```bash
python python/integracao.py
```

### 6. Gerar o relatório

```bash
python python/relatorio.py
```

### 7. Abrir o dashboard (Streamlit)

```bash
streamlit run python/dashboard.py
```

Mostra métricas, progresso do checklist por funcionário, onboardings
atrasados e filtro por departamento, juntando os dados do PostgreSQL e
do MongoDB.

## Configuração

Crie um arquivo `.env` na raiz do projeto a partir do `.env.example`.
As credenciais do exemplo são apenas para uso local com Docker.

## Estrutura de pastas

```
onboarding-project/
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── sql/
│   └── schema.sql
└── python/
    ├── conexoes.py       # conexão com os dois bancos
    ├── seed_dados.py      # popula PostgreSQL + MongoDB com dados fake
    ├── integracao.py      # junta os dois bancos + regra de negócio
    ├── relatorio.py       # relatório com pandas
    └── dashboard.py       # dashboard interativo com Streamlit
```

## Possíveis evoluções

- Expor a integração como API com FastAPI
- Pipeline de CI/CD (GitHub Actions) rodando os testes contra os
  containers do Docker Compose
