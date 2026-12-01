
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time
from experimentos.hormigas import (
    calcular_indicadores,
    comparar_experimentos,
    comparar_repeticiones
)
from io import BytesIO

from modelos.hormigas import (
    inicializar_hormigas,
    siguiente_iteracion,
    obtener_estadisticas
)

from visualizacion.graficos_hormigas import (
    graficar_hormigas
)


# Reiniciar la simulacion

def reiniciar_hormigas(
    semilla,
    cantidad,
    evaporacion,
    probabilidad
):

    simulacion = inicializar_hormigas(
        semilla=semilla,
        cantidad_hormigas=cantidad
    )

    simulacion["evaporacion"] = evaporacion
    simulacion["probabilidad_guiada"] = probabilidad

    st.session_state["simulacion_hormigas"] = simulacion

    st.session_state["historial_hormigas"] = [
        obtener_estadisticas(simulacion)
    ]


# Avanzar una cantidad de iteraciones

def avanzar_hormigas(pasos=1):

    simulacion = st.session_state["simulacion_hormigas"]

    for _ in range(pasos):

        if simulacion["finalizada"]:
            break

        siguiente_iteracion(simulacion)

        st.session_state["historial_hormigas"].append(
            obtener_estadisticas(simulacion)
        )


# Interfaz principal

