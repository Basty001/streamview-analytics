# Configuración de Looker Studio

Esta guía documenta cómo está construido el dashboard con los CSV corregidos, incluidos los cambios que respondieron
a la retroalimentación docente. Las secciones 1 a 11 describen la versión de EP5/EP6 (3 páginas). **La sección 12
reúne los cambios de la Evaluación Final Transversal (EFT)**, que llevan el dashboard a 4 páginas; donde una
instrucción de la sección 12 contradiga a una anterior, manda la sección 12.

## 1. Actualizar las fuentes

1. En Looker Studio: Recurso, Administrar fuentes de datos agregadas, Editar la fuente `datos_limpios_ep2`.
2. Reemplazar el archivo `content_clean.csv` por la versión nueva (31.991 filas, 39 columnas). No agregar el archivo
   sin quitar el anterior: se duplicarían las filas. Repetir con `financials_ep2` y `content_financials.csv` (3.540 filas, 20 columnas).
3. Revisar que aparezcan los cuatro campos nuevos y que sean numéricos: `es_alta_nota_baja_pop`, `puntaje_prioridad_x10`,
   `ranking_prioridad`, `n_eval_genero_tipo`.
4. Comprobar que el Catálogo total siga en 31.991 antes de seguir.

Fuentes: `datos_limpios_ep2` (content_clean.csv) y `financials_ep2` (content_financials.csv). Llave: `content_id`,
nunca `tmdb_id`.

## 2. Nombres visibles de los campos

Renombrar una sola vez en la fuente de datos (columna Nombre), así todos los gráficos heredan etiquetas legibles y se
evitan nombres técnicos como `release_year` o `Record Count`.

| Campo | Nombre visible |
|---|---|
| content_type | Tipo de contenido |
| title_label | Título |
| genre_main | Género principal |
| country_main | País |
| language | Idioma original |
| release_year | Año de estreno |
| vote_count | Votos |
| ranking_prioridad | N.º |
| Record Count | Cantidad de títulos |

## 3. Tipos de campo

Números: release_year, vote_count, vote_average_x1000, popularity_x1000, es_confiable, es_7_o_mas, es_alto_potencial,
es_alta_nota_baja_pop, puntaje_prioridad_x10, ranking_prioridad, n_eval_genero_tipo, n_genres, n_countries,
popularity_pct_tipo, release_period_years. En finanzas: budget, revenue, profit y roi_x1000000.
Texto: IDs, títulos, categorías, rating_confiable (Sí/No) y banderas financieras (Sí/No). `country_iso2` puede usarse como
código geográfico; excluir ZZ y las producciones sin país único en mapas.

## 4. Campos calculados

| Campo | Fórmula | Formato |
|---|---|---|
| Valoración (fila) | `vote_average_x1000 / 1000` | Número, 2 decimales |
| Popularidad (fila) | `popularity_x1000 / 1000` | Número, 2 decimales |
| Catálogo total | `COUNT_DISTINCT(content_id)` | Número |
| Valoración promedio | `AVG(vote_average_x1000) / 1000` con `es_confiable = 1` | Número, 2 decimales |
| Títulos con nota 7 o más (%) | `SUM(es_7_o_mas) / SUM(es_confiable)` | Porcentaje |
| Popularidad media | `AVG(popularity_x1000) / 1000` | Número, 2 decimales |
| Popularidad mediana | `MEDIAN(popularity_x1000) / 1000` | Número, 2 decimales |
| Títulos evaluables | `SUM(es_confiable)` | Número |
| Alto potencial | `SUM(es_alto_potencial)` | Número |
| Alta valoración y baja popularidad | `SUM(es_alta_nota_baja_pop)` | Número |
| Tasa de alto potencial (evaluables) | `SUM(es_alto_potencial) / SUM(es_confiable)` | Porcentaje |
| Puntaje de prioridad | `puntaje_prioridad_x10 / 10` | Número, 1 decimal |
| Países de producción única | `COUNT_DISTINCT(country_main)` con `tipo_produccion = Un solo país` | Número |
| Ingresos/presupuesto mediano (×) | `MEDIAN(roi_x1000000) / 1000000` (fuente financiera) | Número, 2 decimales |

