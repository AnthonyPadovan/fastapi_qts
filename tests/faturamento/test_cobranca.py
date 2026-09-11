import time

import pytest

from app.faturamento.cobranca import processar_cobranca


@pytest.mark.parametrize(
    "valor_base, plano, dias_atraso",
    [
        (0, "ESSENCIAL", 0),
        (-100, "ESSENCIAL", 0),
        (100, "ESSENCIAL", -1),
    ],
)
def test_entradas_invalidas(valor_base, plano, dias_atraso):
    assert processar_cobranca(valor_base, plano, dias_atraso) == -1.0


@pytest.mark.parametrize(
    "valor_base, plano, dias_atraso",
    [
        (100, "DIAMANTE", 0),
        (100, "", 0),
    ],
)
def test_planos_invalidos(valor_base, plano, dias_atraso):
    assert processar_cobranca(valor_base, plano, dias_atraso) == -2.0


@pytest.mark.parametrize(
    "valor_base, plano, dias_atraso, valor_esperado",
    [
        (100, " avancado ", 0, 90.00),
        (100, "elite", 0, 80.00),
    ],
)
def test_normalizacao_do_plano(
    valor_base, plano, dias_atraso, valor_esperado
):
    assert processar_cobranca(
        valor_base, plano, dias_atraso
    ) == valor_esperado


@pytest.mark.parametrize(
    "valor_base, plano, dias_atraso, valor_esperado",
    [
        (100, "ESSENCIAL", 0, 100.00),
        (100, "AVANCADO", 0, 90.00),
        (100, "ELITE", 0, 80.00),
    ],
)
def test_descontos_com_pagamento_em_dia(
    valor_base, plano, dias_atraso, valor_esperado
):
    assert processar_cobranca(
        valor_base, plano, dias_atraso
    ) == valor_esperado


@pytest.mark.parametrize(
    "valor_base, plano, dias_atraso, valor_esperado",
    [
        (100, "ESSENCIAL", 1, 106.50),
        (100, "AVANCADO", 15, 102.75),
        (100, "ELITE", 16, 112.80),
    ],
)
def test_valores_de_fronteira_do_atraso(
    valor_base, plano, dias_atraso, valor_esperado
):
    assert processar_cobranca(
        valor_base, plano, dias_atraso
    ) == valor_esperado


def test_arredondamento_para_duas_casas_decimais():
    assert processar_cobranca(99.99, "AVANCADO", 1) == 96.44


def test_tempo_maximo_de_execucao():
    inicio = time.perf_counter()

    processar_cobranca(100, "ESSENCIAL", 10)

    fim = time.perf_counter()

    tempo_total = fim - inicio

    assert tempo_total < 0.06