def mostrar_hormigas():

    st.title("🐜 Civilización de hormigas")

    st.write(
        "Simulación del comportamiento colectivo "
        "mediante la búsqueda de alimento y "
        "la comunicación por feromonas."
    )

    # Configuracion lateral

    st.sidebar.header("Configuración")

    cantidad = st.sidebar.slider(
        "Cantidad de hormigas",
        min_value=10,
        max_value=100,
        value=30,
        step=10
    )

    evaporacion = st.sidebar.slider(
        "Evaporación de feromonas (%)",
        min_value=0,
        max_value=30,
        value=5
    ) / 100

    probabilidad = st.sidebar.slider(
        "Movimiento guiado (%)",
        min_value=0,
        max_value=100,
        value=70,
        step=10
    ) / 100

    semilla = st.sidebar.number_input(
        "Semilla aleatoria",
        min_value=0,
        max_value=999999,
        value=42
    )

    mostrar_feromonas = st.sidebar.checkbox(
        "Mostrar feromonas de regreso",
        value=True
    )

    configuracion = (
        semilla,
        cantidad,
        evaporacion,
        probabilidad
    )

    # Reiniciar cuando cambien los parametros

    if (
        "simulacion_hormigas" not in st.session_state
        or st.session_state.get(
            "configuracion_hormigas"
        ) != configuracion
    ):

        reiniciar_hormigas(*configuracion)

        st.session_state[
            "configuracion_hormigas"
        ] = configuracion

    # Controles

    c1, c2, c3, c4 = st.columns(4)

    if c1.button("Reiniciar"):
        reiniciar_hormigas(*configuracion)

    if c2.button("Avanzar 1"):
        avanzar_hormigas(1)

    if c3.button("Avanzar 100"):
        avanzar_hormigas(100)

    if c4.button("Simular hasta finalizar"):

        with st.spinner("Ejecutando simulación..."):

            avanzar_hormigas(2000)

    # Animacion automatica

    st.subheader("Animación automática")

    a1, a2 = st.columns(2)

    pasos_animacion = a1.selectbox(
        "Iteraciones a animar",
        [50, 100, 200, 500],
        index=1
    )

    velocidad = a2.slider(
        "Velocidad de animación",
        min_value=1,
        max_value=10,
        value=5
    )

    if st.button("▶ Animar hormigas"):

        espacio_animacion = st.empty()
        contador = st.empty()

        simulacion = st.session_state[
            "simulacion_hormigas"
        ]

        for _ in range(pasos_animacion):

            if simulacion["finalizada"]:
                break

            avanzar_hormigas(1)

            fig_animacion = graficar_hormigas(
                simulacion,
                mostrar_feromonas
            )

            espacio_animacion.pyplot(
                fig_animacion,
                width=550
            )

            plt.close(fig_animacion)

            contador.write(
                f"Iteración: {simulacion['iteracion']}"
            )

            time.sleep(0.5 / velocidad)

        espacio_animacion.empty()
        contador.empty()


    # Obtener estado actual

    simulacion = st.session_state["simulacion_hormigas"]

    estadisticas = obtener_estadisticas(simulacion)

    # Indicadores principales

    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        "Iteración",
        estadisticas["Iteracion"]
    )

    m2.metric(
        "Exploradoras",
        estadisticas["Exploradoras"]
    )

    m3.metric(
        "Recolectoras",
        estadisticas["Recolectoras"]
    )

    m4.metric(
        "Alimento entregado",
        estadisticas["Alimento entregado"]
    )

    porcentaje = (
        simulacion["alimento_entregado"]
        / simulacion["alimento_inicial"]
    )

    st.progress(porcentaje)

    st.write(
        f"Alimento entregado: {porcentaje:.2%}"
    )

    if simulacion["finalizada"]:

        st.success(
            simulacion["motivo_finalizacion"]
        )

    # Visualizacion

    st.subheader("Estado de la colonia")

    fig = graficar_hormigas(
        simulacion,
        mostrar_feromonas
    )

    st.pyplot(fig, width=550)

    # Descargar imagen

    imagen = BytesIO()

    fig.savefig(
        imagen,
        format="png",
        dpi=150,
        bbox_inches="tight"
    )

    imagen.seek(0)

    st.download_button(
        "Descargar imagen PNG",
        data=imagen.getvalue(),
        file_name=(
            f"hormigas_{simulacion['iteracion']}.png"
        ),
        mime="image/png"
    )

    plt.close(fig)

    # Historial

    st.subheader("Evolución del alimento")

    df = pd.DataFrame(
        st.session_state["historial_hormigas"]
    )

    st.line_chart(
        df.set_index("Iteracion")[
            [
                "Alimento disponible",
                "Alimento transportado",
                "Alimento entregado"
            ]
        ]
    )

    st.subheader("Evolución de las hormigas")

    st.line_chart(
        df.set_index("Iteracion")[
            [
                "Exploradoras",
                "Recolectoras"
            ]
        ]
    )

    st.subheader("Historial de la simulación")

    st.dataframe(df)

    # Exportar resultados con parametros

    datos = df.assign(
        Semilla=semilla,
        Hormigas_iniciales=cantidad,
        Evaporacion=evaporacion,
        Probabilidad_guiada=probabilidad
    )

    st.download_button(
        "Descargar resultados CSV",
        data=datos.to_csv(index=False).encode("utf-8-sig"),
        file_name="resultados_hormigas.csv",
        mime="text/csv"
    )

    # Indicadores de rendimiento

    st.divider()

    st.subheader("Indicadores de rendimiento")

    indicadores = calcular_indicadores(df)

    i1, i2, i3 = st.columns(3)

    i1.metric(
        "Iteraciones transcurridas",
        indicadores["Iteraciones"]
    )

    i2.metric(
        "Porcentaje entregado",
        f"{indicadores['Porcentaje entregado']}%"
    )

    i3.metric(
        "Primera entrega",
        indicadores["Primera entrega"]
        if indicadores["Primera entrega"] is not None
        else "Pendiente"
    )

    i4, i5, i6 = st.columns(3)

    i4.metric(
        "Pico de recolectoras",
        indicadores["Pico de recolectoras"]
    )

    i5.metric(
        "Unidades por iteración",
        indicadores["Eficiencia"]
    )

    i6.metric(
        "Conservación del alimento",
        "Correcta"
        if indicadores["Conservacion"]
        else "Incorrecta"
    )
    st.metric(
        "Unidades por hormiga e iteración",
        indicadores["Eficiencia individual"]
    )
    if indicadores["Recoleccion completa"]:

        st.success(
            "La colonia entregó todo el alimento."
        )

    # Comparacion de experimentos

    st.divider()

    st.subheader("Comparación de experimentos")

    st.write(
        "Compara la influencia de la población, "
        "la evaporación y el seguimiento de "
        "feromonas sobre la recolección de alimento."
    )

    semilla_experimento = st.number_input(
        "Semilla para los experimentos",
        min_value=0,
        max_value=999999,
        value=42,
        key="semilla_experimentos_hormigas"
    )

    if st.button("Ejecutar todos los experimentos"):

        with st.spinner(
            "Ejecutando los escenarios experimentales..."
        ):

            resultados = comparar_experimentos(
                semilla=semilla_experimento
            )

            st.session_state[
                "comparacion_hormigas"
            ] = resultados

    if "comparacion_hormigas" in st.session_state:

        resultados = st.session_state[
            "comparacion_hormigas"
        ]

        st.caption(
            f"Resultados con semilla "
            f"{resultados['Semilla'].iloc[0]}"
        )

        st.dataframe(resultados)

        st.subheader(
            "Alimento entregado por experimento"
        )

        st.bar_chart(
            resultados.set_index("Experimento")[
                "Alimento entregado"
            ]
        )

        st.subheader(
            "Duración de los experimentos"
        )

        st.bar_chart(
            resultados.set_index("Experimento")[
                "Iteraciones"
            ]
        )

        st.subheader(
            "Eficiencia de recolección"
        )

        st.bar_chart(
            resultados.set_index("Experimento")[
                "Eficiencia"
            ]
        )

        st.download_button(
            "Descargar comparación CSV",
            data=resultados.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="comparacion_hormigas.csv",
            mime="text/csv"
        )

    # Experimentacion con multiples semillas

    st.divider()

    st.subheader("Experimentación estadística")

    st.write(
        "Ejecuta los nueve escenarios utilizando "
        "cinco semillas diferentes para obtener "
        "resultados más representativos."
    )

    st.caption(
        "Semillas: 42, 100, 200, 300 y 400."
    )

    if st.button("Ejecutar experimentos múltiples"):

        with st.spinner(
            "Procesando las simulaciones..."
        ):

            detalle, resumen = comparar_repeticiones()

            st.session_state[
                "detalle_hormigas_multiple"
            ] = detalle

            st.session_state[
                "resumen_hormigas_multiple"
            ] = resumen

    if "resumen_hormigas_multiple" in st.session_state:

        detalle = st.session_state[
            "detalle_hormigas_multiple"
        ]

        resumen = st.session_state[
            "resumen_hormigas_multiple"
        ]

        st.success(
            "Experimentación múltiple finalizada."
        )

        st.subheader("Resumen estadístico")

        st.dataframe(resumen)

        st.subheader("Alimento promedio entregado")

        st.bar_chart(
            resumen.set_index("Experimento")[
                "Alimento_promedio"
            ]
        )

        st.subheader("Eficiencia colectiva promedio")

        st.bar_chart(
            resumen.set_index("Experimento")[
                "Eficiencia_promedio"
            ]
        )

        st.subheader("Eficiencia individual promedio")

        st.bar_chart(
            resumen.set_index("Experimento")[
                "Eficiencia_individual_promedio"
            ]
        )

        st.subheader("Resultados individuales")

        st.dataframe(detalle)

        st.download_button(
            "Descargar resumen estadístico CSV",
            data=resumen.to_csv(
                index=False,
                sep=";",
                decimal=","
            ).encode("utf-8-sig"),
            file_name="resumen_estadistico_hormigas.csv",
            mime="text/csv"
        )

        st.download_button(
            "Descargar las 45 ejecuciones CSV",
            data=detalle.to_csv(
                index=False,
                sep=";",
                decimal=","
            ).encode("utf-8-sig"),
            file_name="experimentos_multiples_hormigas.csv",
            mime="text/csv"
        )
