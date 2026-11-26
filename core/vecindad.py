
def obtener_vecinos_moore(matriz, fila, columna):
    filas, columnas = matriz.shape
    vecinos = []

    for df in range(-1, 2):
        for dc in range(-1, 2):

            if df == 0 and dc == 0:
                continue

            nueva_fila = fila + df
            nueva_columna = columna + dc

            if (
                0 <= nueva_fila < filas
                and 0 <= nueva_columna < columnas
            ):
                vecinos.append(
                    matriz[nueva_fila, nueva_columna]
                )

    return vecinos
