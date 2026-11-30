# sensibilidad.py
# Sensibilidad de la red: inversa por LU, números de condición y dos escenarios de demanda.
from metodos import factorizar_lu, resolver_lu
from modelo_red import A, construir_entradas, construir_b

Q_BASE = 196  # caso base: 10:00


def norma1_matriz(M):
    """Norma 1: máxima suma de valores absolutos por columna."""
    n = len(M)
    return max(sum(abs(M[i][j]) for i in range(n)) for j in range(n))


def norma_inf_matriz(M):
    """Norma infinito: máxima suma de valores absolutos por fila."""
    return max(sum(abs(v) for v in fila) for fila in M)


def norma_inf_vector(v):
    """Norma infinito de un vector."""
    return max(abs(vi) for vi in v)


def cambio_relativo(base, nuevo):
    """||nuevo - base||_inf / ||base||_inf."""
    diferencia = [n - b for n, b in zip(nuevo, base)]
    return norma_inf_vector(diferencia) / norma_inf_vector(base)


def calcular_inversa(L, U, p):
    """Inversa de A: resuelve con LU una vez por cada columna de la identidad."""
    n = len(L)
    inversa = [[0.0] * n for _ in range(n)]
    for j in range(n):
        e = [1.0 if i == j else 0.0 for i in range(n)]
        columna = resolver_lu(L, U, p, e)
        for i in range(n):
            inversa[i][j] = columna[i]
    return inversa


def analizar_sensibilidad():
    """Devuelve normas, condiciones, flujos y cambios relativos de cada escenario."""
    # Una sola factorización de A
    L, U, p = factorizar_lu(A)
    inversa = calcular_inversa(L, U, p)

    normas = {
        "A_1": norma1_matriz(A), "A_inf": norma_inf_matriz(A),
        "Ainv_1": norma1_matriz(inversa), "Ainv_inf": norma_inf_matriz(inversa),
    }
    cond_1 = normas["A_1"] * normas["Ainv_1"]
    cond_inf = normas["A_inf"] * normas["Ainv_inf"]

    # Caso base (10:00)
    q_base = construir_entradas(Q_BASE)
    b_base = construir_b(q_base)
    x_base = resolver_lu(L, U, p, b_base)

    # Escenario 1: +10 % solo en N1. Escenario 2: +10 % en las cuatro entradas
    q_esc1 = [q_base[0] * 1.10] + q_base[1:]
    q_esc2 = [qi * 1.10 for qi in q_base]

    escenarios = []
    for nombre, q in [("Esc. 1: +10 % solo N1", q_esc1),
                      ("Esc. 2: +10 % en las 4 entradas", q_esc2)]:
        b = construir_b(q)
        x = resolver_lu(L, U, p, b)  # mismos factores LU
        cambio_b = cambio_relativo(b_base, b)
        cambio_x = cambio_relativo(x_base, x)
        escenarios.append({"nombre": nombre, "x": x,
                           "cambio_b": cambio_b, "cambio_x": cambio_x,
                           "cota": cond_inf * cambio_b})

    return {"inversa": inversa, "normas": normas, "cond_1": cond_1,
            "cond_inf": cond_inf, "x_base": x_base, "escenarios": escenarios}


if __name__ == "__main__":
    r = analizar_sensibilidad()
    n = r["normas"]

    print("Normas y número de condición de A")
    print(f"  ||A||_1    = {n['A_1']:.4f}    ||A^-1||_1    = {n['Ainv_1']:.4f}    "
          f"cond_1   = {r['cond_1']:.4f}")
    print(f"  ||A||_inf  = {n['A_inf']:.4f}    ||A^-1||_inf  = {n['Ainv_inf']:.4f}    "
          f"cond_inf = {r['cond_inf']:.4f}")

    print("\nFlujos por tramo (veh/h), 10:00")
    print(f"{'Caso':34s}{'x1':>10s}{'x2':>10s}{'x3':>10s}{'x4':>10s}")
    filas = [("Base", r["x_base"])] + [(e["nombre"], e["x"]) for e in r["escenarios"]]
    for nombre, x in filas:
        print(f"{nombre:34s}" + "".join(f"{v:10.4f}" for v in x))

    print("\nSensibilidad (norma infinito)")
    print(f"{'Escenario':34s}{'Cambio rel. b':>15s}{'Cambio rel. x':>15s}{'Cota':>12s}")
    for e in r["escenarios"]:
        print(f"{e['nombre']:34s}{e['cambio_b']:15.4e}{e['cambio_x']:15.4e}{e['cota']:12.4e}")