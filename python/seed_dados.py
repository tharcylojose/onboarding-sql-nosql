"""
Script de ETL/seed: popula PostgreSQL (dados estruturados) e MongoDB
(checklist de onboarding, feedback) com dados fake, ligados pelo
mesmo funcionario_id.
"""
import random
from datetime import date, timedelta

from faker import Faker
from conexoes import get_postgres_connection, get_mongo_database

fake = Faker("pt_BR")

CHECKLISTS_POR_CARGO = {
    "Desenvolvedor Backend": [
        "Configurar ambiente de desenvolvimento",
        "Acesso ao repositório Git",
        "Treinamento de segurança da informação",
        "Reunião 1:1 com o gestor",
        "Configurar VPN",
    ],
    "Analista Financeiro": [
        "Acesso ao sistema ERP",
        "Treinamento de compliance",
        "Reunião com o time financeiro",
        "Assinar termo de confidencialidade",
    ],
    "Analista de RH": [
        "Acesso ao sistema de RH",
        "Treinamento de LGPD",
        "Reunião com o time de RH",
    ],
    "Estagiário de TI": [
        "Configurar notebook",
        "Acesso ao Git",
        "Treinamento básico de segurança",
    ],
}


def popular_postgres(n_funcionarios=10):
    """Insere funcionários fake no PostgreSQL e retorna a lista de IDs criados."""
    conn = get_postgres_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, nome FROM departamentos")
    departamentos = cur.fetchall()

    cur.execute("SELECT id, nome FROM cargos")
    cargos = cur.fetchall()

    ids_criados = []

    for _ in range(n_funcionarios):
        nome = fake.name()
        email = fake.unique.email()
        dias_atras = random.randint(0, 25)
        data_admissao = date.today() - timedelta(days=dias_atras)
        departamento = random.choice(departamentos)
        cargo = random.choice(cargos)

        cur.execute(
            """
            INSERT INTO funcionarios (nome, email, data_admissao, departamento_id, cargo_id, status)
            VALUES (%s, %s, %s, %s, %s, 'em_onboarding')
            RETURNING id
            """,
            (nome, email, data_admissao, departamento[0], cargo[0]),
        )
        novo_id = cur.fetchone()[0]
        ids_criados.append({"id": novo_id, "nome": nome, "cargo": cargo[1]})

    conn.commit()
    cur.close()
    conn.close()
    print(f"✅ {n_funcionarios} funcionários inseridos no PostgreSQL.")
    return ids_criados


def popular_mongo(funcionarios):
    """Cria o documento de onboarding (checklist, feedback) no MongoDB
    para cada funcionário criado no PostgreSQL."""
    db = get_mongo_database()
    colecao = db["onboarding_checklist"]

    for func in funcionarios:
        tarefas_base = CHECKLISTS_POR_CARGO.get(func["cargo"], ["Tarefa genérica de onboarding"])
        checklist = [
            {"tarefa": tarefa, "concluido": random.choice([True, False])}
            for tarefa in tarefas_base
        ]

        documento = {
            "funcionario_id": func["id"],
            "checklist": checklist,
            "feedback_gestor": fake.sentence(nb_words=10) if random.random() > 0.3 else None,
            "campos_extras": {
                "acesso_vpn_solicitado": random.choice([True, False]),
                "equipamento": random.choice(["notebook", "notebook + monitor externo", "desktop"]),
            },
        }
        colecao.insert_one(documento)

    print(f"✅ {len(funcionarios)} documentos de checklist inseridos no MongoDB.")


if __name__ == "__main__":
    funcionarios = popular_postgres(n_funcionarios=10)
    popular_mongo(funcionarios)
    print("🎉 Seed concluído. Bancos populados e ligados por funcionario_id.")