Los porcentajes no se multiplican por 100. Mostrar sin datos si el denominador es cero. No usar los campos antiguos
`vote_average_x100` ni `roi_x1000`.

Para mostrar el signo ×, crear el campo de texto `Ingresos/presupuesto (×)`:
`CONCAT(CAST(ROUND(MEDIAN(roi_x1000000) / 1000000, 2) AS TEXT), "×")`. Si el separador decimal sale con punto,
dejar el campo numérico y poner "(veces)" en el título de la tarjeta.

## 5. Colores únicos

Una sola asignación en las tres páginas, en la infografía y en el informe. Se establece manualmente en
Estilo, Colores de series, en cada gráfico que separe por tipo.

| Elemento | Color |
|---|---|
| Película | Azul `#2563EB` |
| Serie | Naranja oscuro `#B45309` (EFT; antes `#F59E0B`, ver sección 12.1) |
| Alto potencial (solo para esa métrica) | Violeta `#6D28D9` |
| Gráficos de un solo tipo de dato sin tipo de contenido (países, idiomas) | Azul oscuro `#1E3A8A`, para no confundirlo con Película |

Los gráficos de países e idiomas no separan por tipo; usar un tono distinto al azul de Película evita leerlos como
"solo películas". Mantener la leyenda visible y las etiquetas de valor en las barras para no depender solo del color.

## 6. Encabezados iguales en las tres páginas

Construir el encabezado en la página 1 (etiqueta superior pequeña, título, subtítulo, fila de filtros y Restablecer) y copiarlo a
las páginas 2 y 3 con Copiar y Pegar. Después cambiar solo el texto. Misma fuente, tamaño, color, posición y alineación a la izquierda.

- Página 1: "Visión ejecutiva del catálogo" / "Composición, diversidad y evaluación de los contenidos del extracto, estrenos 2010-2025".
- Página 2: "Gerencia de Adquisición y Gestión de Contenidos" / "Candidatos para revisión, priorizados por tipo, género y año de estreno".
- Página 3: "Decisiones clave para StreamView" / "Decisiones de adquisición basadas en las páginas 1 y 2".

## 7. Página 1: Gerencia General

Tarjetas (ancho suficiente para que el título no se corte; máximo 28 caracteres por título):

| Título de la tarjeta | Métrica |
|---|---|
| Catálogo total | Catálogo total |
| Valoración promedio (≥50 votos) | Valoración promedio |
| Títulos con nota ≥7 (%) | Títulos con nota 7 o más (%) |
| Popularidad media | Popularidad media |
| Potencial de adquisición | Alto potencial |
| Países de producción | Países de producción única |

Valores de control por tipo, para verificar las tarjetas al filtrar por Película o Serie:

| Tipo | Títulos | Evaluables | Valoración | Pop. media | Pop. mediana | Tasa alto potencial |
|---|---:|---:|---:|---:|---:|---:|
| Película | 16.000 | 12.185 | 6,39 | 20,38 | 10,91 | 30,4% |
| Serie | 15.991 | 3.212 | 7,52 | 64,88 | 36,20 | 29,7% |
| Total | 31.991 | 15.397 | 6,63 | 42,63 | 22,07 | 30,3% |

Nota bajo las tarjetas: "Valoración: 15.397 títulos con ≥50 votos · Popularidad: 31.991".

Gráficos:

- **Géneros que predominan:** barras apiladas horizontales, dimensión `Género principal`, desglose `Tipo de contenido`, orden descendente.
  Película azul y Serie naranja.
- **Dónde se concentra la producción:** barras horizontales, dimensión `País`, filtro `tipo_produccion = Un solo país`, 10 barras.
  Desactivar las líneas de cuadrícula del eje (el valor ya está en la etiqueta de cada barra), o activar el eje X con valores. No dejar cuadrícula sin eje.
- **Top 5 idiomas originales:** reemplazar el treemap por barras horizontales con 5 barras, dimensión `Idioma original`,
  métrica Cantidad de títulos, etiquetas de valor. Las barras eliminan la celda "Todo" del treemap, no recortan nombres
  como "Spanish" y permiten comparar longitudes con exactitud. Si se mantiene el treemap, limitar a 5 segmentos
  y ampliar el gráfico hasta que ninguna etiqueta se corte.
