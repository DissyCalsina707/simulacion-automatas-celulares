
import numpy as np
from dataclasses import dataclass, field


# Parámetros iniciales de la simulación

TAMANO = 50
CANTIDAD_HORMIGAS = 30
HORMIGUERO = (25, 25)

ALIMENTO_POR_FUENTE = 20
MAX_ITERACIONES = 2000

PROBABILIDAD_GUIADA = 0.70
EVAPORACION = 0.05

DEPOSITO_IDA = 1.0
DEPOSITO_REGRESO = 2.0

FEROMONA_MINIMA = 0.1
FEROMONA_MAXIMA = 100.0

MEMORIA_MAXIMA = 5

EXPLORADORA = 3
RECOLECTORA = 4


# Coordenadas de las fuentes de alimento

FUENTES_ALIMENTO = [
    (5, 5),
    (10, 40),
    (15, 10),
    (40, 8),
    (45, 35),
    (35, 45),
    (8, 25),
    (25, 45)
]


# Representación individual de una hormiga

@dataclass
class Hormiga:
    identificador: int
    x: int
    y: int
    estado: int = EXPLORADORA
    carga: int = 0
    memoria: list = field(default_factory=list)


# Inicialización de la simulación

def inicializar_hormigas(
    semilla=42,
    cantidad_hormigas=CANTIDAD_HORMIGAS
):
    rng = np.random.default_rng(semilla)

    # Matrices independientes
    alimento = np.zeros((TAMANO, TAMANO), dtype=int)
    feromona_ida = np.zeros((TAMANO, TAMANO), dtype=float)
    feromona_regreso = np.zeros((TAMANO, TAMANO), dtype=float)
    obstaculos = np.zeros((TAMANO, TAMANO), dtype=bool)

    # Distribuir el alimento
    for x, y in FUENTES_ALIMENTO:
        alimento[y, x] = ALIMENTO_POR_FUENTE

    # Crear las hormigas
    hormigas = []

    for identificador in range(1, cantidad_hormigas + 1):
        x = int(rng.integers(24, 27))
        y = int(rng.integers(24, 27))

        hormiga = Hormiga(
            identificador=identificador,
            x=x,
            y=y,
            memoria=[(x, y)]
        )

        hormigas.append(hormiga)

    # Estado general de la simulación
    simulacion = {
        "hormigas": hormigas,
        "alimento": alimento,
        "feromona_ida": feromona_ida,
        "feromona_regreso": feromona_regreso,
        "obstaculos": obstaculos,
        "hormiguero": HORMIGUERO,
        "alimento_inicial": int(alimento.sum()),
        "alimento_entregado": 0,
        "iteracion": 0,
        "finalizada": False,
        "motivo_finalizacion": None,
        "rng": rng
    }

    return simulacion


# Obtener estadísticas de la colonia

def obtener_estadisticas(simulacion):

    hormigas = simulacion["hormigas"]

    exploradoras = sum(
        h.estado == EXPLORADORA for h in hormigas
    )

    recolectoras = sum(
        h.estado == RECOLECTORA for h in hormigas
    )

    transportado = sum(h.carga for h in hormigas)

    return {
        "Iteracion": simulacion["iteracion"],
        "Hormigas": len(hormigas),
        "Exploradoras": exploradoras,
        "Recolectoras": recolectoras,
        "Alimento disponible": int(
            simulacion["alimento"].sum()
        ),
        "Alimento transportado": transportado,
        "Alimento entregado": simulacion["alimento_entregado"]
    }

# Obtener posiciones vecinas validas

def obtener_vecinos(simulacion, x, y):

    vecinos = []
    obstaculos = simulacion["obstaculos"]

    for dy in range(-1, 2):
        for dx in range(-1, 2):

            # Excluir la posicion actual
            if dx == 0 and dy == 0:
                continue

            nx = x + dx
            ny = y + dy

            # Comprobar limites
            if 0 <= nx < TAMANO and 0 <= ny < TAMANO:

                # Excluir obstaculos
                if not obstaculos[ny, nx]:
                    vecinos.append((nx, ny))

    return vecinos


# Evitar posiciones visitadas recientemente

def filtrar_memoria(hormiga, vecinos):

    alternativas = [
        posicion for posicion in vecinos
        if posicion not in hormiga.memoria
    ]

    if alternativas:
        return alternativas

    return vecinos


