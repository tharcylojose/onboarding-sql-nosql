-- Schema do banco relacional (PostgreSQL)
-- Guarda dados estruturados: departamentos, cargos, funcionários

CREATE TABLE IF NOT EXISTS departamentos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS cargos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    nivel VARCHAR(30) NOT NULL DEFAULT 'junior' -- estagiario, junior, pleno, senior
);

CREATE TABLE IF NOT EXISTS funcionarios (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    data_admissao DATE NOT NULL DEFAULT CURRENT_DATE,
    departamento_id INT REFERENCES departamentos(id),
    cargo_id INT REFERENCES cargos(id),
    status VARCHAR(30) NOT NULL DEFAULT 'em_onboarding' -- em_onboarding, ativo, atrasado
);

CREATE TABLE IF NOT EXISTS historico_status (
    id SERIAL PRIMARY KEY,
    funcionario_id INT REFERENCES funcionarios(id),
    status_anterior VARCHAR(30),
    status_novo VARCHAR(30),
    alterado_em TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Dados iniciais (seed básico)
INSERT INTO departamentos (nome) VALUES
    ('Tecnologia'),
    ('Financeiro'),
    ('Recursos Humanos')
ON CONFLICT (nome) DO NOTHING;

INSERT INTO cargos (nome, nivel) VALUES
    ('Desenvolvedor Backend', 'junior'),
    ('Analista Financeiro', 'pleno'),
    ('Analista de RH', 'junior'),
    ('Estagiário de TI', 'estagiario')
ON CONFLICT DO NOTHING;
