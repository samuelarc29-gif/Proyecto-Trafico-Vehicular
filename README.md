# Flujos de la red vial

Proyecto final de Métodos Numéricos de la Institución Universitaria Antonio José Camacho.

El programa calcula el flujo vehicular en una red simulada de cuatro nodos mediante factorización LU con pivoteo parcial. La interfaz muestra el ajuste horario por mínimos cuadrados, la validación numérica y la respuesta de la red a cambios en las entradas.

## Instalación en Windows

Se requiere Python 3 con Tkinter y pip. Abra la carpeta descomprimida en Visual Studio Code y use PowerShell en la carpeta donde está `interfaz.py`. Para instalar las dependencias en un entorno nuevo, ejecute los siguientes comandos.

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install numpy matplotlib
```

NumPy se usa como referencia en las pruebas de validación y Matplotlib dibuja las gráficas.

## Ejecutar el programa

```powershell
& ".\.venv\Scripts\python.exe" interfaz.py
```

| Pestaña | Comprobación para la demostración |
|---|---|
| Red vial | Seleccione las 10:00. La red recibe y descarga 196 veh/h. El tramo `x2` transporta 155.76 veh/h. |
| Ajuste horario | Consulte la curva de mínimos cuadrados y la tabla de residuos. El error cuadrático medio es 197.12 (veh/h)². |
| Validación | Pulse **Ejecutar pruebas**. El caso exacto de las 10:00 y las comparaciones con NumPy dan 7 aprobadas y 0 fallidas con una tolerancia de validación absoluta de `1e-9`. |
| Sensibilidad | Compare el caso base de las 10:00 con los dos escenarios de aumento de entradas. El número de condición es 7 en ambas normas. El cambio relativo de los flujos en norma infinito es 4.93 % al subir un 10 % la entrada de N1 y 10.00 % al subir un 10 % las cuatro entradas. |

## Comprobaciones en la terminal

Cierre la ventana del programa y ejecute los scripts desde la misma carpeta.

```powershell
& ".\.venv\Scripts\python.exe" validacion.py
& ".\.venv\Scripts\python.exe" sensibilidad.py
```

`validacion.py` imprime las siete pruebas y el estudio de tolerancias del pivote. En el caso casi singular, la tolerancia `1e-6` rechaza el segundo pivote. Con `1e-9` y `1e-12` se obtiene una solución cuyo error absoluto, cercano a `7.401e-9`, supera el criterio de validación de `1e-9`.

`sensibilidad.py` imprime las normas matriciales, los flujos de cada escenario y los cambios relativos.

## Archivos del proyecto

| Archivo | Función |
|---|---|
| `interfaz.py` | Abre la interfaz de cuatro pestañas. |
| `modelo_red.py` | Define la matriz, las entradas simuladas por hora y el balance de la red. |
| `metodos.py` | Implementa la factorización LU con pivoteo parcial y las sustituciones triangulares. |
| `ajuste.py` | Calcula y evalúa el ajuste cuadrático por mínimos cuadrados. |
| `validacion.py` | Compara resultados con NumPy y con una solución exacta. También incluye el estudio de tolerancias. |
| `sensibilidad.py` | Calcula el número de condición y compara escenarios de entrada. |
| `graficas.py` | Genera los archivos PNG del ajuste horario y de los flujos internos. |