- **Valoración promedio por año de estreno:** líneas con `Año de estreno` ascendente, desglose por tipo, filtro `es_confiable = 1`,
  eje Y de 5 a 8 con el título "Valoración (0 a 10)". Película azul y Serie naranja.

## 8. Página 2: Gerencia de Adquisición y Gestión de Contenidos

Tarjetas:

| Título de la tarjeta | Métrica |
|---|---|
| Títulos evaluables | Títulos evaluables |
| Potencial de adquisición | Alto potencial |
| Popularidad mediana | Popularidad mediana |
| Alto potencial entre evaluables | Tasa de alto potencial (evaluables) |
| Ingresos ÷ costo (×) | Ingresos/presupuesto (×); solo películas |

La cantidad de títulos de alta valoración y baja popularidad (3.411) se muestra en el título de su tabla.

Gráficos:

- **Tasa de alto potencial por género:** barras horizontales agrupadas, dimensión `Género principal`, desglose `Tipo de contenido`,
  métrica Tasa de alto potencial (evaluables), filtro del gráfico `n_eval_genero_tipo >= 50`, orden descendente. Mostrar el valor en la etiqueta.
  Mantener, junto a este gráfico o debajo, la cantidad de candidatos por género. El texto del gráfico debe decir: "La tasa usa como
  denominador los títulos con 50 votos del mismo tipo y género; solo géneros con ≥50 evaluables en películas y en series."
  Valores de control: Animation 61,3% en películas (528 de 861) y 35,6% en series. Soap (49 evaluables) y Family (46) en series quedan excluidos.
- **Títulos para explorar (candidatos de alto potencial):** tabla con filtro `es_alto_potencial = 1`, orden ascendente por
  `N.º` (`ranking_prioridad`). Columnas: N.º, Título, Tipo de contenido, Género principal, País, Año de estreno, Valoración (promedio),
  Popularidad (promedio), Votos (máximo), Puntaje de prioridad. Esta tabla incluye películas y series porque el puntaje usa
  percentiles dentro de cada tipo. Valores de control: 1. Interstellar (2014), 2. Flow (2024), 3. The Wild Robot (2024), 4. Henry Danger: The Movie (2025),
  5. Rick and Morty (2013, serie). Ampliar la columna Título y mostrar 10 filas con paginación.
  Texto bajo la tabla: "Orden de revisión según el promedio de los percentiles de valoración y popularidad dentro de su tipo. No es una recomendación de compra."
- **Alta valoración y baja popularidad (3.411 títulos):** segunda tabla, o una pestaña, con filtro `es_alta_nota_baja_pop = 1`,
  mismas columnas (el N.º queda vacío) y orden descendente por Votos. Ordenar por Valoración subiría títulos con apenas 50 votos. Valores de control: 3.411 en total, 2.758 películas y 653 series.
- **Popularidad mediana por año de estreno:** líneas con `Año de estreno` (título del eje "Año de estreno"), desglose por tipo, sin filtro de votos.
  Película azul y Serie naranja, igual que la página 1.

## 8b. Página 3: Decisiones clave para StreamView

Pregunta: "¿Qué decisiones de adquisición respalda la evidencia del catálogo?". Cuatro bloques, cada uno con pregunta, decisión,
motivo y gráfico:

1. **¿Qué géneros priorizar? → Animation en películas primero.** Tasa de alto potencial por género (mismo filtro `n_eval_genero_tipo >= 50`).
2. **¿Películas o series? → Sumar series consolidadas (≥50 votos).** Tres barras pequeñas por tipo, cada una con su escala:
   Valoración promedio (6,39 / 7,52), Popularidad mediana (10,91 / 36,2) y % con ≥50 votos (76,16% / 20,09%).
   Campo calculado `% con ≥50 votos` = `SUM(es_confiable) / COUNT(content_id)`, tipo Numérico → Porcentaje.
3. **¿Seguir concentrados en EE. UU.? → Explorar catálogos de Japón y Corea del Sur.** Tasa de alto potencial por país con línea de
   referencia en el promedio 30,3% (Japón 45,83%, Corea del Sur 45,11%, EE. UU. 31,34%).
4. **¿Solo estrenos recientes? → Revisar también series de 2016 a 2019.** Popularidad mediana por año de estreno
   (series 2016-2019: 44,5; 2020-2024: 33,0).

