"""
Gera um relatório com pandas: lista de funcionários com onboarding
atrasado (mais de 15 dias e ainda não ativo) e um resumo geral.
"""
from datetime import date

import pandas as pd

from integracao import montar_visao_completa


def gerar_relatorio():
    dados = montar_visao_completa()

    linhas = []
    for func in dados:
        onboarding = func.get("onboarding") or {}
        checklist = onboarding.get("checklist", [])
        total = len(checklist)
        concluidos = sum(1 for item in checklist if item["concluido"])
        percentual = round((concluidos / total) * 100, 1) if total else 0
        dias_desde_admissao = (date.today() - func["data_admissao"]).days

        linhas.append({
            "id": func["id"],
            "nome": func["nome"],
            "departamento": func["departamento"],
            "cargo": func["cargo"],
            "status": func["status"],
            "dias_desde_admissao": dias_desde_admissao,
            "checklist_concluido_pct": percentual,
        })

    df = pd.DataFrame(linhas)

    print("📊 Resumo geral:\n")
    print(df.to_string(index=False))

    print("\n⚠️  Onboarding atrasado (>15 dias e ainda não ativo):\n")
    atrasados = df[(df["dias_desde_admissao"] > 15) & (df["status"] != "ativo")]
    if atrasados.empty:
        print("Nenhum funcionário atrasado. 🎉")
    else:
        print(atrasados.to_string(index=False))

    return df


if __name__ == "__main__":
    gerar_relatorio()
