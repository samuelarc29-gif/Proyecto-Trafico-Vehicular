
from pathlib import Path

import matplotlib.pyplot as plt

from metodos import factorizar_lu, resolver_lu
from modelo_red import A, HORAS, Q_TOTALES, construir_entradas, construir_b
from ajuste import ajustar_cuadratica, evaluar_ajuste

CARPETA = Path(__file__).resolve().parent / "resultados"  
DPI = 200


def generar_graficas():
    """Crea, guarda y muestra las dos figuras."""
    CARPETA.mkdir(exist_ok=True)

    
    coef = ajustar_cuadratica(HORAS, Q_TOTALES)
    n = 201
    t_curva = [6 + 4 * i / (n - 1) for i in range(n)]  
    q_curva = [evaluar_ajuste(t, coef) for t in t_curva]

    fig1, ax1 = plt.subplots(figsize=(8, 5))
    ax1.plot(HORAS, Q_TOTALES, "o", color="tab:red", label="Datos simulados")
    ax1.plot(t_curva, q_curva, "-", color="tab:blue", label="Ajuste cuadrático")
    ax1.set_xlabel("Hora")
    ax1.set_ylabel("Flujo de entrada (veh/h)")
    ax1.set_title("Entrada total por hora (datos simulados)")
    ax1.set_xticks(HORAS)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    fig1.tight_layout()
    fig1.savefig(CARPETA / "ajuste_horario.png", dpi=DPI)

   
    L, U, p = factorizar_lu(A)
    flujos = [[], [], [], []]  
    for Q in Q_TOTALES:
        b = construir_b(construir_entradas(Q))
        x = resolver_lu(L, U, p, b)
        for i in range(4):
            flujos[i].append(x[i])

    fig2, ax2 = plt.subplots(figsize=(8, 5))
    for i in range(4):
        ax2.plot(HORAS, flujos[i], marker="o", label=f"x{i + 1}")
    ax2.set_xlabel("Hora")
    ax2.set_ylabel("Flujo interno (veh/h)")
    ax2.set_title("Flujos internos por hora (datos simulados)")
    ax2.set_xticks(HORAS)
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    fig2.tight_layout()
    fig2.savefig(CARPETA / "flujos_internos.png", dpi=DPI)

    
    plt.show()


if __name__ == "__main__":
    generar_graficas()