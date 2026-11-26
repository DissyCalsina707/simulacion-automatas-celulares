
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
import numpy as np


def graficar_epidemia(matriz, generacion):

    colores = ListedColormap([
        "#4CAF50",  # Susceptible
        "#F44336",  # Infectado
        "#2196F3"   # Recuperado
    ])

    norma = BoundaryNorm(
        [-0.5, 0.5, 1.5, 2.5],
        colores.N
    )

    fig, ax = plt.subplots(figsize=(6, 6))

    ax.imshow(matriz, cmap=colores, norm=norma)

    filas, columnas = matriz.shape

    ax.set_xticks(
        np.arange(-0.5, columnas, 1),
        minor=True
    )

    ax.set_yticks(
        np.arange(-0.5, filas, 1),
        minor=True
    )

    ax.grid(
        which="minor",
        color="white",
        linewidth=1.5
    )

    ax.tick_params(
        which="both",
        bottom=False,
        left=False,
        labelbottom=False,
        labelleft=False
    )

    ax.set_title(f"Generación {generacion}")

    leyenda = [
        Patch(color="#4CAF50", label="Susceptible"),
        Patch(color="#F44336", label="Infectado"),
        Patch(color="#2196F3", label="Recuperado")
    ]

    ax.legend(
        handles=leyenda,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.03),
        ncol=3
    )

    fig.tight_layout()

    return fig
