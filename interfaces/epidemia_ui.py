
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

from modelos.epidemia import (
    inicializar_epidemia,
    siguiente_generacion,
    obtener_estadisticas
)

from visualizacion.graficos import graficar_epidemia


def reiniciar(semilla):

    matriz, tiempo = inicializar_epidemia(semilla)

    st.session_state.epidemia_matriz = matriz
    st.session_state.epidemia_tiempo = tiempo
    st.session_state.epidemia_generacion = 0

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

    st.sidebar.subheader("Configuración")

    umbral = st.sidebar.selectbox(
        "Umbral de infección",
        [2, 3]
    )

    semilla = st.sidebar.number_input(
        "Semilla aleatoria",
        min_value=0,
        max_value=999999,
        value=42,
        step=1
    )

    configuracion = (umbral, semilla)

    if st.session_state.get(
        "epidemia_configuracion"
    ) != configuracion:

        reiniciar(semilla)

        st.session_state.epidemia_configuracion = (
            configuracion
        )

    datos = obtener_estadisticas(
        st.session_state.epidemia_matriz
    )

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

    boton1, boton2 = st.columns(2)

    with boton1:
        if st.button("🔄 Reiniciar"):
            reiniciar(semilla)
            st.rerun()

    with boton2:
        if st.button(
            "▶ Siguiente generación",
            disabled=datos["Infectados"] == 0
        ):
            avanzar(umbral)
            st.rerun()

    izquierda, derecha = st.columns(2)

    with izquierda:

        fig = graficar_epidemia(
            st.session_state.epidemia_matriz,
            st.session_state.epidemia_generacion
        )

        st.pyplot(fig, width=450)
        plt.close(fig)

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

        st.download_button(
            "📥 Descargar resultados CSV",
            data=df.to_csv(index=False),
            file_name="resultados_epidemia.csv",
            mime="text/csv"
        )

    if datos["Infectados"] == 0:
        st.success(
            "La epidemia ha finalizado. "
            "No quedan personas infectadas."
        )
