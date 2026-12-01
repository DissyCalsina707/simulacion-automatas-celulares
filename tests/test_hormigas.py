
import numpy as np
import pytest

from modelos.hormigas import (
    inicializar_hormigas,
    obtener_vecinos,
    siguiente_iteracion,
    depositar_feromona,
    evaporar_feromonas,
    gestionar_alimento,
    seleccionar_movimiento,
    EXPLORADORA,
    RECOLECTORA,
    MAX_ITERACIONES
)


# Prueba 1: Condiciones iniciales

def test_condiciones_iniciales():

    s = inicializar_hormigas()

    assert len(s["hormigas"]) == 30
    assert s["alimento"].sum() == 160
    assert s["iteracion"] == 0

    assert s["alimento"].shape == (50, 50)

    assert all(
        h.estado == EXPLORADORA
        for h in s["hormigas"]
    )


# Prueba 2: Vecindad de Moore

def test_vecindad_moore():

    s = inicializar_hormigas()

    assert len(obtener_vecinos(s, 25, 25)) == 8
    assert len(obtener_vecinos(s, 0, 0)) == 3
    assert len(obtener_vecinos(s, 0, 25)) == 5


# Prueba 3: Movimiento y memoria

def test_movimiento_hormigas():

    s = inicializar_hormigas()

    anteriores = [
        (h.x, h.y) for h in s["hormigas"]
    ]

    siguiente_iteracion(s)

    for h, anterior in zip(
        s["hormigas"], anteriores
    ):

        distancia = max(
            abs(h.x - anterior[0]),
            abs(h.y - anterior[1])
        )

        assert distancia == 1
        assert 0 <= h.x < 50
        assert 0 <= h.y < 50

        assert (h.x, h.y) in h.memoria

    assert s["iteracion"] == 1


# Prueba 4: Recoleccion de alimento

def test_recoleccion():

    s = inicializar_hormigas()

    h = s["hormigas"][0]

    h.x, h.y = 5, 5

    gestionar_alimento(s, h)

    assert h.estado == RECOLECTORA
    assert h.carga == 1
    assert s["alimento"][5, 5] == 19


# Prueba 5: Entrega de alimento

def test_entrega():

    s = inicializar_hormigas()

    h = s["hormigas"][0]

    h.estado = RECOLECTORA
    h.carga = 1
    h.x, h.y = s["hormiguero"]

    gestionar_alimento(s, h)

    assert h.estado == EXPLORADORA
    assert h.carga == 0
    assert s["alimento_entregado"] == 1


# Prueba 6: Deposito de feromonas

def test_deposito_feromonas():

    s = inicializar_hormigas()

    h = s["hormigas"][0]

    depositar_feromona(s, h)

    assert s["feromona_ida"].sum() == 1.0

    h.estado = RECOLECTORA

    depositar_feromona(s, h)

    assert s["feromona_regreso"].sum() == 2.0


# Prueba 7: Evaporacion

def test_evaporacion():

    s = inicializar_hormigas()

    s["feromona_ida"][10, 10] = 100.0
    s["feromona_regreso"][20, 20] = 50.0

    evaporar_feromonas(s)

    assert s["feromona_ida"][10, 10] == pytest.approx(95.0)

    assert s["feromona_regreso"][20, 20] == pytest.approx(47.5)


# Prueba 8: Conservacion del alimento

def test_conservacion_alimento():

    s = inicializar_hormigas()

    for _ in range(500):

        siguiente_iteracion(s)

        disponible = s["alimento"].sum()

        transportado = sum(
            h.carga for h in s["hormigas"]
        )

        entregado = s["alimento_entregado"]

        assert disponible + transportado + entregado == 160

        assert np.all(s["alimento"] >= 0)

        assert len(s["hormigas"]) == 30


# Prueba 9: Reproducibilidad

def test_reproducibilidad():

    s1 = inicializar_hormigas(semilla=42)
    s2 = inicializar_hormigas(semilla=42)

    for _ in range(100):

        siguiente_iteracion(s1)
        siguiente_iteracion(s2)

    assert np.array_equal(
        s1["alimento"],
        s2["alimento"]
    )

    assert np.array_equal(
        s1["feromona_regreso"],
        s2["feromona_regreso"]
    )

    assert [
        (h.x, h.y, h.estado, h.carga)
        for h in s1["hormigas"]
    ] == [
        (h.x, h.y, h.estado, h.carga)
        for h in s2["hormigas"]
    ]


# Prueba 10: Limite de iteraciones

def test_finalizacion():

    s = inicializar_hormigas()

    s["iteracion"] = MAX_ITERACIONES - 1

    siguiente_iteracion(s)

    assert s["finalizada"] is True
    assert s["iteracion"] == MAX_ITERACIONES

    siguiente_iteracion(s)

    assert s["iteracion"] == MAX_ITERACIONES
