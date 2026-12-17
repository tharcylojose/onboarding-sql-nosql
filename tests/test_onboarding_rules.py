"""Testes automatizados das regras de negócio SQL + NoSQL e cálculo de SLA."""
import pandas as pd


def calcular_pct_checklist(checklist):
    if not checklist:
        return 0.0
    concluidos = sum(1 for item in checklist if item.get("concluido"))
    return round((concluidos / len(checklist)) * 100, 1)


def deve_promover_para_ativo(status_atual, checklist):
    return bool(checklist) and all(item.get("concluido") for item in checklist) and status_atual != "ativo"


def test_regra_promocao_100_porcento_checklist():
    completo = [{"item": "Conta Git", "concluido": True}, {"item": "VPN", "concluido": True}]
    parcial = [{"item": "Conta Git", "concluido": True}, {"item": "VPN", "concluido": False}]

    assert calcular_pct_checklist(completo) == 100.0
    assert calcular_pct_checklist(parcial) == 50.0
    assert deve_promover_para_ativo("em_onboarding", completo) is True
    assert deve_promover_para_ativo("ativo", completo) is False
    assert deve_promover_para_ativo("em_onboarding", parcial) is False


def test_filtro_sla_onboarding_atrasado_pandas():
    df = pd.DataFrame(
        [
            {"id": 1, "nome": "Ana", "status": "em_onboarding", "dias_desde_admissao": 21},
            {"id": 2, "nome": "Bruno", "status": "ativo", "dias_desde_admissao": 30},
            {"id": 3, "nome": "Carla", "status": "em_onboarding", "dias_desde_admissao": 10},
        ]
    )
    atrasados = df[(df["dias_desde_admissao"] > 15) & (df["status"] != "ativo")]
    assert len(atrasados) == 1
    assert atrasados.iloc[0]["nome"] == "Ana"
