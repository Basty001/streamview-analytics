# Validación de accesibilidad

Generado por `src/validar_accesibilidad.py` el 06/12/2026. Responde a la
retroalimentación del indicador de legibilidad y accesibilidad: se pasa de declarar la limitación de Looker
Studio a medirla y mitigarla.

## 1. Contraste de texto y de objetos gráficos (WCAG 2.1, criterios 1.4.3 y 1.4.11)

| elemento | tipo | primer_plano | fondo | contraste | minimo_wcag | resultado |
|---|---|---|---|---|---|---|
| Texto principal sobre tarjeta blanca | Texto normal | #111827 | #FFFFFF | 17,74 | 4,5 | Cumple AA |
| Texto principal sobre fondo de página | Texto normal | #111827 | #F3F6FB | 16,38 | 4,5 | Cumple AA |
| Notas y advertencias (gris oscuro) sobre blanco | Texto normal | #374151 | #FFFFFF | 10,31 | 4,5 | Cumple AA |
| Gris de ejes de Looker (#6B7280) sobre blanco | Texto normal | #6B7280 | #FFFFFF | 4,83 | 4,5 | Cumple AA |
| Etiqueta blanca sobre barra Película | Texto normal | #FFFFFF | #2563EB | 5,17 | 4,5 | Cumple AA |
| EP3 · Etiqueta blanca sobre barra Serie (#F59E0B) | Texto normal | #FFFFFF | #F59E0B | 2,15 | 4,5 | No cumple |
| Etiqueta oscura sobre barra Serie | Texto normal | #111827 | #D97706 | 5,57 | 4,5 | Cumple AA |
| Etiqueta blanca sobre barra de mercado (verde) | Texto normal | #FFFFFF | #047857 | 5,48 | 4,5 | Cumple AA |
| Etiqueta blanca sobre alto potencial (violeta) | Texto normal | #FFFFFF | #6D28D9 | 7,1 | 4,5 | Cumple AA |
| Texto blanco sobre encabezado azul oscuro | Texto grande | #FFFFFF | #1E3A8A | 10,36 | 3,0 | Cumple AA |
| EP3 · Botón de navegación: blanco sobre #4285F4 | Texto normal | #FFFFFF | #4285F4 | 3,56 | 4,5 | No cumple |
| EFT · Botón de navegación: blanco sobre azul | Texto normal | #FFFFFF | #1D4ED8 | 6,7 | 4,5 | Cumple AA |
| Barra o línea Película | Objeto gráfico | #2563EB | #FFFFFF | 5,17 | 3,0 | Cumple |
| EP3 · Barra o línea Serie (#F59E0B) | Objeto gráfico | #F59E0B | #FFFFFF | 2,15 | 3,0 | No cumple: reforzar con borde, etiqueta o color más oscuro |
| EFT · Barra o línea Serie | Objeto gráfico | #D97706 | #FFFFFF | 3,19 | 3,0 | Cumple |
| Alto potencial (violeta) | Objeto gráfico | #6D28D9 | #FFFFFF | 7,1 | 3,0 | Cumple |
| Mercado destacado (verde) | Objeto gráfico | #047857 | #FFFFFF | 5,48 | 3,0 | Cumple |
| Países e idiomas (azul oscuro) | Objeto gráfico | #1E3A8A | #FFFFFF | 10,36 | 3,0 | Cumple |
| EP3 · Barras de contexto (#9CA3AF) | Objeto gráfico | #9CA3AF | #FFFFFF | 2,54 | 3,0 | No cumple: reforzar con borde, etiqueta o color más oscuro |
| EFT · Barras de contexto | Objeto gráfico | #6B7280 | #FFFFFF | 4,83 | 3,0 | Cumple |

**Resultado de la paleta EFT:** 16 de 16 combinaciones cumplen.
Todas cumplen.
Fallaban en EP3: EP3 · Etiqueta blanca sobre barra Serie (#F59E0B), EP3 · Botón de navegación: blanco sobre #4285F4, EP3 · Barra o línea Serie (#F59E0B), EP3 · Barras de contexto (#9CA3AF).

Las filas marcadas **EP3** son la paleta de la entrega anterior; las marcadas **EFT** son la corrección aplicada.

Acciones derivadas (antes → después):
- Serie: `#F59E0B` → `#D97706`. El naranja anterior tenía 2,15:1 frente al blanco (bajo el
  mínimo de 3:1); el nuevo lo supera y conserva la distinción con el azul de Película en los tres tipos de daltonismo.
- Barras de contexto: `#9CA3AF` → `#6B7280`.
- Botones de navegación: `#4285F4` → `#1D4ED8` para que el texto blanco cumpla 4,5:1.
- Las etiquetas sobre barras naranjas van en texto oscuro, nunca blanco.
- Además del color, cada serie lleva etiqueta de valor, leyenda con texto y, en el explorador, símbolo (círculo o
  rombo) y trama diagonal en las barras de series.

## 2. Distinción de colores con daltonismo (simulación Machado et al., 2009; diferencia CIEDE2000)

| par | color_1 | color_2 | visión_típica_dE | Protanopía_dE | Deuteranopía_dE | Tritanopía_dE | diferencia_luminosidad_L | peor_caso_dE | resultado |
|---|---|---|---|---|---|---|---|---|---|
| EP3 · Película frente a Serie (#F59E0B) | #2563EB | #F59E0B | 63,6 | 65,3 | 72,2 | 58,8 | 26,1 | 58,8 | Se distinguen con claridad |
| EFT · Película frente a Serie | #2563EB | #D97706 | 56,4 | 61,2 | 67,6 | 60,5 | 13,8 | 56,4 | Se distinguen con claridad |
| Alto potencial frente a resto (gris) | #6D28D9 | #6B7280 | 23,1 | 21,0 | 21,0 | 17,4 | 10,5 | 17,4 | Distinguibles |
| Alta nota y baja popularidad (verde azulado) frente a alto potencial | #0F766E | #6D28D9 | 38,8 | 29,6 | 22,0 | 24,7 | 7,1 | 22,0 | Se distinguen con claridad |
| Mercado destacado (verde) frente a resto (gris) | #047857 | #6B7280 | 26,3 | 19,6 | 15,2 | 16,9 | 3,5 | 15,2 | Distinguibles |
| Película frente a países e idiomas (azul oscuro) | #2563EB | #1E3A8A | 17,5 | 19,6 | 17,1 | 19,4 | 18,9 | 17,1 | Distinguibles |

Criterio: ΔE00 ≥ 20 se distinguen con claridad; 10 a 20, distinguibles; menor a 10, riesgo de confusión.
`diferencia_luminosidad_L` indica si el par se separa también en escala de grises (impresión en blanco y negro).

**Resultado:** ningún par crítico queda en riesgo.
El par Película/Serie (azul/naranja) se mantiene distinguible en los tres tipos de daltonismo porque difiere en
tono y en luminosidad. Las capturas siguientes corresponden al dashboard de EP3; deben regenerarse con las
capturas del dashboard final de la EFT (ejecutar de nuevo este script).

Simulación sobre las capturas del dashboard (visión típica, protanopía, deuteranopía y tritanopía):

- `images/accesibilidad/pagina_1_daltonismo.png`
- `images/accesibilidad/pagina_2_daltonismo.png`
- `images/accesibilidad/pagina_3_daltonismo.png`

## 3. Visualización en pantallas pequeñas

- Explorador interactivo (Plotly): Se conserva la captura previa (images/accesibilidad/explorador_movil.png, ancho 390 px). Para regenerarla: pip install playwright y luego playwright install chromium.
- Dashboard de Looker Studio: prueba manual en celular, registrada en la tabla de la sección 4.

## 4. Pruebas manuales (completar antes de la defensa)

| Prueba | Cómo se realiza | Resultado esperado | Resultado obtenido |
|---|---|---|---|
| Lectura en celular | Abrir el enlace de Looker en un teléfono, modo consulta, en vertical y horizontal | Tarjetas y títulos legibles sin zoom; filtros accesibles | |
| Navegación con teclado | Recorrer el explorador con Tab y Enter | Foco visible en enlaces y en "Ver los datos del gráfico" | |
| Lector de pantalla | NVDA (Windows) o VoiceOver sobre el explorador | Lee el título, la descripción (`aria-label`) y la tabla de datos | |
| Zoom al 200% | Ctrl + en el navegador | Sin texto cortado ni superpuesto | |
| Impresión en escala de grises | Exportar el PDF del dashboard en blanco y negro | Película y Serie se distinguen por etiqueta y tono | |
| Tamaño de texto en Looker | Revisar ejes, etiquetas y tablas | Mínimo 12 pt; títulos de gráfico 14 pt o más | |

## 5. Mitigación de la falta de texto alternativo en Looker Studio

1. Cada gráfico del dashboard lleva debajo un cuadro de texto "Lectura: …" con el hallazgo en una frase (texto
   real, legible por lectores de pantalla), además del título-hallazgo.
2. El explorador interactivo (`dashboard/interactivo/explorador_streamview.html`) ofrece para cada gráfico una
   descripción (`aria-label`), un texto de lectura y una tabla de datos equivalente.
3. El informe ejecutivo incluye texto alternativo en todas las figuras.
4. El color nunca es la única señal: etiquetas de valor, leyendas con texto, símbolos (círculo/rombo) y trama.
