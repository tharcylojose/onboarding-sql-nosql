# 🗄️ Sistema de Onboarding Híbrido — Persistência Poliglota (PostgreSQL + MongoDB)

[![CI Pipeline](https://github.com/tharcylojose/onboarding-sql-nosql/actions/workflows/ci.yml/badge.svg)](https://github.com/tharcylojose/onboarding-sql-nosql/actions/workflows/ci.yml)
[![Portfólio Live](https://img.shields.io/badge/Terminal_Vivo_%26_SQL_Wasm-tharcylojose.github.io-06B6D4)](https://tharcylojose.github.io/#execucao)

Aplicação de Engenharia de Dados e Back-end em **Python** que demonstra **Persistência Poliglota (*Polyglot Persistence*)** na prática: combinação de **PostgreSQL 16** (integridade relacional ACID para dados cadastrais fixos) e **MongoDB 7** (documentos BSON flexíveis para checklists dinâmicos por cargo), integrados via regras de negócio automatizadas e relatórios analíticos em **Pandas**.

---

## 🖥️ Projeto Rodando na Prática (Execução Real em Docker)

![Execução Real Onboarding SQL + NoSQL](docs/onboarding-polyglot-live.png)

---

## 🏗️ Por que Arquitetura Poliglota (SQL + NoSQL)?

- **PostgreSQL 16 (`funcionarios`, `departamentos`, `cargos`, `historico_status`):** garante integridade referencial, chaves estrangeiras e trilha de auditoria transacional para mudanças de status.
- **MongoDB 7 (`onboarding_checklist`):** armazena listas dinâmicas de tarefas que variam conforme o cargo (ex.: *Desenvolvedor Backend* vs. *Analista Financeiro*), evitando dezenas de colunas nulas ou migrações rígidas de schema.
- **Camada de Integração (`integracao.py` & `relatorio.py`):** cruza as duas bases via `funcionario_id`, promove automaticamente colaboradores com `100%` do checklist concluído para o status `'ativo'` (gravando histórico de auditoria no SQL) e gera indicadores de progresso e atrasos (`> 15 dias`) com **Pandas**.

---

## 🚀 Como Executar Localmente

```bash
# 1. Subir PostgreSQL 16 (porta 5432) e MongoDB 7 (porta 27017)
docker compose up -d

# 2. Criar ambiente virtual e instalar dependências
python -m venv venv
venv\Scripts\activate     # Windows (ou source venv/bin/activate no Linux/macOS)
pip install -r requirements.txt

# 3. Validar conexões, popular bancos, cruzar regras e gerar relatório
python python/conexoes.py
python python/seed_dados.py
python python/integracao.py
python python/relatorio.py
```

## 📁 Estrutura do Projeto

```text
onboarding-sql-nosql/
├── docs/
│   └── onboarding-polyglot-live.png  # Evidência real da execução em Docker
├── python/
│   ├── conexoes.py                   # Clientes PostgreSQL (psycopg2) e MongoDB (pymongo)
│   ├── seed_dados.py                 # Geração de dados correlacionados SQL + NoSQL
│   ├── integracao.py                 # Join híbrido + promoção automática de status ACID
│   └── relatorio.py                  # Consolidação analítica e alerta de SLA com Pandas
├── sql/
│   └── schema.sql                    # Modelo relacional normalizado + tabela de auditoria
├── docker-compose.yml
└── requirements.txt
```
