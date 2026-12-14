"""
Punto de entrada de TransmiRoute AI.
Ejecutar desde la carpeta raíz:
    python src/main.py
"""

from conocimiento import listar_estaciones
from reglas import es_estacion_valida, obtener_vecinos
from busqueda import buscar_ruta_a_estrella


def mostrar_estaciones():
    print("\nESTACIONES DISPONIBLES")
    print("-" * 28)
    for numero, estacion in enumerate(listar_estaciones(), start=1):
        print(f"{numero:2}. {estacion}")


def solicitar_estacion(mensaje):
    estaciones = listar_estaciones()
    while True:
        valor = input(mensaje).strip()
        coincidencia = next(
            (e for e in estaciones if e.lower() == valor.lower()), None
        )
        if coincidencia:
            return coincidencia
        print("Estación no registrada. Escribe un nombre de la lista.")


DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado",
        "domingo"]


def solicitar_entero(mensaje, minimo, maximo):
    while True:
        valor = input(mensaje).strip()
        if valor.isdigit() and minimo <= int(valor) <= maximo:
            return int(valor)
        print(f"Escribe un número entre {minimo} y {maximo}.")


def solicitar_si_no(mensaje):
    return input(mensaje).strip().lower() in ("s", "si", "sí")


def solicitar_contexto():
    """Pregunta si se desea usar el modelo de congestión y recoge el contexto."""
    if not solicitar_si_no("\n¿Considerar congestión predicha por el árbol "
                           "de decisión? (s/n): "):
        return None
    print("Días: " + ", ".join(f"{i}={d}" for i, d in enumerate(DIAS)))
    return {
        "hora": solicitar_entero("Hora del viaje (0-23): ", 0, 23),
        "dia_semana": solicitar_entero("Día de la semana (0-6): ", 0, 6),
        "es_festivo": int(solicitar_si_no("¿Es festivo? (s/n): ")),
        "lluvia": int(solicitar_si_no("¿Está lloviendo? (s/n): ")),
        "evento_masivo": int(solicitar_si_no("¿Hay evento masivo? (s/n): ")),
    }


def ejecutar_consulta():
    print("\n" + "=" * 48)
    print("              TRANSMIROUTE AI")
    print("  Buscador académico de rutas con algoritmo A*")
    print("=" * 48)
    mostrar_estaciones()

    origen = solicitar_estacion("\nEscribe la estación de ORIGEN: ")
    destino = solicitar_estacion("Escribe la estación de DESTINO: ")

    contexto = solicitar_contexto()

    print("\nConsultando la base de conocimiento...")
    print(f"Origen válido: {es_estacion_valida(origen)}")
    print(f"Destino válido: {es_estacion_valida(destino)}")
    print(f"Conexiones directas desde {origen}:")
    for vecino, costo in obtener_vecinos(origen).items():
        print(f"  - {vecino}: {costo} minutos estimados")

    print("\nEjecutando búsqueda heurística A*...")
    resultado = buscar_ruta_a_estrella(origen, destino, contexto)

    if resultado is None:
        print("No se encontró una ruta entre las estaciones indicadas.")
        return

    print("\n" + "-" * 48)
    print("                 RESULTADO")
    print("-" * 48)
    print("Ruta recomendada:")
    print("  " + " -> ".join(resultado["ruta"]))
    print(f"Cantidad de estaciones en la ruta: {len(resultado['ruta'])}")
    print(f"Costo estimado del recorrido: {resultado['costo_total']} minutos")
    print(f"Estaciones expandidas por A*: {resultado['visitadas']}")
    if "congestion" in resultado:
        print("Congestión predicha por el árbol de decisión:")
        for estacion, nivel in resultado["congestion"].items():
            print(f"  - {estacion}: {nivel}")
    print("\nNota: los tiempos y conexiones son datos ilustrativos del prototipo.")


if __name__ == "__main__":
    ejecutar_consulta()