# Seleccionar una posicion aleatoria

def elegir_aleatorio(simulacion, posiciones):

    if not posiciones:
        return None

    rng = simulacion["rng"]
    indice = int(rng.integers(len(posiciones)))

    return posiciones[indice]

# Ejecutar una iteracion de la simulacion




def siguiente_iteracion(simulacion):

    if simulacion["finalizada"]:
        return simulacion

    # 1. Evaporar feromonas existentes
    evaporar_feromonas(simulacion)

    movimientos = []

    # 2. Calcular movimientos simultaneos
    for hormiga in simulacion["hormigas"]:

        posicion = seleccionar_movimiento(
            simulacion,
            hormiga
        )

        movimientos.append((hormiga, posicion))

    # 3. Aplicar movimientos y depositar feromonas
    for hormiga, posicion in movimientos:

        posicion_anterior = (hormiga.x, hormiga.y)

        mover_hormiga(hormiga, posicion)

        if posicion != posicion_anterior:

            depositar_feromona(
                simulacion,
                hormiga
            )

    # 4. Resolver recoleccion y entrega
    hormigas_ordenadas = sorted(
        simulacion["hormigas"],
        key=lambda h: h.identificador
    )

    for hormiga in hormigas_ordenadas:

        gestionar_alimento(
            simulacion,
            hormiga
        )

    # 5. Incrementar iteracion
    simulacion["iteracion"] += 1

    # 6. Verificar finalizacion
    if (
        simulacion["alimento_entregado"]
        == simulacion["alimento_inicial"]
    ):

        simulacion["finalizada"] = True

        simulacion["motivo_finalizacion"] = (
            "Todo el alimento fue entregado"
        )

    elif simulacion["iteracion"] >= MAX_ITERACIONES:

        simulacion["finalizada"] = True

        simulacion["motivo_finalizacion"] = (
            "Limite de iteraciones alcanzado"
        )

    return simulacion


# Seleccionar el siguiente movimiento



def seleccionar_movimiento(simulacion, hormiga):

    vecinos = obtener_vecinos(
        simulacion,
        hormiga.x,
        hormiga.y
    )

    if not vecinos:
        return (hormiga.x, hormiga.y)

    rng = simulacion["rng"]

    probabilidad = simulacion.get(
        "probabilidad_guiada",
        PROBABILIDAD_GUIADA
    )

    # Hormiga exploradora

    if hormiga.estado == EXPLORADORA:

        fuente = buscar_alimento(
            simulacion,
            vecinos
        )

        if fuente is not None:
            return fuente

        vecinos = filtrar_memoria(
            hormiga,
            vecinos
        )

        # Seguir rastros de recolectoras

        if rng.random() < probabilidad:

            posicion = seguir_feromonas(
                simulacion,
                vecinos,
                simulacion["feromona_regreso"]
            )

            if posicion is not None:
                return posicion

        return elegir_aleatorio(
            simulacion,
            vecinos
        )

    # Hormiga recolectora

    if hormiga.estado == RECOLECTORA:

        if simulacion["hormiguero"] in vecinos:
            return simulacion["hormiguero"]

        distancia_actual = distancia_hormiguero(
            simulacion,
            (hormiga.x, hormiga.y)
        )

        candidatos = [
            posicion for posicion in vecinos
            if distancia_hormiguero(
                simulacion, posicion
            ) < distancia_actual
        ]

        if candidatos:

            candidatos = filtrar_memoria(
                hormiga,
                candidatos
            )

            if rng.random() < probabilidad:

                posicion = seguir_feromonas(
                    simulacion,
                    candidatos,
                    simulacion["feromona_ida"]
                )

                if posicion is not None:
                    return posicion

            return regresar_hormiguero(
                simulacion,
                candidatos
            )

        return elegir_aleatorio(
            simulacion,
            filtrar_memoria(hormiga, vecinos)
        )

    return (hormiga.x, hormiga.y)


    vecinos = obtener_vecinos(
        simulacion,
        hormiga.x,
        hormiga.y
    )

    if not vecinos:
        return (hormiga.x, hormiga.y)

    # Hormiga exploradora
    if hormiga.estado == EXPLORADORA:

        fuente = buscar_alimento(
            simulacion,
            vecinos
        )

        if fuente is not None:
            return fuente

        vecinos = filtrar_memoria(
            hormiga,
            vecinos
        )

        return elegir_aleatorio(
            simulacion,
            vecinos
        )

    # Hormiga recolectora
    if hormiga.estado == RECOLECTORA:

        return regresar_hormiguero(
            simulacion,
            vecinos
        )

    return (hormiga.x, hormiga.y)


    vecinos = obtener_vecinos(
        simulacion,
        hormiga.x,
        hormiga.y
    )

    if not vecinos:
        return (hormiga.x, hormiga.y)

    vecinos = filtrar_memoria(hormiga, vecinos)

    return elegir_aleatorio(simulacion, vecinos)


