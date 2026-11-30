
from metodos import factorizar_lu, resolver_lu

A = [[1, 0, 0, -0.75],
     [-0.75, 1, 0, 0],
     [0, -0.75, 1, 0],
     [0, 0, -0.75, 1]]
HORAS = [6, 7, 8, 9, 10]
Q_TOTALES = [168, 252, 336, 280, 196]  


def construir_entradas(Q):
    """Reparte la entrada total Q entre los cuatro nodos."""
    return [5 * Q / 14, 4 * Q / 14, 3 * Q / 14, 2 * Q / 14]


def construir_b(q):
    """Vector del lado derecho: b[i] = 0.75 * q[i]."""
    return [0.75 * qi for qi in q]


def comprobar_balances(q, x, d):
    """Máximo desequilibrio absoluto: 4 balances nodales y balance global."""
    maximo = 0.0
    for i in range(4):
        desequilibrio = abs(q[i] + x[(i - 1) % 4] - x[i] - d[i])
        maximo = max(maximo, desequilibrio)
    maximo = max(maximo, abs(sum(q) - sum(d)))
    return maximo


if __name__ == "__main__":
    L, U, p = factorizar_lu(A)  

    print("Hora |    Q |      x1      x2      x3      x4 |      d1      d2      d3      d4")
    resultados = []
    for hora, Q in zip(HORAS, Q_TOTALES):
        q = construir_entradas(Q)
        b = construir_b(q)
        x = resolver_lu(L, U, p, b)
        d = [0.25 * (q[i] + x[(i - 1) % 4]) for i in range(4)]

        fila_x = " ".join(f"{v:8.4f}" for v in x)
        fila_d = " ".join(f"{v:8.4f}" for v in d)
        print(f"{hora:4d} | {Q:4d} | {fila_x} | {fila_d}")

        
        desequilibrio = comprobar_balances(q, x, d)
        no_negativos = all(v >= 0 for v in x) and all(v >= 0 for v in d)
        resultados.append((hora, no_negativos and desequilibrio < 1e-9, desequilibrio))

    print()
    for hora, ok, desequilibrio in resultados:
        estado = "APROBADO" if ok else "FALLIDO"
        print(f"Hora {hora}: {estado} (desequilibrio máx = {desequilibrio:.3e})")