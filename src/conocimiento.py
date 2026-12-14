"""
Base de conocimiento de TransmiRoute AI.

IMPORTANTE:
Esta es una red académica simplificada para demostrar búsqueda heurística.
Las conexiones y tiempos son ilustrativos; no representan necesariamente
servicios, recorridos ni tiempos oficiales actuales de TransMilenio.
"""

# Grafo no dirigido: cada estación contiene sus estaciones vecinas y
# el costo estimado (minutos) para desplazarse entre ellas.
BASE_CONOCIMIENTO = {
    "Portal Americas": {"Banderas": 7},
    "Banderas": {
        "Portal Americas": 7,
        "Mandalay": 4,
        "Puente Aranda": 7,
    },
    "Mandalay": {"Banderas": 4, "Marsella": 4},
    "Marsella": {"Mandalay": 4, "Pradera": 4},
    "Pradera": {"Marsella": 4, "Ricaurte": 8},
    "Puente Aranda": {"Banderas": 7, "Ricaurte": 6},
    "Ricaurte": {
        "Pradera": 8,
        "Puente Aranda": 6,
        "Avenida Jimenez": 5,
    },
    "Avenida Jimenez": {"Ricaurte": 5, "Museo Nacional": 6},
    "Museo Nacional": {"Avenida Jimenez": 6, "Calle 45": 4},
    "Calle 45": {"Museo Nacional": 4, "Calle 72": 5},
    "Calle 72": {"Calle 45": 5, "Calle 100": 6},
    "Calle 100": {"Calle 72": 6},
}

# Coordenadas esquemáticas (no geográficas), usadas por la heurística.
# La heurística multiplica la distancia Manhattan por 0.5.
# En esta red, el costo de cada conexión es mayor o igual a esa estimación,
# por lo que la heurística es admisible para el ejemplo.
COORDENADAS = {
    "Portal Americas": (0, 0),
    "Banderas": (2, 0),
    "Mandalay": (3, 1),
    "Marsella": (4, 1),
    "Pradera": (5, 1),
    "Puente Aranda": (3, -1),
    "Ricaurte": (5, -1),
    "Avenida Jimenez": (7, -1),
    "Museo Nacional": (9, -1),
    "Calle 45": (10, 0),
    "Calle 72": (12, 0),
    "Calle 100": (14, 0),
}

# Tipo de estación (atributo usado por el modelo de aprendizaje supervisado).
# Clasificación ilustrativa, no oficial.
TIPO_ESTACION = {
    "Portal Americas": "Portal",
    "Banderas": "Intercambio",
    "Mandalay": "Regular",
    "Marsella": "Regular",
    "Pradera": "Regular",
    "Puente Aranda": "Regular",
    "Ricaurte": "Intercambio",
    "Avenida Jimenez": "Intercambio",
    "Museo Nacional": "Regular",
    "Calle 45": "Regular",
    "Calle 72": "Intercambio",
    "Calle 100": "Regular",
}


def listar_estaciones():
    """Devuelve los nombres de las estaciones registradas."""
    return sorted(BASE_CONOCIMIENTO.keys())
