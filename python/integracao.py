"""
Camada de integração: busca dados relacionais (PostgreSQL) e documentos
flexíveis (MongoDB), junta os dois pelo funcionario_id, e aplica a regra
de negócio: se todo o checklist estiver concluído, o status do
funcionário passa para 'ativo' no PostgreSQL.
"""
from conexoes import get_postgres_connection, get_mongo_database


def buscar_funcionarios_postgres():
    """Retorna todos os funcionários com nome de departamento e cargo já resolvidos."""
    conn = get_postgres_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT f.id, f.nome, f.email, f.data_admissao, f.status,
               d.nome AS departamento, c.nome AS cargo
        FROM funcionarios f
        JOIN departamentos d ON f.departamento_id = d.id
        JOIN cargos c ON f.cargo_id = c.id
        ORDER BY f.id
        """
    )
    colunas = [desc[0] for desc in cur.description]
    resultado = [dict(zip(colunas, linha)) for linha in cur.fetchall()]
    cur.close()
    conn.close()
    return resultado


def buscar_checklist_mongo(funcionario_id):
    """Retorna o documento de onboarding do MongoDB para um funcionário."""
    db = get_mongo_database()
    return db["onboarding_checklist"].find_one({"funcionario_id": funcionario_id}, {"_id": 0})


def montar_visao_completa():
    """Junta SQL + NoSQL num único objeto por funcionário."""
    funcionarios = buscar_funcionarios_postgres()
    visao_completa = []

    for func in funcionarios:
        checklist_doc = buscar_checklist_mongo(func["id"])
        func["onboarding"] = checklist_doc
        visao_completa.append(func)

    return visao_completa


def atualizar_status_conforme_checklist():
    """
    Regra de negócio: se 100% do checklist estiver concluído,
    atualiza o status do funcionário para 'ativo' no PostgreSQL
    e registra a mudança em historico_status.
    """
    dados = montar_visao_completa()
    conn = get_postgres_connection()
    cur = conn.cursor()
    atualizados = 0

    for func in dados:
        onboarding = func.get("onboarding")
        if not onboarding:
            continue

        checklist = onboarding.get("checklist", [])
        if checklist and all(item["concluido"] for item in checklist):
            if func["status"] != "ativo":
                cur.execute(
                    "UPDATE funcionarios SET status = 'ativo' WHERE id = %s",
                    (func["id"],),
                )
                cur.execute(
                    """
                    INSERT INTO historico_status (funcionario_id, status_anterior, status_novo)
                    VALUES (%s, %s, 'ativo')
                    """,
                    (func["id"], func["status"]),
                )
                atualizados += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"✅ {atualizados} funcionário(s) atualizado(s) para status 'ativo'.")


if __name__ == "__main__":
    atualizar_status_conforme_checklist()

    print("\n📋 Visão completa (SQL + NoSQL):\n")
    for func in montar_visao_completa():
        print(f"- {func['nome']} ({func['cargo']}, {func['departamento']}) — status: {func['status']}")
