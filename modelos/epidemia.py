
import numpy as np
from core.vecindad import obtener_vecinos_moore

# Estados celulares
SUSCEPTIBLE = 0
INFECTADO = 1
RECUPERADO = 2


def inicializar_epidemia(
    semilla=42,
    distribucion="Aleatoria"
):
    rng = np.random.default_rng(semilla)

    matriz = np.zeros((10, 10), dtype=int)
    tiempo_infeccion = np.zeros((10, 10), dtype=int)

    if distribucion == "Aleatoria":

        posiciones = rng.choice(
            100, size=10, replace=False
        )

    elif distribucion == "Agrupada":

        posiciones = [
            33, 34, 35, 36, 37,
            43, 44, 45, 46, 47
        ]

    elif distribucion == "Dispersa":

        posiciones = [
            0, 4, 8, 22, 26,
            40, 44, 48, 62, 66
        ]

    else:
        raise ValueError("Distribución no válida")

    for posicion in posiciones:
        fila, columna = divmod(posicion, 10)

        matriz[fila, columna] = INFECTADO
        tiempo_infeccion[fila, columna] = 1

    return matriz, tiempo_infeccion


def siguiente_generacion(
    matriz, tiempo_infeccion, umbral=2
):
    nueva_matriz = matriz.copy()
    nuevo_tiempo = tiempo_infeccion.copy()

    filas, columnas = matriz.shape

    for fila in range(filas):
        for columna in range(columnas):

            estado = matriz[fila, columna]

            if estado == SUSCEPTIBLE:

                vecinos = obtener_vecinos_moore(
                    matriz, fila, columna
                )

                infectados = vecinos.count(INFECTADO)

                if infectados >= umbral:
                    nueva_matriz[fila, columna] = INFECTADO
                    nuevo_tiempo[fila, columna] = 1

            elif estado == INFECTADO:

                if tiempo_infeccion[fila, columna] >= 2:
                    nueva_matriz[fila, columna] = RECUPERADO
                    nuevo_tiempo[fila, columna] = 0

                else:
                    nuevo_tiempo[fila, columna] += 1

    return nueva_matriz, nuevo_tiempo


def obtener_estadisticas(matriz):
    return {
        "Susceptibles": int(np.sum(matriz == SUSCEPTIBLE)),
        "Infectados": int(np.sum(matriz == INFECTADO)),
        "Recuperados": int(np.sum(matriz == RECUPERADO))
    }
