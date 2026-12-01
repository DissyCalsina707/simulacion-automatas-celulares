
import numpy as np
import matplotlib.pyplot as plt

from modelos.hormigas import (
    TAMANO,
    EXPLORADORA,
    RECOLECTORA
)


def graficar_hormigas(
    simulacion,
    mostrar_feromonas=True
):

    fig, ax = plt.subplots(figsize=(8, 8))

    ax.set_facecolor("#F1EBDD")

    # Visualizar feromonas de regreso
    if mostrar_feromonas:

        feromonas = simulacion["feromona_regreso"]

        ax.imshow(
            np.ma.masked_less(feromonas, 0.1),
            cmap="Purples",
            alpha=0.65,
            vmin=0,
            vmax=max(5, feromonas.max()),
            origin="upper",
            extent=(-0.5, TAMANO - 0.5,
                    TAMANO - 0.5, -0.5)
        )

    # Dibujar fuentes de alimento

    filas, columnas = np.where(
        simulacion["alimento"] > 0
    )

    cantidades = simulacion["alimento"][
        filas, columnas
    ]

    ax.scatter(
        columnas,
        filas,
        s=25 + cantidades * 3,
        c="#2E8B57",
        marker="s",
        label="Alimento",
        zorder=3
    )

    # Dibujar hormiguero

    hx, hy = simulacion["hormiguero"]

    ax.scatter(
        hx, hy,
        s=220,
        c="#8B4513",
        marker="s",
        label="Hormiguero",
        zorder=3
    )

    # Dibujar hormigas segun su estado

    exploradoras = [
        h for h in simulacion["hormigas"]
        if h.estado == EXPLORADORA
    ]

    recolectoras = [
        h for h in simulacion["hormigas"]
        if h.estado == RECOLECTORA
    ]

    ax.scatter(
        [h.x for h in exploradoras],
        [h.y for h in exploradoras],
        c="#222222",
        s=22,
        label="Exploradoras",
        zorder=4
    )

    ax.scatter(
        [h.x for h in recolectoras],
        [h.y for h in recolectoras],
        c="#FF9800",
        s=28,
        label="Recolectoras",
        zorder=5
    )

    # Dibujar obstaculos

    oy, ox = np.where(
        simulacion["obstaculos"]
    )

    if len(ox) > 0:

        ax.scatter(
            ox, oy,
            c="#777777",
            marker="s",
            s=25,
            label="Obstaculos"
        )

    # Configurar la cuadricula

    ax.set_xlim(-0.5, TAMANO - 0.5)
    ax.set_ylim(TAMANO - 0.5, -0.5)

    ax.set_xticks(range(0, TAMANO, 5))
    ax.set_yticks(range(0, TAMANO, 5))

    ax.grid(
        True,
        alpha=0.15
    )

    ax.set_aspect("equal")

    ax.set_title(
        f"Civilizacion de hormigas - "
        f"Iteracion {simulacion['iteracion']}",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Coordenada X")
    ax.set_ylabel("Coordenada Y")

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.09),
        ncol=2
    )

    fig.tight_layout()

    return fig
