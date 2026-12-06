# Imágenes del proyecto

`eda/eda_01.png` a `eda/eda_13.png` contienen, en orden, las figuras del único notebook.
Se exportan automáticamente al ejecutar el notebook o `src/ejecutar_eda.py`.

1. Calidad de datos: porcentaje de nulos.
2. Registros por año y patrón del extracto.
3. Composición por tipo y cobertura del criterio de 50 votos.
4. Volumen por género principal y comparación con todas las asociaciones.
5. Popularidad media y mediana por género principal.
6. Países participantes, producción de país único e idiomas originales.
7. Distribuciones de valoración, popularidad y votos.
8. Dispersión de valoración y popularidad con umbrales por tipo.
9. Valoración por tipo y cobertura de cuadrantes.
10. Proporción de alto potencial por género y tipo.
11. Directores y reparto con más títulos asociados.
12. Valoración y popularidad por año de estreno.
13. Presupuesto, ingresos y distribución del ratio financiero.


`dashboard/pagina_N.png` son las capturas de las páginas del dashboard final (Visión ejecutiva, Gerencia de
Adquisición, Decisiones clave y, desde la EFT, Marketing), exportadas desde `dashboard/dashboard_final.pdf`.

Productos de la EFT, generados por `src/ejecutar_eft.py`:

- `infografia/infografia_streamview_eft.png` y `.pdf`: infografía ejecutiva en A4, desde `data/decisiones_clave.csv`.
- `accesibilidad/pagina_N_daltonismo.png`: cada captura del dashboard en visión típica, protanopía, deuteranopía y
  tritanopía (simulación de Machado et al., 2009). Se regeneran al reemplazar las capturas del dashboard.
- `accesibilidad/explorador_movil.png`: explorador interactivo en un ancho de celular (390 px).
