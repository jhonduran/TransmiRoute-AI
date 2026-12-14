"""
Aprendizaje supervisado en TransmiRoute AI: árbol de decisión que clasifica
el nivel de congestión (Bajo, Medio, Alto) de una estación.

Ejecutar desde la raíz:
    python src/modelo.py
"""

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import (StratifiedKFold, cross_val_score,
                                     train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text

RAIZ = Path(__file__).resolve().parents[1]
RUTA_DATASET = RAIZ / "datos" / "dataset_congestion.csv"
RUTA_MODELO = RAIZ / "models" / "modelo_congestion.joblib"
RUTA_METRICAS = RAIZ / "documentacion" / "metricas.json"
RUTA_REGLAS = RAIZ / "documentacion" / "reglas_arbol.txt"
RUTA_IMG = RAIZ / "documentacion" / "img"

SEMILLA = 42
OBJETIVO = "nivel_congestion"
CLASES = ["Bajo", "Medio", "Alto"]
ATRIBUTOS_CATEGORICOS = ["tipo_estacion"]
ATRIBUTOS_NUMERICOS = ["hora", "dia_semana", "es_festivo", "lluvia",
                       "evento_masivo", "es_hora_pico", "es_fin_de_semana"]
ATRIBUTOS = ATRIBUTOS_CATEGORICOS + ATRIBUTOS_NUMERICOS
MAX_PROFUNDIDAD = 6


HORAS_PICO = (6, 7, 8, 17, 18, 19)


def agregar_atributos(df):
    """Ingeniería de atributos: deriva columnas a partir de hora y día."""
    df = df.copy()
    df["es_hora_pico"] = df["hora"].isin(HORAS_PICO).astype(int)
    df["es_fin_de_semana"] = (df["dia_semana"] >= 5).astype(int)
    return df


def cargar_dataset(ruta=RUTA_DATASET):
    """Lee el CSV y agrega los atributos derivados."""
    return agregar_atributos(pd.read_csv(ruta))


def construir_modelo(max_depth=MAX_PROFUNDIDAD):
    """Pipeline: codificación one-hot del tipo de estación + árbol."""
    preprocesado = ColumnTransformer(
        [("tipo", OneHotEncoder(handle_unknown="ignore"),
          ATRIBUTOS_CATEGORICOS)],
        remainder="passthrough",
    )
    arbol = DecisionTreeClassifier(
        criterion="gini", max_depth=max_depth, min_samples_leaf=5,
        random_state=SEMILLA,
    )
    return Pipeline([("pre", preprocesado), ("arbol", arbol)])


def dividir_datos(df, prueba=0.2):
    """División 80/20 estratificada y reproducible."""
    return train_test_split(
        df[ATRIBUTOS], df[OBJETIVO], test_size=prueba,
        stratify=df[OBJETIVO], random_state=SEMILLA,
    )


def nombres_atributos(modelo):
    nombres = modelo.named_steps["pre"].get_feature_names_out()
    return [n.split("__", 1)[1] for n in nombres]


def comparar_profundidades(X_ent, X_pru, y_ent, y_pru, rango=range(1, 11)):
    """Exactitud de entrenamiento y prueba según la profundidad del árbol."""
    filas = []
    for d in rango:
        m = construir_modelo(d).fit(X_ent, y_ent)
        filas.append({
            "profundidad": d,
            "exactitud_entrenamiento": round(m.score(X_ent, y_ent), 4),
            "exactitud_prueba": round(m.score(X_pru, y_pru), 4),
        })
    return filas


def entrenar_y_evaluar(df=None):
    """Entrena el árbol, lo evalúa y devuelve (modelo, métricas)."""
    df = cargar_dataset() if df is None else df
    X_ent, X_pru, y_ent, y_pru = dividir_datos(df)

    modelo = construir_modelo().fit(X_ent, y_ent)
    pred = modelo.predict(X_pru)

    cv = cross_val_score(construir_modelo(), df[ATRIBUTOS], df[OBJETIVO],
                         cv=StratifiedKFold(5, shuffle=True,
                                            random_state=SEMILLA),
                         scoring="accuracy")
    importancias = dict(zip(nombres_atributos(modelo),
                            modelo.named_steps["arbol"].feature_importances_))
    metricas = {
        "registros": int(len(df)),
        "entrenamiento": int(len(X_ent)),
        "prueba": int(len(X_pru)),
        "exactitud_prueba": round(accuracy_score(y_pru, pred), 4),
        "f1_macro_prueba": round(f1_score(y_pru, pred, average="macro"), 4),
        "exactitud_entrenamiento": round(modelo.score(X_ent, y_ent), 4),
        "validacion_cruzada_5": {"media": round(float(cv.mean()), 4),
                                 "desviacion": round(float(cv.std()), 4)},
        "clases": CLASES,
        "matriz_confusion": confusion_matrix(
            y_pru, pred, labels=CLASES).tolist(),
        "reporte": classification_report(
            y_pru, pred, labels=CLASES, output_dict=True, zero_division=0),
        "importancia_atributos": {
            k: round(float(v), 4) for k, v in sorted(
                importancias.items(), key=lambda kv: -kv[1])},
        "profundidades": comparar_profundidades(X_ent, X_pru, y_ent, y_pru),
        "profundidad_usada": MAX_PROFUNDIDAD,
    }
    return modelo, metricas


def texto_reglas(modelo):
    """Reglas del árbol en formato legible (if / else)."""
    return export_text(modelo.named_steps["arbol"],
                       feature_names=nombres_atributos(modelo))


def guardar_graficos(modelo, metricas, carpeta=RUTA_IMG):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.tree import plot_tree

    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    mc = metricas["matriz_confusion"]
    ax.imshow(mc, cmap="Blues")
    ax.set_xticks(range(3), CLASES)
    ax.set_yticks(range(3), CLASES)
    ax.set_xlabel("Predicción")
    ax.set_ylabel("Real")
    ax.set_title("Matriz de confusión (conjunto de prueba)")
    for i in range(3):
        for j in range(3):
            ax.text(j, i, mc[i][j], ha="center", va="center",
                    color="white" if mc[i][j] > max(map(max, mc)) / 2
                    else "black")
    fig.tight_layout()
    fig.savefig(carpeta / "matriz_confusion.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(24, 10))
    plot_tree(modelo.named_steps["arbol"], feature_names=nombres_atributos(modelo),
              class_names=list(modelo.named_steps["arbol"].classes_),
              filled=True, rounded=True, fontsize=7, max_depth=4, ax=ax)
    fig.tight_layout()
    fig.savefig(carpeta / "arbol_decision.png", dpi=110)
    plt.close(fig)

    prof = metricas["profundidades"]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot([p["profundidad"] for p in prof],
            [p["exactitud_entrenamiento"] for p in prof], marker="o",
            label="Entrenamiento")
    ax.plot([p["profundidad"] for p in prof],
            [p["exactitud_prueba"] for p in prof], marker="o", label="Prueba")
    ax.axvline(metricas["profundidad_usada"], ls="--", color="gray")
    ax.set_xlabel("Profundidad máxima")
    ax.set_ylabel("Exactitud")
    ax.set_title("Exactitud según la profundidad del árbol")
    ax.legend()
    fig.tight_layout()
    fig.savefig(carpeta / "exactitud_profundidad.png", dpi=150)
    plt.close(fig)


def guardar_artefactos(modelo, metricas, graficos=True):
    RUTA_MODELO.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, RUTA_MODELO)
    RUTA_METRICAS.write_text(
        json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")
    RUTA_REGLAS.write_text(texto_reglas(modelo), encoding="utf-8")
    if graficos:
        guardar_graficos(modelo, metricas)


def cargar_modelo():
    """Carga el modelo guardado; si no existe, lo entrena y lo guarda."""
    if not RUTA_MODELO.exists():
        modelo, metricas = entrenar_y_evaluar()
        guardar_artefactos(modelo, metricas, graficos=False)
        return modelo
    return joblib.load(RUTA_MODELO)


def imprimir_resumen(metricas):
    print("=" * 56)
    print("  ÁRBOL DE DECISIÓN — NIVEL DE CONGESTIÓN")
    print("=" * 56)
    print(f"Registros: {metricas['registros']} "
          f"(entrenamiento {metricas['entrenamiento']}, "
          f"prueba {metricas['prueba']})")
    print(f"Exactitud en entrenamiento: {metricas['exactitud_entrenamiento']:.3f}")
    print(f"Exactitud en prueba:        {metricas['exactitud_prueba']:.3f}")
    print(f"F1 macro en prueba:         {metricas['f1_macro_prueba']:.3f}")
    cv = metricas["validacion_cruzada_5"]
    print(f"Validación cruzada (5):     {cv['media']:.3f} ± {cv['desviacion']:.3f}")
    print("\nMatriz de confusión (filas=real, columnas=predicho):")
    print("            " + "  ".join(f"{c:>6}" for c in CLASES))
    for clase, fila in zip(CLASES, metricas["matriz_confusion"]):
        print(f"{clase:>10}  " + "  ".join(f"{v:>6}" for v in fila))
    print("\nImportancia de atributos:")
    for nombre, valor in metricas["importancia_atributos"].items():
        print(f"  {nombre:<28}{valor:.3f}")


if __name__ == "__main__":
    if not RUTA_DATASET.exists():
        from generar_dataset import guardar_dataset
        guardar_dataset()
    modelo_entrenado, resultados = entrenar_y_evaluar()
    guardar_artefactos(modelo_entrenado, resultados)
    imprimir_resumen(resultados)
    print(f"\nModelo guardado en: {RUTA_MODELO}")
    print(f"Reglas del árbol en: {RUTA_REGLAS}")
