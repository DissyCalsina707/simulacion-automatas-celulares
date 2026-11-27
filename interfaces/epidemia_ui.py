
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from io import BytesIO

from modelos.epidemia import (
    inicializar_epidemia,
    siguiente_generacion,
    obtener_estadisticas
)
from experimentos.epidemia import (
    calcular_indicadores,
    comparar_experimentos
)
from visualizacion.graficos import graficar_epidemia


def reiniciar(semilla, distribucion):

    matriz, tiempo = inicializar_epidemia(
        semilla, distribucion
    )

    st.session_state.epidemia_matriz = matriz
    st.session_state.epidemia_tiempo = tiempo
    st.session_state.epidemia_generacion = 0

    st.session_state.epidemia_cuadriculas = [
        matriz.copy()
    ]

    st.session_state.epidemia_historial = [
        {
            "Generación": 0,
            **obtener_estadisticas(matriz)
        }
    ]


def avanzar(umbral):

    matriz, tiempo = siguiente_generacion(
        st.session_state.epidemia_matriz,
        st.session_state.epidemia_tiempo,
        umbral
    )

    st.session_state.epidemia_matriz = matriz
    st.session_state.epidemia_tiempo = tiempo
    st.session_state.epidemia_generacion += 1

    st.session_state.epidemia_cuadriculas.append(
        matriz.copy()
    )

    st.session_state.epidemia_historial.append({
        "Generación":
            st.session_state.epidemia_generacion,
        **obtener_estadisticas(matriz)
    })


def mostrar_epidemia():

    st.title("🦠 Propagación de una epidemia")

    st.write(
        "Simulación mediante autómatas celulares "
        "con vecindad de Moore."
    )

    # Configuración
    st.sidebar.subheader("Configuración")

    umbral = st.sidebar.selectbox(
        "Umbral de infección",
        [2, 3]
    )

    distribucion = st.sidebar.selectbox(
        "Distribución inicial",
        ["Aleatoria", "Agrupada", "Dispersa"]
    )

    semilla = st.sidebar.number_input(
        "Semilla aleatoria",
        min_value=0,
        max_value=999999,
        value=42,
        step=1,
        disabled=distribucion != "Aleatoria"
    )

    configuracion = (
        umbral, semilla, distribucion
    )

    if (
        st.session_state.get(
            "epidemia_configuracion"
        ) != configuracion
        or "epidemia_cuadriculas"
        not in st.session_state
    ):

        reiniciar(semilla, distribucion)

        st.session_state.epidemia_configuracion = (
            configuracion
        )

    datos = obtener_estadisticas(
        st.session_state.epidemia_matriz
    )

    finalizada = datos["Infectados"] == 0

    # Contadores
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Susceptibles",
        datos["Susceptibles"]
    )

    col2.metric(
        "Infectados",
        datos["Infectados"]
    )

    col3.metric(
        "Recuperados",
        datos["Recuperados"]
    )

    # Controles
    boton1, boton2, boton3 = st.columns(3)

    with boton1:

        if st.button("🔄 Reiniciar"):
            reiniciar(semilla, distribucion)
            st.rerun()

    with boton2:

        if st.button(
            "▶ Siguiente generación",
            disabled=finalizada
        ):
            avanzar(umbral)
            st.rerun()

    with boton3:

        if st.button(
            "⏩ Ejecutar hasta finalizar",
            disabled=finalizada
        ):

            while obtener_estadisticas(
                st.session_state.epidemia_matriz
            )["Infectados"] > 0:

                avanzar(umbral)

            st.rerun()

    izquierda, derecha = st.columns(2)

    # Visualización de generaciones
    with izquierda:

        actual = (
            st.session_state.epidemia_generacion
        )

        opciones = list(range(actual + 1))

        generacion = st.selectbox(
            "Visualizar generación",
            opciones,
            index=actual,
            key=f"epidemia_vista_{actual}"
        )

        matriz_visual = (
            st.session_state
            .epidemia_cuadriculas[generacion]
        )

        fig = graficar_epidemia(
            matriz_visual,
            generacion
        )

        st.pyplot(fig, width=450)

        imagen = BytesIO()

        fig.savefig(
            imagen,
            format="png",
            dpi=150,
            bbox_inches="tight"
        )

        st.download_button(
            "📥 Descargar imagen PNG",
            data=imagen.getvalue(),
            file_name=(
                f"epidemia_{distribucion}_"
                f"umbral{umbral}_"
                f"semilla{semilla}_"
                f"gen{generacion}.png"
            ),
            mime="image/png"
        )

        plt.close(fig)

    # Resultados
    with derecha:

        st.subheader("Evolución de la epidemia")

        df = pd.DataFrame(
            st.session_state.epidemia_historial
        )

        st.line_chart(
            df,
            x="Generación",
            y=[
                "Susceptibles",
                "Infectados",
                "Recuperados"
            ],
            color=[
                "#4CAF50",
                "#F44336",
                "#2196F3"
            ]
        )

        st.dataframe(
            df,
            hide_index=True
        )

        exportacion = df.assign(
            Umbral=umbral,
            Distribucion=distribucion,
            Semilla=semilla
        )

        st.download_button(
            "📥 Descargar resultados CSV",
            data=exportacion.to_csv(
                index=False
            ),
            file_name=(
                f"epidemia_{distribucion}_"
                f"umbral{umbral}_"
                f"semilla{semilla}.csv"
            ),
            mime="text/csv"
        )

    if finalizada:

        st.success(
            "La epidemia ha finalizado. "
            "No quedan personas infectadas."
        )

    st.divider()
    st.header("Indicadores de la epidemia")

    if finalizada:

        indicadores = calcular_indicadores(df)

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Duración",
            indicadores["Duración"]
        )

        c2.metric(
            "Pico de infección",
            indicadores["Pico de infección"]
        )

        c3.metric(
            "Generación del pico",
            indicadores["Generación del pico"]
        )

        c4, c5, c6 = st.columns(3)

        c4.metric(
            "Total afectados",
            indicadores["Total afectados"]
        )

        c5.metric(
            "Población afectada",
            f'{indicadores["Porcentaje afectado"]}%'
        )

        c6.metric(
            "Nunca infectados",
            indicadores["Nunca infectados"]
        )

    else:
        st.info(
            "Finaliza la simulación para consultar "
            "los indicadores definitivos."
        )

    st.divider()
    st.header("Comparación de experimentos")

    st.write(
        "Comparación de los dos umbrales y las "
        "tres distribuciones iniciales."
    )

    if st.button("Ejecutar todos los experimentos"):

        st.session_state.comparacion_epidemia = (
            comparar_experimentos(semilla)
        )

        st.session_state.comparacion_semilla = semilla

    if "comparacion_epidemia" in st.session_state:

        comparacion = (
            st.session_state.comparacion_epidemia
        )

        st.caption(
            "Semilla utilizada: "
            f"{st.session_state.comparacion_semilla}"
        )

        st.dataframe(
            comparacion,
            hide_index=True
        )

        st.bar_chart(
            comparacion,
            x="Experimento",
            y="Total afectados"
        )

        st.download_button(
            "Descargar comparación CSV",
            data=comparacion.to_csv(index=False),
            file_name="comparacion_experimentos.csv",
            mime="text/csv"
        )
