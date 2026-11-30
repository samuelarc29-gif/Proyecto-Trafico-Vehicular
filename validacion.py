# validacion.py
# Validación de nuestros métodos: contra NumPy (solo como referencia), contra una solución
# exacta y un estudio de la tolerancia relativa del pivote.
import numpy as np
from metodos import factorizar_lu, resolver_lu
from modelo_red import A, HORAS, Q_TOTALES, construir_entradas, construir_b
from ajuste import ajustar_cuadratica, T0

TOL = 1e-9  # tolerancia absoluta

# Caso con solución exacta (10:00): A·X_REF = B_EXACTO
B_EXACTO = [52.5, 42, 31.5, 21]
X_REF = [151.68, 155.76, 148.32, 132.24]

# Segundo caso del estudio: matriz casi singular con solución conocida
A_CASI = [[1, 1], [1, 1.00000003]]
B_CASI = [2, 2.00000003]
X_CASI = [1, 1]

TOLERANCIAS = [1e-6, 1e-9, 1e-12]  # tolerancias relativas del pivote a probar
CASOS_ESTUDIO = [
    ("Red 10:00 (solución exacta)", A, B_EXACTO, X_REF),
    ("Matriz casi singular 2x2", A_CASI, B_CASI, X_CASI),
]


def diferencia_maxima(u, v):
    """Máxima diferencia absoluta entre dos vectores."""
    return max(abs(a - b) for a, b in zip(u, v))


def crear_caso(nombre, resultado, referencia):
    """Calcula errores absoluto y relativo y el estado del caso."""
    error_abs = diferencia_maxima(resultado, referencia)
    escala = max(abs(v) for v in referencia)  # máximo |referencia|
    error_rel = error_abs / escala
    return {"nombre": nombre, "error_abs": error_abs,
            "error_rel": error_rel, "aprobado": error_abs < TOL}


def ejecutar_validaciones():
    """Devuelve la lista de casos con sus errores y estado."""
    casos = []

    # 1. Red vial: una sola factorización, una comparación por hora
    L, U, p = factorizar_lu(A)
    A_np = np.array(A, dtype=float)
    for hora, Q in zip(HORAS, Q_TOTALES):
        b = construir_b(construir_entradas(Q))
        x_propia = resolver_lu(L, U, p, b)
        x_numpy = np.linalg.solve(A_np, np.array(b, dtype=float)).tolist()
        casos.append(crear_caso(f"Red {hora:02d}:00 vs numpy.linalg.solve",
                                x_propia, x_numpy))

    # 2. Ajuste cuadrático vs numpy.linalg.lstsq
    a_propios = ajustar_cuadratica(HORAS, Q_TOTALES)
    V = np.array([[1.0, t - T0, (t - T0) ** 2] for t in HORAS])
    a_numpy = np.linalg.lstsq(V, np.array(Q_TOTALES, dtype=float), rcond=None)[0].tolist()
    casos.append(crear_caso("Ajuste vs numpy.linalg.lstsq", a_propios, a_numpy))

    # 3. Solución exacta a las 10:00 (misma factorización de A)
    x_propia = resolver_lu(L, U, p, B_EXACTO)
    casos.append(crear_caso("Solución exacta 10:00", x_propia, X_REF))

    return casos


def ejecutar_estudio_tolerancias():
    """Prueba cada tolerancia relativa en cada caso del estudio.

    Devuelve una lista de diccionarios con: caso, tolerancia, estado, error_abs, error_rel.
    Si LU rechaza el pivote, estado = "Rechazado por tolerancia" y los errores son None.
    """
    filas = []
    for nombre, matriz, b, x_ref in CASOS_ESTUDIO:
        for tol in TOLERANCIAS:
            try:
                L, U, p = factorizar_lu(matriz, tol_relativa=tol)
                x = resolver_lu(L, U, p, b)
            except ValueError:
                filas.append({"caso": nombre, "tolerancia": tol,
                              "estado": "Rechazado por tolerancia",
                              "error_abs": None, "error_rel": None})
                continue
            resultado = crear_caso(nombre, x, x_ref)
            filas.append({"caso": nombre, "tolerancia": tol,
                          "estado": "APROBADO" if resultado["aprobado"] else "FALLIDO",
                          "error_abs": resultado["error_abs"],
                          "error_rel": resultado["error_rel"]})
    return filas


def _formato(valor):
    """Notación científica, o un guion si no hay valor."""
    return "-" if valor is None else f"{valor:.3e}"


if __name__ == "__main__":
    casos = ejecutar_validaciones()

    for caso in casos:
        estado = "APROBADO" if caso["aprobado"] else "FALLIDO"
        print(f"{caso['nombre']}: error abs = {caso['error_abs']:.3e}, "
              f"error rel = {caso['error_rel']:.3e} -> {estado}")

    aprobadas = sum(1 for c in casos if c["aprobado"])
    print(f"\nResumen: {aprobadas} aprobadas, {len(casos) - aprobadas} fallidas")

    # Estudio de la tolerancia relativa del pivote
    print("\nEstudio de tolerancias relativas del pivote")
    caso_actual = None
    for fila in ejecutar_estudio_tolerancias():
        if fila["caso"] != caso_actual:
            caso_actual = fila["caso"]
            print(f"\n{caso_actual}")
        print(f"  tol = {fila['tolerancia']:.0e}: {fila['estado']}, "
              f"error abs = {_formato(fila['error_abs'])}, "
              f"error rel = {_formato(fila['error_rel'])}")