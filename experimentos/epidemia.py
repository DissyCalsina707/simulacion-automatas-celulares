
import pandas as pd

from modelos.epidemia import (
    inicializar_epidemia,
    siguiente_generacion,
    obtener_estadisticas
)


def ejecutar_experimento(
    umbral=2,
    distribucion="Aleatoria",
    semilla=42
):

    matriz, tiempo = inicializar_epidemia(
        semilla, distribucion
    )

    generacion = 0

    historial = [
        {
            "Generación": generacion,
            **obtener_estadisticas(matriz)
        }
    ]

    while obtener_estadisticas(matriz)["Infectados"] > 0:

        matriz, tiempo = siguiente_generacion(
            matriz, tiempo, umbral
        )

        generacion += 1

        historial.append({
            "Generación": generacion,
            **obtener_estadisticas(matriz)
        })

    return pd.DataFrame(historial)


def calcular_indicadores(df):

    inicial = df.iloc[0]
    final = df.iloc[-1]

    pico = df["Infectados"].max()
    indice_pico = df["Infectados"].idxmax()

    poblacion = (
        inicial["Susceptibles"]
        + inicial["Infectados"]
        + inicial["Recuperados"]
    )

    afectados = poblacion - final["Susceptibles"]

    return {
        "Duración": int(final["Generación"]),
        "Pico de infección": int(pico),
        "Generación del pico": int(
            df.loc[indice_pico, "Generación"]
        ),
        "Total afectados": int(afectados),
        "Porcentaje afectado": round(
            afectados / poblacion * 100, 2
        ),
        "Nunca infectados": int(
            final["Susceptibles"]
        )
    }


def comparar_experimentos(semilla=42):

    configuraciones = [
        ("E1", 2, "Aleatoria"),
        ("E2", 3, "Aleatoria"),
        ("E3.1", 2, "Agrupada"),
        ("E3.2", 3, "Agrupada"),
        ("E3.3", 2, "Dispersa"),
        ("E3.4", 3, "Dispersa")
    ]

    resultados = []

    for nombre, umbral, distribucion in configuraciones:

        df = ejecutar_experimento(
            umbral, distribucion, semilla
        )

        indicadores = calcular_indicadores(df)

        resultados.append({
            "Experimento": nombre,
            "Umbral": umbral,
            "Distribución": distribucion,
            "Semilla": semilla if distribucion == "Aleatoria" else None,
            **indicadores
        })

    return pd.DataFrame(resultados)