Pie de página: "Siguiente paso: el análisis reduce el catálogo de 31.991 a 4.662 títulos de alto potencial para revisar. Además, 3.411
tienen buena nota pero poca visibilidad (oportunidad de promoción). Estas decisiones deben cruzarse con el costo de licencia."
Botón de navegación "← Visión ejecutiva".

## 9. Interacción

Filtros por `Tipo de contenido`, `Género principal`, `País`, `Idioma original` y `Año de estreno`, más Restablecer, en las tres páginas.
Los umbrales de alto potencial y de baja popularidad no cambian al filtrar.

Pruebas obligatorias en modo consulta antes de exportar:

1. Filtrar por Serie: la tarjeta financiera debe quedar sin datos. Si mantiene 1,70, no recibe el filtro entre fuentes; revisar los IDs internos de los campos.
2. Combinar tipo, género y año; las tarjetas y la tabla deben cambiar de forma coherente.
3. Presionar Restablecer: debe volver a 31.991 títulos y 15.397 evaluables.
4. Cambiar de página con la navegación y comprobar que los filtros se mantienen.
5. Hacer clic en una barra de género y comprobar el filtrado cruzado.

No afirmar una prueba funcional solo a partir de la exportación PDF.

## 10. Accesibilidad y legibilidad

- Tamaño mínimo de texto de 12 pt en ejes y etiquetas. Títulos de gráficos de 14 pt o más.
- La pareja azul y naranja se distingue también con daltonismo; además cada serie lleva leyenda y, en barras, etiqueta de valor.
- Contraste de texto oscuro sobre fondo claro; no usar texto gris claro sobre fondo de página.
- Cada gráfico lleva un título que dice qué muestra y un subtítulo o nota con el universo (todos los títulos o evaluables).
- Los títulos de las tarjetas no se cortan: si un título excede el ancho, acortarlo o ensanchar la tarjeta.

## 11. Exportación y mantenimiento

1. Exportar el reporte a PDF (las tres páginas) y reemplazar `dashboard/dashboard_final.pdf`.
2. Reemplazar las capturas `images/dashboard/pagina_1.png`, `pagina_2.png` y `pagina_3.png`.
3. Comprobar que el enlace de [enlace_dashboard.md](enlace_dashboard.md) abre en modo consulta.
4. Las capturas del informe y del resumen ejecutivo deben salir de la misma versión.

## 12. Cambios de la Evaluación Final Transversal (EFT)

Responden a la retroalimentación de EP5: dar protagonismo a los hallazgos prioritarios y una síntesis visual
directa de las recomendaciones (comunicación de hallazgos); bajar la densidad de la página de adquisición y
agrandar los textos (diseño visual); y demostrar la accesibilidad en vez de solo declararla (legibilidad y
accesibilidad). Las cifras de control salen de `python src/ejecutar_eft.py`.

### 12.1 Paleta corregida (en todas las páginas)

`src/validar_accesibilidad.py` midió el contraste de la paleta de EP3 (resultados en
`docs/accesibilidad/validacion_accesibilidad.md`):

| Elemento | EP3 | EFT | Motivo |
|---|---|---|---|
| Serie (barras, líneas, leyendas) | `#F59E0B` | `#B45309` | 2,15:1 frente al blanco, bajo el mínimo de 3:1 de objetos gráficos; el nuevo tiene 5,02:1 |
| Barras de contexto (gris) | `#9CA3AF` | `#6B7280` | 2,54:1 → 4,83:1 |
| Botones de navegación (texto blanco) | `#4285F4` | `#1D4ED8` | 3,56:1 → 6,70:1 (texto normal exige 4,5:1) |
| Etiquetas de valor sobre barras naranjas | blanco (2,15:1) | blanco (5,02:1) | con el naranja oscuro el blanco cumple el mínimo de 4,5:1; se mantiene una sola regla de etiquetas blancas |

Cambiar el color en Estilo, Colores de series, en **cada** gráfico que separe por tipo (páginas 1, 2, 3 y 4).
Película (`#2563EB`), alto potencial (`#6D28D9`), verde de mercados (`#047857`) y azul oscuro (`#1E3A8A`) no cambian.

### 12.2 Legibilidad en todo el reporte

