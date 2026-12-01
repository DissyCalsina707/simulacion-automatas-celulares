
import pandas as pd

from modelos.hormigas import (
    inicializar_hormigas,
    siguiente_iteracion,
    obtener_estadisticas
)


# Ejecutar un experimento completo

def ejecutar_experimento(
    cantidad=30,
    evaporacion=0.05,
    probabilidad=0.70,
    semilla=42
):

    simulacion = inicializar_hormigas(
        semilla=semilla,
        cantidad_hormigas=cantidad
    )

    simulacion["evaporacion"] = evaporacion
    simulacion["probabilidad_guiada"] = probabilidad

    historial = [
        obtener_estadisticas(simulacion)
    ]

    while not simulacion["finalizada"]:

        siguiente_iteracion(simulacion)

        historial.append(
            obtener_estadisticas(simulacion)
        )

    return pd.DataFrame(historial)


# Calcular indicadores de rendimiento

def calcular_indicadores(df):

    inicial = df.iloc[0]
    final = df.iloc[-1]

    alimento_inicial = int(
        inicial["Alimento disponible"]
        + inicial["Alimento transportado"]
        + inicial["Alimento entregado"]
    )

    entregado = int(final["Alimento entregado"])
    iteraciones = int(final["Iteracion"])

    entregas = df[
        df["Alimento entregado"] > 0
    ]

    primera_entrega = (
        int(entregas.iloc[0]["Iteracion"])
        if not entregas.empty
        else None
    )

    conservacion = (
        df["Alimento disponible"]
        + df["Alimento transportado"]
        + df["Alimento entregado"]
    ).eq(alimento_inicial).all()

    return {
        "Iteraciones": iteraciones,

        "Alimento entregado": entregado,

        "Porcentaje entregado": round(
            entregado / alimento_inicial * 100, 2
        ),

        "Primera entrega": primera_entrega,

        "Pico de recolectoras": int(
            df["Recolectoras"].max()
        ),

        "Eficiencia": round(
            entregado / iteraciones, 4
        ) if iteraciones > 0 else 0,

        "Eficiencia individual": round(
            entregado / (
                int(inicial["Hormigas"]) * iteraciones
            ), 6
        ) if iteraciones > 0 and inicial["Hormigas"] > 0 else 0,

        "Eficiencia individual": round(
            entregado / (
                int(inicial["Hormigas"]) * iteraciones
            ), 6
        ) if iteraciones > 0 and inicial["Hormigas"] > 0 else 0,

        "Recoleccion completa": (
            entregado == alimento_inicial
        ),

        "Conservacion": bool(conservacion)
    }


# Comparar configuraciones experimentales

def comparar_experimentos(semilla=42):

    escenarios = [

        # E1: Cantidad de hormigas

        ("E1.1", 10, 0.05, 0.70),
        ("E1.2", 30, 0.05, 0.70),
        ("E1.3", 60, 0.05, 0.70),

        # E2: Evaporacion

        ("E2.1", 30, 0.01, 0.70),
        ("E2.2", 30, 0.05, 0.70),
        ("E2.3", 30, 0.15, 0.70),

        # E3: Movimiento guiado

        ("E3.1", 30, 0.05, 0.00),
        ("E3.2", 30, 0.05, 0.70),
        ("E3.3", 30, 0.05, 1.00)
    ]

    resultados = []
    cache = {}

    for nombre, cantidad, evaporacion, probabilidad in escenarios:

        clave = (
            cantidad,
            evaporacion,
            probabilidad,
            semilla
        )

        if clave not in cache:

            df = ejecutar_experimento(
                cantidad,
                evaporacion,
                probabilidad,
                semilla
            )

            cache[clave] = calcular_indicadores(df)

        resultados.append({

            "Experimento": nombre,

            "Hormigas": cantidad,

            "Evaporacion (%)": evaporacion * 100,

            "Movimiento guiado (%)": probabilidad * 100,

            "Semilla": semilla,

            **cache[clave]
        })

    return pd.DataFrame(resultados)

# Ejecutar experimentos con multiples semillas

def comparar_repeticiones(
    semillas=(42, 100, 200, 300, 400)
):

    resultados = []

    for semilla in semillas:

        tabla = comparar_experimentos(
            semilla=semilla
        )

        resultados.append(tabla)

    detalle = pd.concat(
        resultados,
        ignore_index=True
    )

    # Resumen estadistico por escenario

    resumen = detalle.groupby(
        [
            "Experimento",
            "Hormigas",
            "Evaporacion (%)",
            "Movimiento guiado (%)"
        ],
        sort=False
    ).agg(

        Repeticiones=(
            "Semilla", "count"
        ),

        Alimento_promedio=(
            "Alimento entregado", "mean"
        ),

        Alimento_desviacion=(
            "Alimento entregado", "std"
        ),

        Porcentaje_promedio=(
            "Porcentaje entregado", "mean"
        ),

        Iteraciones_promedio=(
            "Iteraciones", "mean"
        ),

        Iteraciones_desviacion=(
            "Iteraciones", "std"
        ),

        Eficiencia_promedio=(
            "Eficiencia", "mean"
        ),

        Eficiencia_desviacion=(
            "Eficiencia", "std"
        ),

        Eficiencia_individual_promedio=(
            "Eficiencia individual", "mean"
        ),

        Recolecciones_completas=(
            "Recoleccion completa", "sum"
        ),

        Conservacion_correcta=(
            "Conservacion", "all"
        )

    ).reset_index()

    return detalle, resumen.round(6)