# Aplicar el movimiento de una hormiga

def mover_hormiga(hormiga, posicion):

    if posicion == (hormiga.x, hormiga.y):
        return

    hormiga.x, hormiga.y = posicion

    hormiga.memoria.append(posicion)

    hormiga.memoria = hormiga.memoria[-MEMORIA_MAXIMA:]

# Detectar alimento en las celdas vecinas

def buscar_alimento(simulacion, vecinos):

    alimento = simulacion["alimento"]

    fuentes = [
        (x, y) for x, y in vecinos
        if alimento[y, x] > 0
    ]

    if not fuentes:
        return None

    # Priorizar la fuente con mayor alimento
    cantidad_maxima = max(
        alimento[y, x] for x, y in fuentes
    )

    mejores_fuentes = [
        (x, y) for x, y in fuentes
        if alimento[y, x] == cantidad_maxima
    ]

    return elegir_aleatorio(
        simulacion,
        mejores_fuentes
    )


# Calcular distancia de Chebyshev

def distancia_hormiguero(simulacion, posicion):

    x, y = posicion
    hx, hy = simulacion["hormiguero"]

    return max(abs(x - hx), abs(y - hy))


# Seleccionar el camino de regreso

def regresar_hormiguero(simulacion, vecinos):

    hormiguero = simulacion["hormiguero"]

    if hormiguero in vecinos:
        return hormiguero

    distancia_minima = min(
        distancia_hormiguero(simulacion, posicion)
        for posicion in vecinos
    )

    mejores_posiciones = [
        posicion for posicion in vecinos
        if distancia_hormiguero(
            simulacion, posicion
        ) == distancia_minima
    ]

    return elegir_aleatorio(
        simulacion,
        mejores_posiciones
    )

# Recoger o entregar alimento

def gestionar_alimento(simulacion, hormiga):

    x, y = hormiga.x, hormiga.y

    alimento = simulacion["alimento"]

    # Recoger alimento
    if hormiga.estado == EXPLORADORA:

        if alimento[y, x] > 0:

            alimento[y, x] -= 1

            hormiga.carga = 1
            hormiga.estado = RECOLECTORA

    # Entregar alimento
    elif hormiga.estado == RECOLECTORA:

        if (x, y) == simulacion["hormiguero"]:

            simulacion["alimento_entregado"] += (
                hormiga.carga
            )

            hormiga.carga = 0
            hormiga.estado = EXPLORADORA

# Evaporar las feromonas existentes

def evaporar_feromonas(simulacion):

    tasa = simulacion.get("evaporacion", EVAPORACION)

    for campo in ["feromona_ida", "feromona_regreso"]:

        matriz = simulacion[campo]

        matriz *= (1 - tasa)

        matriz[matriz < FEROMONA_MINIMA] = 0.0


# Depositar feromonas

def depositar_feromona(simulacion, hormiga):

    x, y = hormiga.x, hormiga.y

    if hormiga.estado == EXPLORADORA:

        campo = simulacion["feromona_ida"]
        cantidad = DEPOSITO_IDA

    else:

        campo = simulacion["feromona_regreso"]
        cantidad = DEPOSITO_REGRESO

    campo[y, x] = min(
        FEROMONA_MAXIMA,
        campo[y, x] + cantidad
    )

# Elegir una posicion utilizando feromonas

def seguir_feromonas(simulacion, vecinos, campo):

    if not vecinos:
        return None

    rng = simulacion["rng"]

    pesos = np.array([
        campo[y, x] for x, y in vecinos
    ], dtype=float)

    pesos[pesos < FEROMONA_MINIMA] = 0.0

    total = pesos.sum()

    if total == 0:
        return None

    probabilidades = pesos / total

    indice = int(
        rng.choice(
            len(vecinos),
            p=probabilidades
        )
    )

    return vecinos[indice]
