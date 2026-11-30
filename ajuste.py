
from metodos import factorizar_lu, resolver_lu
from modelo_red import HORAS, Q_TOTALES

T0 = 8  


def ajustar_cuadratica(horas, caudales):
    """Devuelve [a0, a1, a2] de Q(u) = a0 + a1*u + a2*u^2, con u = t - 8."""
    if len(horas) != len(caudales):
        raise ValueError("horas y caudales deben tener la misma longitud.")
    if len(horas) < 3:
        raise ValueError("Se necesitan al menos tres observaciones.")
    if len(set(horas)) < 3:
        raise ValueError("Se necesitan al menos tres horas distintas.")

    u = [t - T0 for t in horas]

    
    s = [0.0] * 5
    for k in range(5):
        for ui in u:
            s[k] += ui ** k

    
    r = [0.0] * 3
    for k in range(3):
        for ui, qi in zip(u, caudales):
            r[k] += (ui ** k) * qi

    # Ecuaciones normales: N·a = r, con N[i][j] = s[i+j]
    N = [[s[i + j] for j in range(3)] for i in range(3)]

    L, U, p = factorizar_lu(N)
    return resolver_lu(L, U, p, r)


def evaluar_ajuste(t, coeficientes):
    """Evalúa el polinomio en la hora t (u = t - 8)."""
    u = t - T0
    return coeficientes[0] + coeficientes[1] * u + coeficientes[2] * u ** 2


if __name__ == "__main__":
    # 1. Coeficientes
    a = ajustar_cuadratica(HORAS, Q_TOTALES)
    print(f"a0 = {a[0]:.6f}, a1 = {a[1]:.6f}, a2 = {a[2]:.6f}")

    # 2. Tabla de ajuste y residuos
    print("\nHora |  Q original | Q ajustada |  Residuo")
    suma_cuadrados = 0.0
    for t, q in zip(HORAS, Q_TOTALES):
        q_aj = evaluar_ajuste(t, a)
        residuo = q - q_aj
        suma_cuadrados += residuo ** 2
        print(f"{t:4d} | {q:11.4f} | {q_aj:10.4f} | {residuo:8.4f}")

    # 3. Error cuadrático medio
    ecm = suma_cuadrados / len(HORAS)
    print(f"\nError cuadrático medio = {ecm:.6f}")

    # 4. No negatividad en [6, 10]: extremos y vértice (si está en el intervalo)
    candidatos = [6, 10]
    if a[2] != 0:
        t_vertice = T0 - a[1] / (2 * a[2])
        if 6 <= t_vertice <= 10:
            candidatos.append(t_vertice)
    minimo = min(evaluar_ajuste(t, a) for t in candidatos)
    print(f"Mínimo evaluado en {candidatos}: {minimo:.4f}")
    print("APROBADO" if minimo >= 0 else "FALLIDO")