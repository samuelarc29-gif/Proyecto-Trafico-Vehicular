# metodos.py
# Factorización LU con pivoteo parcial y sustituciones triangulares (solo Python básico).

TOL_RELATIVA = 1e-12  # tolerancia relativa predeterminada, relativa a la escala de la matriz


def _validar_matriz(A):
    """Verifica que A sea una matriz cuadrada no vacía."""
    n = len(A)
    if n == 0:
        raise ValueError("La matriz está vacía.")
    for fila in A:
        if len(fila) != n:
            raise ValueError("La matriz debe ser cuadrada (n x n).")
    return n


def _validar_vector(v, n, nombre):
    """Verifica que el vector tenga longitud n."""
    if len(v) != n:
        raise ValueError(f"El vector {nombre} debe tener longitud {n}, pero tiene {len(v)}.")


def _escala(M):
    """Mayor valor absoluto de la matriz."""
    return max(abs(x) for fila in M for x in fila)


def factorizar_lu(A, tol_relativa=TOL_RELATIVA):
    """Devuelve L, U y p tales que A[p] = L·U (pivoteo parcial).

    Un pivote con valor absoluto menor que tol_relativa * escala(A) se considera nulo.
    """
    n = _validar_matriz(A)
    escala = _escala(A)
    if escala == 0:
        raise ValueError("Matriz singular: todos sus elementos son cero.")
    tol = tol_relativa * escala

    U = [[float(x) for x in fila] for fila in A]      # copia de A
    L = [[0.0] * n for _ in range(n)]
    p = list(range(n))

    for k in range(n):
        # Buscar el pivote de mayor valor absoluto en la columna k
        fila_piv = k
        for i in range(k + 1, n):
            if abs(U[i][k]) > abs(U[fila_piv][k]):
                fila_piv = i

        if abs(U[fila_piv][k]) < tol:
            raise ValueError(f"Matriz singular: pivote numéricamente nulo en la columna {k}.")

        # Intercambio de filas (también en p y en las columnas ya calculadas de L)
        if fila_piv != k:
            U[k], U[fila_piv] = U[fila_piv], U[k]
            p[k], p[fila_piv] = p[fila_piv], p[k]
            L[k][:k], L[fila_piv][:k] = L[fila_piv][:k], L[k][:k]

        # Eliminación hacia abajo
        for i in range(k + 1, n):
            m = U[i][k] / U[k][k]
            L[i][k] = m
            for j in range(k, n):
                U[i][j] -= m * U[k][j]
            U[i][k] = 0.0  # queda exactamente en cero

    for i in range(n):
        L[i][i] = 1.0
    return L, U, p


def sustitucion_adelante(L, b):
    """Resuelve L·y = b con L triangular inferior."""
    n = _validar_matriz(L)
    _validar_vector(b, n, "b")
    tol = TOL_RELATIVA * _escala(L)
    y = [0.0] * n
    for i in range(n):
        if abs(L[i][i]) < tol:
            raise ValueError(f"Diagonal nula en L (fila {i}).")
        suma = 0.0
        for j in range(i):
            suma += L[i][j] * y[j]
        y[i] = (b[i] - suma) / L[i][i]
    return y


def sustitucion_atras(U, y):
    """Resuelve U·x = y con U triangular superior."""
    n = _validar_matriz(U)
    _validar_vector(y, n, "y")
    tol = TOL_RELATIVA * _escala(U)
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        if abs(U[i][i]) < tol:
            raise ValueError(f"Diagonal nula en U (fila {i}): matriz singular.")
        suma = 0.0
        for j in range(i + 1, n):
            suma += U[i][j] * x[j]
        x[i] = (y[i] - suma) / U[i][i]
    return x


def resolver_lu(L, U, p, b):
    """Resuelve A·x = b usando L, U y p (A[p] = L·U)."""
    n = _validar_matriz(L)
    if _validar_matriz(U) != n:
        raise ValueError("L y U deben tener el mismo tamaño.")
    _validar_vector(p, n, "p")
    _validar_vector(b, n, "b")
    if sorted(p) != list(range(n)):
        raise ValueError("p no es una permutación válida de índices.")

    b_permutado = [b[p[i]] for i in range(n)]
    y = sustitucion_adelante(L, b_permutado)
    return sustitucion_atras(U, y)


# ---------------------------------------------------------------- pruebas
def _multiplicar(L, U):
    """Producto de matrices L·U con ciclos básicos."""
    n = len(L)
    return [[sum(L[i][k] * U[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def _residuo_maximo(A, x, b):
    """Máximo valor absoluto de A·x - b."""
    n = len(A)
    return max(abs(sum(A[i][j] * x[j] for j in range(n)) - b[i]) for i in range(n))


def _error_lu(A, L, U, p):
    """Máxima diferencia absoluta entre A[p] y L·U."""
    LU = _multiplicar(L, U)
    n = len(A)
    return max(abs(A[p[i]][j] - LU[i][j]) for i in range(n) for j in range(n))


def _probar(nombre, A, b, esperado=None):
    """Ejecuta una prueba y devuelve True si aprobó."""
    print(f"\n--- {nombre} ---")
    try:
        L, U, p = factorizar_lu(A)
        x = resolver_lu(L, U, p, b)
    except ValueError as e:
        print("ValueError:", e)
        return False

    error_lu = _error_lu(A, L, U, p)
    residuo = _residuo_maximo(A, x, b)
    print("p =", p)
    print("x =", x)
    print("max |A[p] - L·U| =", error_lu)
    print("max |Ax - b|     =", residuo)

    ok = error_lu < 1e-9 and residuo < 1e-9
    if esperado is not None:
        ok = ok and all(abs(x[i] - esperado[i]) < 1e-9 for i in range(len(x)))
    print("APROBADA" if ok else "FALLIDA")
    return ok


if __name__ == "__main__":
    resultados = []

    resultados.append(_probar("Prueba 1: sistema 2x2",
                              [[2, 1], [1, 3]], [5, 5], [2, 1]))

    resultados.append(_probar("Prueba 2: requiere intercambio de filas",
                              [[0, 2], [1, 3]], [4, 7], [1, 2]))

    # Prueba 3: debe detectar singularidad (aprobada si lanza ValueError)
    print("\n--- Prueba 3: matriz singular ---")
    try:
        factorizar_lu([[1, 2], [2, 4]])
        print("No detectó singularidad")
        print("FALLIDA")
        resultados.append(False)
    except ValueError as e:
        print("ValueError:", e)
        print("APROBADA")
        resultados.append(True)

    resultados.append(_probar("Prueba 4: red vial",
                              [[1, 0, 0, -0.75],
                               [-0.75, 1, 0, 0],
                               [0, -0.75, 1, 0],
                               [0, 0, -0.75, 1]],
                              [75, 60, 45, 30]))

    print(f"\nResumen: {sum(resultados)} aprobadas, {len(resultados) - sum(resultados)} fallidas")