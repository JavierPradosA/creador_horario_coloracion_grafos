# Planificador de exámenes con coloración de grafos

Aplicación web local en español, basada en el artículo de Malkawi, Al-Haj Hassan y Al-Haj Hassan (2008). No usa Streamlit ni necesita descargar paquetes npm.

## Abrir en el navegador

1. Instala Node.js si aún no está instalado.
2. Abre una terminal en esta carpeta.
3. Ejecuta:

   ```bash
   npm start
   ```

4. Se abrirá el navegador. La terminal muestra la dirección exacta; normalmente es **http://localhost:3000**. Si el entorno bloquea el puerto local, `npm start` abre la aplicación directamente desde sus archivos. Si el puerto ya está ocupado, prueba automáticamente el siguiente.

La aplicación arranca con un ejemplo sintético de cinco asignaturas. Puedes editar e importar/exportar CSV, arrastrar vértices, configurar las restricciones, inspeccionar el registro del algoritmo, revisar el horario y comparar parámetros. Deja abierta la terminal mientras la usas; pulsa `Ctrl+C` para detener el servidor.

## Datos CSV

Columnas requeridas: `id,nombre,secciones,alumnos`. Separa los alumnos con punto y coma, comas o espacios. Cada asignatura multigrupo es un vértice y consume una sesión por grupo.

## Método e interpretaciones

El grafo no dirigido asigna a cada arista el número de estudiantes compartidos. El orden de vértices es grado descendente, mayor peso incidente descendente y, como desempate, identificador ascendente. Los colores son pares `(día, franja)` y se prueban en orden ascendente.

El artículo define `D₁=|K−J|` para franjas del mismo día y `D₂=|K−I|` para días. Para colores `(I,J)` y `(K,G)`, se interpreta `D=γ|K−I|+|G−J|`; la notación impresa permuta algunos índices, pero la fórmula desarrollada confirma la interpretación por día y franja. El pseudocódigo prohíbe cursos en conflicto el mismo día cuando `D₁≤1` y comprueba un máximo de dos exámenes diarios. La introducción también menciona un máximo de días libres entre exámenes, ausente del pseudocódigo: el selector «Variante ampliada» permite comprobarlo por separado.

El parámetro γ queda visible, pero no altera la selección voraz porque el pseudocódigo del artículo no usa `D` como objetivo explícito. Un fallo del algoritmo voraz no demuestra que la instancia sea inviable. El número cromático exacto se calcula por búsqueda exhaustiva solo hasta 18 vértices y considera conflictos, no capacidad ni equidad. Los datos experimentales originales no están disponibles aquí; los resultados de la aplicación no se presentan como reproducción del estudio.

## Archivos

- `server.js`: servidor local Node.js sin dependencias.
- `index.html`, `styles.css`, `app.js`: aplicación y lógica interactiva del navegador.
- Los módulos `.py` conservan una implementación de referencia y pruebas opcionales. Para ejecutarlas: `pip install -r requirements-dev.txt` y `python -m pytest -q`.

## Declaración de uso de Inteligencia Artificial

El código fuente de esta aplicación web interactiva ha sido generado con el apoyo de herramientas de **Inteligencia Artificial**, tomando como base teórica y funcional el estudio de **Malkawi, Al-Haj Hassan y Al-Haj Hassan (2008)** (*"A New Exam Scheduling Algorithm Using Graph Coloring"*).

Todo el desarrollo se ha llevado a cabo bajo **supervisión, validación y criterio humano** por parte del equipo de autores:

* **Fidelidad algorítmica:** Revisión exhaustiva del código generado frente al pseudocódigo y las restricciones descritas en el artículo original (control de aulas simultáneas, descanso intradía $D_1 > 1$ y tope diario de exámenes).
* **Auditoría y corrección:** Identificación y ajuste manual de las discrepancias detectadas entre la teoría planteada en el *paper* y su implementación real, incorporando además el modo variante para los parámetros omitidos en el estudio (como el límite de días libres $x$).
* **Validación experimental:** Pruebas unitarias y verificación manual de los resultados mediante los conjuntos de prueba ($K_4$, $C_5$, $H_8$) y los *benchmarks* de referencia.
