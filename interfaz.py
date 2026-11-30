# interfaz.py
# Interfaz Tkinter con cuatro pestañas: «Red vial», «Ajuste horario», «Validación» y «Sensibilidad».
import tkinter as tk
from tkinter import ttk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from metodos import factorizar_lu, resolver_lu
from modelo_red import (A, HORAS, Q_TOTALES, construir_entradas,
                        construir_b, comprobar_balances)
from ajuste import ajustar_cuadratica, evaluar_ajuste, T0
from validacion import ejecutar_validaciones
from sensibilidad import analizar_sensibilidad

# Posiciones de los nodos en el Canvas (esquinas de un rectángulo)
NODOS = {
    "N1": (250, 130),  # arriba izquierda
    "N2": (650, 130),  # arriba derecha
    "N3": (650, 400),  # abajo derecha
    "N4": (250, 400),  # abajo izquierda
}
RADIO = 42
TOLERANCIA = 1e-9  # veh/h


class Ventana:
    def __init__(self, raiz):
        self.raiz = raiz
        raiz.title("Flujos de la red vial")

        # Una sola factorización al abrir la ventana
        self.L, self.U, self.p = factorizar_lu(A)

        # Notebook con las cuatro pestañas
        ttk.Style().configure("TNotebook.Tab", font=("Arial", 14), padding=(14, 6))
        cuaderno = ttk.Notebook(raiz)
        cuaderno.pack(fill="both", expand=True)

        pestana_red = tk.Frame(cuaderno)
        pestana_ajuste = tk.Frame(cuaderno)
        pestana_validacion = tk.Frame(cuaderno)
        pestana_sensibilidad = tk.Frame(cuaderno)
        cuaderno.add(pestana_red, text="Red vial")
        cuaderno.add(pestana_ajuste, text="Ajuste horario")
        cuaderno.add(pestana_validacion, text="Validación")
        cuaderno.add(pestana_sensibilidad, text="Sensibilidad")

        self.crear_pestana_red(pestana_red)
        self.crear_pestana_ajuste(pestana_ajuste)
        self.crear_pestana_validacion(pestana_validacion)
        self.crear_pestana_sensibilidad(pestana_sensibilidad)

    # ------------------------------------------------------------ Red vial
    def crear_pestana_red(self, pestana):
        """Selector de hora, entrada total, circuito y panel de balance."""
        superior = tk.Frame(pestana)
        superior.pack(pady=10)
        tk.Label(superior, text="Hora:", font=("Arial", 18)).pack(side="left", padx=8)
        self.selector = ttk.Combobox(
            superior, values=[f"{h:02d}:00" for h in HORAS],
            state="readonly", width=7, font=("Arial", 18))
        self.selector.current(HORAS.index(8))  # empieza en las 08:00
        self.selector.pack(side="left")
        self.selector.bind("<<ComboboxSelected>>", self.actualizar)

        # Entrada total Q (arriba)
        self.etiqueta_q = tk.Label(pestana, font=("Arial", 26, "bold"))
        self.etiqueta_q.pack(pady=5)

        # Zona central: circuito a la izquierda, panel de balance a la derecha
        centro = tk.Frame(pestana)
        centro.pack(padx=10, pady=10)

        self.canvas = tk.Canvas(centro, width=900, height=520, bg="white")
        self.canvas.pack(side="left")

        self.crear_panel(centro)

        self.actualizar()

    def crear_panel(self, padre):
        """Panel compacto «Balance de la red»: tabla de q y d con totales."""
        panel = tk.LabelFrame(padre, text="Balance de la red",
                              font=("Arial", 16, "bold"), padx=10, pady=10)
        panel.pack(side="left", fill="y", padx=(10, 0))

        fuente = ("Arial", 15)
        negrita = ("Arial", 15, "bold")

        # Encabezados
        for col, texto in enumerate(["Nodo", "q (veh/h)", "d (veh/h)"]):
            tk.Label(panel, text=texto, font=negrita).grid(row=0, column=col, padx=6, pady=3)

        # Filas de los cuatro nodos
        self.celdas_q = []
        self.celdas_d = []
        for i in range(4):
            tk.Label(panel, text=f"N{i + 1}", font=fuente).grid(row=i + 1, column=0, padx=6, pady=2)
            cq = tk.Label(panel, font=fuente, width=9, anchor="e")
            cq.grid(row=i + 1, column=1, padx=6, pady=2)
            cd = tk.Label(panel, font=fuente, width=9, anchor="e")
            cd.grid(row=i + 1, column=2, padx=6, pady=2)
            self.celdas_q.append(cq)
            self.celdas_d.append(cd)

        # Fila de totales al pie
        ttk.Separator(panel, orient="horizontal").grid(
            row=5, column=0, columnspan=3, sticky="ew", pady=4)
        tk.Label(panel, text="Total", font=negrita).grid(row=6, column=0, padx=6, pady=2)
        self.total_q = tk.Label(panel, font=negrita, width=9, anchor="e")
        self.total_q.grid(row=6, column=1, padx=6, pady=2)
        self.total_d = tk.Label(panel, font=negrita, width=9, anchor="e")
        self.total_d.grid(row=6, column=2, padx=6, pady=2)

        # Desequilibrio máximo y estado
        self.etiqueta_desequilibrio = tk.Label(panel, font=("Arial", 13), justify="center")
        self.etiqueta_desequilibrio.grid(row=7, column=0, columnspan=3, pady=(12, 2))
        self.etiqueta_estado = tk.Label(panel, font=("Arial", 16, "bold"))
        self.etiqueta_estado.grid(row=8, column=0, columnspan=3, pady=2)

    def actualizar(self, evento=None):
        """Calcula los flujos de la hora seleccionada y redibuja."""
        hora = HORAS[self.selector.current()]
        Q = Q_TOTALES[HORAS.index(hora)]
        q = construir_entradas(Q)
        b = construir_b(q)
        x = resolver_lu(self.L, self.U, self.p, b)

        self.etiqueta_q.config(text=f"Entrada total Q = {Q} veh/h")
        self.dibujar(x)
        self.actualizar_panel(q, x)

    def actualizar_panel(self, q, x):
        """Muestra q, d, totales y desequilibrio (se redondea solo al mostrar)."""
        d = [0.25 * (q[i] + x[(i - 1) % 4]) for i in range(4)]
        desequilibrio = comprobar_balances(q, x, d)

        for i in range(4):
            self.celdas_q[i].config(text=f"{q[i]:.2f}")
            self.celdas_d[i].config(text=f"{d[i]:.2f}")
        self.total_q.config(text=f"{sum(q):.2f}")
        self.total_d.config(text=f"{sum(d):.2f}")

        self.etiqueta_desequilibrio.config(
            text=f"Desequilibrio máx. = {desequilibrio:.2e} veh/h")
        if desequilibrio < TOLERANCIA:
            self.etiqueta_estado.config(text="Balance correcto", fg="green")
        else:
            self.etiqueta_estado.config(text="Fuera de tolerancia", fg="red")

    def dibujar(self, x):
        """Dibuja nodos, flechas y valores x1..x4."""
        c = self.canvas
        c.delete("all")

        # Nodos
        for nombre, (cx, cy) in NODOS.items():
            c.create_oval(cx - RADIO, cy - RADIO, cx + RADIO, cy + RADIO,
                          fill="lightblue", outline="black", width=3)
            c.create_text(cx, cy, text=nombre, font=("Arial", 22, "bold"))

        # Flechas (inicio, fin) y posición de su etiqueta, en orden x1..x4
        e = RADIO
        flechas = [
            ((250 + e, 130), (650 - e, 130), (450, 85)),    # x1: N1 → N2
            ((650, 130 + e), (650, 400 - e), (770, 265)),   # x2: N2 → N3
            ((650 - e, 400), (250 + e, 400), (450, 445)),   # x3: N3 → N4
            ((250, 400 - e), (250, 130 + e), (130, 265)),   # x4: N4 → N1
        ]
        for i, (ini, fin, pos) in enumerate(flechas):
            c.create_line(ini[0], ini[1], fin[0], fin[1],
                          arrow=tk.LAST, width=6, arrowshape=(22, 26, 10),
                          fill="darkred")
            c.create_text(pos[0], pos[1],
                          text=f"x{i + 1}\n{x[i]:.2f} veh/h",
                          font=("Arial", 20, "bold"), justify="center")

    # ------------------------------------------------------- Ajuste horario
    def crear_pestana_ajuste(self, pestana):
        """Gráfica integrada, ecuación, tabla de residuos y error cuadrático medio."""
        # Coeficientes calculados con nuestro ajuste
        a = ajustar_cuadratica(HORAS, Q_TOTALES)

        # Curva en 201 puntos entre las 06:00 y las 10:00
        n = 201
        t_curva = [6 + 4 * i / (n - 1) for i in range(n)]
        q_curva = [evaluar_ajuste(t, a) for t in t_curva]

        # Gráfica integrada con FigureCanvasTkAgg
        figura = Figure(figsize=(7, 5), dpi=100)
        eje = figura.add_subplot(111)
        eje.plot(HORAS, Q_TOTALES, "o", color="tab:red", markersize=9,
                 label="Datos simulados")
        eje.plot(t_curva, q_curva, "-", color="tab:blue", linewidth=2.5,
                 label="Ajuste cuadrático")
        eje.set_xlabel("Hora", fontsize=13)
        eje.set_ylabel("Flujo de entrada (veh/h)", fontsize=13)
        eje.set_title("Entrada total por hora (datos simulados)", fontsize=14)
        eje.set_xticks(HORAS)
        eje.set_xticklabels([f"{h:02d}:00" for h in HORAS])
        eje.grid(True, alpha=0.3)
        eje.legend(fontsize=12)
        figura.tight_layout()

        lienzo = FigureCanvasTkAgg(figura, master=pestana)
        lienzo.get_tk_widget().pack(side="left", padx=10, pady=10)
        lienzo.draw()

        # Panel derecho
        derecha = tk.Frame(pestana)
        derecha.pack(side="left", fill="y", padx=10, pady=10)

        # Ecuación con u = t - T0
        tk.Label(derecha, text="Ecuación ajustada", font=("Arial", 16, "bold")).pack(anchor="w")
        ecuacion = (f"Q(u) = {a[0]:.2f} {a[1]:+.2f}·u {a[2]:+.2f}·u²\n"
                    f"u = t − {T0}")
        tk.Label(derecha, text=ecuacion, font=("Arial", 15), justify="left").pack(
            anchor="w", pady=(2, 12))

        # Tabla: entrada simulada, ajustada y residuo (simulada − ajustada)
        tabla = tk.LabelFrame(derecha, text="Residuos por hora",
                              font=("Arial", 14, "bold"), padx=10, pady=8)
        tabla.pack(anchor="w")
        fuente = ("Arial", 14)
        negrita = ("Arial", 14, "bold")
        encabezados = ["Hora", "Simulada", "Ajustada", "Residuo"]
        for col, texto in enumerate(encabezados):
            tk.Label(tabla, text=texto, font=negrita).grid(row=0, column=col, padx=6, pady=3)

        suma_cuadrados = 0.0
        for fila, (t, q) in enumerate(zip(HORAS, Q_TOTALES), start=1):
            q_aj = evaluar_ajuste(t, a)
            residuo = q - q_aj
            suma_cuadrados += residuo ** 2
            valores = [f"{t:02d}:00", f"{q:.2f}", f"{q_aj:.2f}", f"{residuo:.2f}"]
            for col, texto in enumerate(valores):
                tk.Label(tabla, text=texto, font=fuente, width=9,
                         anchor="e").grid(row=fila, column=col, padx=6, pady=2)

        # Error cuadrático medio de los cinco puntos
        ecm = suma_cuadrados / len(HORAS)
        tk.Label(derecha, text=f"Error cuadrático medio = {ecm:.2f}",
                 font=("Arial", 15, "bold")).pack(anchor="w", pady=(12, 0))

    # ---------------------------------------------------------- Validación
    def crear_pestana_validacion(self, pestana):
        """Botón para ejecutar las pruebas y tabla con sus resultados."""
        estilo = ttk.Style()
        estilo.configure("Treeview", font=("Arial", 13), rowheight=30)
        estilo.configure("Treeview.Heading", font=("Arial", 14, "bold"))

        tk.Button(pestana, text="Ejecutar pruebas", font=("Arial", 16, "bold"),
                  command=self.ejecutar_pruebas).pack(pady=12)

        columnas = ("caso", "error_abs", "error_rel", "estado")
        self.tabla_validacion = ttk.Treeview(pestana, columns=columnas,
                                             show="headings", height=8)
        encabezados = {"caso": "Caso", "error_abs": "Error absoluto",
                       "error_rel": "Error relativo", "estado": "Estado"}
        anchos = {"caso": 360, "error_abs": 170, "error_rel": 170, "estado": 140}
        for col in columnas:
            self.tabla_validacion.heading(col, text=encabezados[col])
            self.tabla_validacion.column(col, width=anchos[col],
                                         anchor="w" if col == "caso" else "center")
        self.tabla_validacion.tag_configure("aprobado", foreground="green")
        self.tabla_validacion.tag_configure("fallido", foreground="red")
        self.tabla_validacion.pack(padx=10, pady=5)

        self.etiqueta_resumen = tk.Label(pestana, font=("Arial", 16, "bold"))
        self.etiqueta_resumen.pack(pady=10)

    def ejecutar_pruebas(self):
        """Ejecuta las validaciones y actualiza la tabla y el resumen."""
        casos = ejecutar_validaciones()

        # Borra las filas anteriores antes de llenar de nuevo
        self.tabla_validacion.delete(*self.tabla_validacion.get_children())

        for caso in casos:
            estado = "APROBADO" if caso["aprobado"] else "FALLIDO"
            etiqueta = "aprobado" if caso["aprobado"] else "fallido"
            self.tabla_validacion.insert(
                "", "end",
                values=(caso["nombre"], f"{caso['error_abs']:.3e}",
                        f"{caso['error_rel']:.3e}", estado),
                tags=(etiqueta,))

        aprobadas = sum(1 for c in casos if c["aprobado"])
        self.etiqueta_resumen.config(
            text=f"Resumen: {aprobadas} aprobadas, {len(casos) - aprobadas} fallidas")

    # --------------------------------------------------------- Sensibilidad
    def crear_pestana_sensibilidad(self, pestana):
        """Barras agrupadas de flujos, números de condición y tabla por escenario."""
        r = analizar_sensibilidad()
        escenarios = r["escenarios"]

        # Gráfica de barras agrupadas: base y los dos escenarios por tramo
        series = [("Base 10:00", r["x_base"], "tab:gray"),
                  ("+10 % solo N1", escenarios[0]["x"], "tab:orange"),
                  ("+10 % en las 4 entradas", escenarios[1]["x"], "tab:blue")]
        ancho = 0.25
        figura = Figure(figsize=(7, 5), dpi=100)
        eje = figura.add_subplot(111)
        for k, (nombre, valores, color) in enumerate(series):
            posiciones = [i + (k - 1) * ancho for i in range(4)]
            eje.bar(posiciones, valores, width=ancho, label=nombre, color=color)
        eje.set_xticks(range(4))
        eje.set_xticklabels(["x1", "x2", "x3", "x4"])
        eje.set_xlabel("Tramo", fontsize=13)
        eje.set_ylabel("Flujo interno (veh/h)", fontsize=13)
        eje.set_title("Sensibilidad de los flujos a las 10:00", fontsize=14)
        eje.grid(True, axis="y", alpha=0.3)
        eje.set_axisbelow(True)
        eje.legend(fontsize=11)
        figura.tight_layout()

        lienzo = FigureCanvasTkAgg(figura, master=pestana)
        lienzo.get_tk_widget().pack(side="left", padx=10, pady=10)
        lienzo.draw()

        # Panel derecho
        derecha = tk.Frame(pestana)
        derecha.pack(side="left", fill="y", padx=10, pady=10)

        # Números de condición
        tk.Label(derecha, text="Número de condición", font=("Arial", 16, "bold")).pack(anchor="w")
        tk.Label(derecha,
                 text=f"Norma 1: {r['cond_1']:.4f}\nNorma infinito: {r['cond_inf']:.4f}",
                 font=("Arial", 15), justify="left").pack(anchor="w", pady=(2, 12))

        # Tabla por escenario (porcentajes con dos decimales)
        tabla = tk.LabelFrame(derecha, text="Cambios relativos y cota",
                              font=("Arial", 14, "bold"), padx=10, pady=8)
        tabla.pack(anchor="w")
        fuente = ("Arial", 14)
        negrita = ("Arial", 14, "bold")
        encabezados = ["Escenario", "Cambio en b", "Cambio en x", "Cota teórica"]
        for col, texto in enumerate(encabezados):
            tk.Label(tabla, text=texto, font=negrita).grid(row=0, column=col, padx=6, pady=3)

        nombres = ["+10 % solo N1", "+10 % en las 4"]
        for fila, (nombre, e) in enumerate(zip(nombres, escenarios), start=1):
            valores = [nombre, f"{e['cambio_b'] * 100:.2f} %",
                       f"{e['cambio_x'] * 100:.2f} %", f"{e['cota'] * 100:.2f} %"]
            for col, texto in enumerate(valores):
                tk.Label(tabla, text=texto, font=fuente,
                         anchor="w" if col == 0 else "e").grid(
                    row=fila, column=col, padx=6, pady=2, sticky="ew")

        tk.Label(derecha, text="Cota = cond. infinito × cambio relativo en b",
                 font=("Arial", 12)).pack(anchor="w", pady=(10, 0))


if __name__ == "__main__":
    raiz = tk.Tk()
    Ventana(raiz)
    raiz.mainloop()