- Ejes, etiquetas de datos, leyendas y **tablas: 12 pt como mínimo**. Títulos de gráfico 14 pt en negrita. Cifras de KPI 28 pt o más.
- Texto secundario en `#374151`, nunca en el gris claro por defecto.
- Etiquetas de valor activas en todas las barras, para que el color no sea la única señal.
- **Cuadro "Lectura:" bajo cada gráfico** (cuadro de texto de 12 pt, fondo `#EEF2FF`). Es texto real, que leen
  los lectores de pantalla, y compensa que Looker no permita texto alternativo en los gráficos. Textos:

| Página | Gráfico | Texto del cuadro |
|---|---|---|
| 1 | Géneros que predominan | Lectura: Drama lidera en cantidad (8.667 títulos), pero tener más títulos no significa más oportunidades: ver página 2. |
| 1 | Dónde se concentra la producción | Lectura: EE. UU. reúne 7.760 producciones de un solo país, el triple que Japón (2.585), el segundo. |
| 1 | Top 5 idiomas | Lectura: el inglés es el idioma original de 13.969 títulos (43,7%); los cinco primeros suman 73,4%. |
| 1 | Valoración por año | Lectura: las series evaluables tienen mejor nota que las películas en todos los años (7,52 frente a 6,39). |
| 2 | Tasa de alto potencial por género | Lectura: el 61,3% de las películas animadas evaluables es de alto potencial, el doble del promedio (30,3%). |
| 2 | Popularidad mediana por año | Lectura: las series de 2016-2019 tienen más popularidad mediana (44,5) que las de 2020-2024 (33,0). 2025 está incompleto. |
| 2 | Títulos para explorar | Lectura: orden de revisión según los percentiles de nota y popularidad dentro de su tipo; no es una recomendación de compra. |
| 4 | Títulos por género | Lectura: Drama, Comedy y Animation concentran los títulos bien evaluados con poca visibilidad. |

### 12.3 Página 2, Gerencia de Adquisición: menos densidad

1. **Sacar la tabla "Alta valoración y baja popularidad"** de esta página: pasa a la nueva página 4 (12.5).
2. La tabla "Títulos para explorar" ocupa la columna derecha completa, con **10 filas** y paginación, y solo 7
   columnas: N.º, Título, Tipo, Género, País, Valoración y Popularidad. Votos y Puntaje quedan en la descripción
   emergente.
