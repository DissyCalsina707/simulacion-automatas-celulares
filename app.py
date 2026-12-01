
import streamlit as st
from interfaces.hormigas_ui import mostrar_hormigas
from interfaces.epidemia_ui import mostrar_epidemia
st.set_page_config(
    page_title="Laboratorio de Simulación",
    page_icon="🔬",
    layout="wide"
)

st.sidebar.title("🔬 Simulación")

proyecto = st.sidebar.radio(
    "Seleccionar proyecto",
    [
        "Inicio",
        "Propagación de una epidemia",
        "Civilización de hormigas"
    ]
)

if proyecto == "Inicio":
    st.title("Laboratorio de Autómatas Celulares")
    st.subheader("Tercer parcial de Simulación - UMSA")

    st.write("""
    Bienvenidos a nuestro laboratorio de simulación.
    Selecciona un proyecto en el menú lateral.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.header("🦠 Proyecto 1")
        st.write("Propagación de una epidemia")

    with col2:
        st.header("🐜 Proyecto 2")
        st.write("Civilización de hormigas")

elif proyecto == "Propagación de una epidemia":
    mostrar_epidemia()

elif proyecto ==     mostrar_hormigas():
    st.title("🐜 Civilización de hormigas")
    st.info("Simulador en desarrollo.")
