# Acceso al dashboard interactivo

El dashboard funciona en Looker Studio. Su exportación final está en `dashboard_final.pdf`.

Páginas: 1. Visión ejecutiva del catálogo (Gerencia General). 2. Gerencia de Adquisición y Gestión de Contenidos.
3. Decisiones clave para StreamView. 4. Marketing: títulos bien evaluados con poca visibilidad (agregada en la EFT).

**Enlace de dashboard:** https://lookerstudio.google.com/reporting/44cfa945-28b2-4033-842d-2e0fa77d1856

Antes de compartirlo, comprobar en una ventana de incógnito que abre en modo consulta sin iniciar sesión
(Compartir → Cualquier persona con el enlace puede ver).

**Complemento:** `interactivo/explorador_streamview.html` es un explorador en Plotly con los análisis que Looker Studio
no permite (dispersión con cuadrantes y escala logarítmica, texto alternativo y tabla de datos por gráfico). Se abre
con doble clic en cualquier navegador, sin internet. Se regenera con `python src/graficos_interactivos.py`.