3. Formato de la tabla: en Estilo, columnas Valoración y Popularidad → **Mostrar como barra** (barra dentro de la celda,
   color `#6D28D9`). Así los mejores candidatos se ven sin leer cada cifra (retroalimentación: "algunas tablas requieren
   una lectura más detallada").
4. Encabezado de la tabla con fondo `#1E3A8A` y texto blanco; filas alternas `#F3F6FB`.

### 12.4 Página 3, Decisiones clave: síntesis visual arriba

Agregar una **franja de cuatro tarjetas** inmediatamente bajo el título, antes de los cuatro gráficos de respaldo. Cada tarjeta
es un cuadro de resultados de `content_clean.csv` con **filtro propio del gráfico**, para que la cifra se recalcule si se
actualizan los datos. Valores en `data/decisiones_clave.csv`:

| N.º | Título de la tarjeta (14 pt, negrita) | Métrica y filtro del cuadro | Valor | Texto bajo la cifra (12 pt) |
|---|---|---|---:|---|
| 1 | Animation en películas | Tasa de alto potencial (evaluables); filtro `content_type = Película` y `genre_main = Animation` | 61,3% | Doble del promedio (30,3%) · 528 títulos a revisar |
| 2 | Series consolidadas | Valoración promedio; filtro `content_type = Serie` | 7,52 | Películas 6,39 · solo 20% con ≥50 votos · 953 candidatas |
| 3 | Japón y Corea del Sur | Tasa de alto potencial (evaluables); filtro `country_main = Japan` (y segunda cifra para South Korea) | 45,8% / 45,1% | Promedio 30,3% · 711 títulos a revisar |
| 4 | Series 2016-2019 | Popularidad mediana; filtro `content_type = Serie` y `release_year` entre 2016 y 2019 | 44,5 | 2020-2024: 33,0 · 290 candidatas |

- Cifra en 32 pt, color `#6D28D9` (o `#B45309` en la tarjeta 2) y borde izquierdo de 4 px del mismo color.
- La frase de decisión (ejemplo: "→ Revisar primero Animation en películas") va en la tarjeta, no repetida en el bloque de abajo:
  en los bloques inferiores dejar solo el título del gráfico y su "Por qué" de una línea.
- En el bloque 2 (tres barras pequeñas), agrandar las etiquetas a 12 pt y borrar los textos laterales repetidos;
  el valor ya está en la barra.

### 12.5 Página 4 nueva: Marketing, títulos para promocionar

El caso semestral espera un dashboard para Marketing (sección 25). Esta página reutiliza `content_clean.csv` y recibe
la tabla que sale de la página 2.

- Encabezado copiado de la página 2. Título: "Marketing: títulos bien evaluados con poca visibilidad". Pregunta:
  "¿Qué contenidos deberían destacarse en campañas promocionales?".
- Filtro de página: `es_alta_nota_baja_pop = 1`. Los cinco filtros comunes y Restablecer, iguales que en las otras páginas.
- Tarjetas: **Títulos para promocionar** (Cantidad de títulos) = 3.411; **Películas / Series** = 2.758 / 653;
  **Valoración promedio** = 7,18; **Popularidad mediana** = 9,08 (frente a 22,07 del catálogo).
- Gráfico: barras horizontales apiladas, cantidad de títulos por `Género principal` y `Tipo de contenido`, top 8.
  Control: Drama 1.111, Comedy 508, Animation 405, Documentary 366.
- Tabla: Título, Tipo, Género, País, Año, Valoración (barra), Popularidad y Votos; orden descendente por Votos (10 filas).
  Control: 1. Fast & Furious 6 (2013), 2. The Wolverine (2013), 3. Fast Five (2011).
- Nota al pie: "Nota igual o superior a la mediana de su tipo y popularidad inferior a ella, entre títulos con 50 votos o más.
  Candidatos a campañas, ubicación destacada o recomendación; no implica que vayan a aumentar las reproducciones."
- Navegación: agregar el botón "Marketing" en las páginas 1, 2 y 3, y en la página 4 los botones "Visión ejecutiva" y "Decisiones clave".

### 12.6 Prueba de filtros e interacciones (obligatoria antes de exportar y antes de la defensa)

`dashboard/pruebas_filtros.csv` trae los valores esperados de los KPIs para 11 combinaciones de filtros. En modo
consulta, aplicar cada combinación en las páginas 1, 2 y 4 y anotar si coincide:

| Escenario | Títulos | Evaluables | Valoración | Alto potencial | Tasa | Ingresos ÷ costo |
|---|---:|---:|---:|---:|---:|---:|
| Sin filtros (Restablecer) | 31.991 | 15.397 | 6,63 | 4.662 | 30,3% | 1,70 |
| Tipo = Serie | 15.991 | 3.212 | 7,52 | 953 | 29,7% | Sin datos |
| Película + Animation | 1.117 | 861 | 7,02 | 528 | 61,3% | 1,70 |
| Película + Animation + 2020-2025 | 500 | 344 | 7,16 | 258 | 75,0% | 1,15 |
| País = Japan | 2.585 | 1.008 | 7,48 | 462 | 45,8% | 1,70 |

(La tabla completa está en el CSV. La tarjeta financiera solo recibe los filtros de tipo y año.)

Además: (1) clic en una barra de género filtra el resto de la página; (2) Restablecer vuelve a 31.991; (3) los
botones llevan a la página correcta en las cuatro páginas; (4) los filtros se mantienen al cambiar de página.
Grabar un video corto (1 a 2 minutos) de esta prueba como respaldo para la defensa, por si falla la conexión.

### 12.7 Exportación EFT

1. Exportar las **4 páginas** a `dashboard/dashboard_final.pdf` y guardar `dashboard_ep3.pdf` con la versión anterior, como registro.
2. Reemplazar las capturas `images/dashboard/pagina_1.png` a `pagina_4.png`.
3. Ejecutar `python src/validar_accesibilidad.py` para regenerar las simulaciones de daltonismo con las capturas nuevas.
4. Probar el enlace en un celular y completar la tabla de pruebas manuales de `docs/accesibilidad/validacion_accesibilidad.md`.
