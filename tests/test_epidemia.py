
import numpy as np

from core.vecindad import obtener_vecinos_moore

from modelos.epidemia import (
    inicializar_epidemia,
    siguiente_generacion,
    obtener_estadisticas
)


def test_poblacion_inicial():
    m, t = inicializar_epidemia()

    assert m.shape == (10, 10)

    assert obtener_estadisticas(m) == {
        "Susceptibles": 90,
        "Infectados": 10,
        "Recuperados": 0
    }


def test_vecindad_moore():
    m = np.zeros((10, 10))

    assert len(obtener_vecinos_moore(m, 5, 5)) == 8
    assert len(obtener_vecinos_moore(m, 0, 0)) == 3
    assert len(obtener_vecinos_moore(m, 0, 5)) == 5


def test_infeccion_umbral_dos():
    m = np.zeros((10, 10), dtype=int)
    t = np.zeros_like(m)

    m[4, 4] = 1
    m[4, 5] = 1

    t[m == 1] = 1

    nueva, _ = siguiente_generacion(m, t, 2)

    assert nueva[5, 5] == 1


def test_infeccion_umbral_tres():
    m = np.zeros((10, 10), dtype=int)
    t = np.zeros_like(m)

    m[4, 4] = 1
    m[4, 5] = 1

    t[m == 1] = 1

    nueva, _ = siguiente_generacion(m, t, 3)

    assert nueva[5, 5] == 0

    m[5, 4] = 1
    t[5, 4] = 1

    nueva, _ = siguiente_generacion(m, t, 3)

    assert nueva[5, 5] == 1


def test_recuperacion():
    m = np.zeros((10, 10), dtype=int)
    t = np.zeros_like(m)

    m[5, 5] = 1
    t[5, 5] = 1

    m, t = siguiente_generacion(m, t)

    assert m[5, 5] == 1
    assert t[5, 5] == 2

    m, t = siguiente_generacion(m, t)

    assert m[5, 5] == 2


def test_no_reinfeccion():
    m = np.ones((10, 10), dtype=int)
    t = np.ones_like(m)

    m[5, 5] = 2
    t[5, 5] = 0

    nueva, _ = siguiente_generacion(m, t)

    assert nueva[5, 5] == 2


def test_actualizacion_simultanea():
    m = np.zeros((10, 10), dtype=int)
    t = np.zeros_like(m)

    m[0, 0] = 1
    m[0, 1] = 1

    t[m == 1] = 1

    original = m.copy()
    nueva, _ = siguiente_generacion(m, t)

    assert np.array_equal(m, original)
    assert nueva[1, 0] == 1
    assert nueva[2, 0] == 0
