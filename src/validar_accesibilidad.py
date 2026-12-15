"""Validación de accesibilidad de la paleta y del dashboard (respuesta a la retroalimentación IE29).

Uso desde la raíz:  python src/validar_accesibilidad.py

Pruebas automáticas:
  1. Contraste WCAG 2.1 de cada combinación de texto y fondo usada (criterio 1.4.3: 4,5:1 texto normal,
     3:1 texto grande) y de cada color de dato frente al fondo (criterio 1.4.11: 3:1 objetos gráficos).
  2. Distinción de colores con daltonismo: simula protanopía, deuteranopía y tritanopía (Machado,
     Oliveira y Fernandes, 2009, severidad 1,0) y mide la diferencia CIEDE2000 entre los pares que
     deben distinguirse. También mide la diferencia de luminosidad (lectura en escala de grises).
  3. Simulación sobre las capturas reales del dashboard (images/dashboard/pagina_*.png).
  4. Si Playwright está instalado (opcional), captura el explorador interactivo en ancho de celular.

Salidas:
  docs/accesibilidad/contraste_wcag.csv
  docs/accesibilidad/daltonismo_pares.csv
  docs/accesibilidad/validacion_accesibilidad.md   (reporte con resultados y pruebas manuales)
  images/accesibilidad/pagina_N_daltonismo.png      (original + 3 simulaciones por página)
  images/accesibilidad/explorador_movil.png          (solo si Playwright está disponible)
"""
import math
from datetime import date

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

from eft_comun import COLORES, COLORES_EP3, DASHBOARD, DOCS, IMAGES, RAIZ

SALIDA_DOCS = DOCS / 'accesibilidad'
SALIDA_IMG = IMAGES / 'accesibilidad'

# Matrices de Machado et al. (2009), severidad 1,0, sobre RGB lineal.
MATRICES = {
    'Protanopía': np.array([[0.152286, 1.052583, -0.204868],
                            [0.114503, 0.786281, 0.099216],
                            [-0.003882, -0.048116, 1.051998]]),
    'Deuteranopía': np.array([[0.367322, 0.860646, -0.227968],
                              [0.280085, 0.672501, 0.047413],
                              [-0.011820, 0.042940, 0.968881]]),
    'Tritanopía': np.array([[1.255528, -0.076749, -0.178779],
                            [-0.078411, 0.930809, 0.147602],
                            [0.004733, 0.691367, 0.303900]]),
}

# Combinaciones de texto y fondo presentes en el dashboard, la infografía y el explorador.
TEXTOS = [
    ('Texto principal sobre tarjeta blanca', COLORES['texto'], COLORES['fondo'], 'normal'),
    ('Texto principal sobre fondo de página', COLORES['texto'], COLORES['fondo_pagina'], 'normal'),
    ('Notas y advertencias (gris oscuro) sobre blanco', COLORES['referencia'], COLORES['fondo'], 'normal'),
    ('Gris de ejes de Looker (#6B7280) sobre blanco', '#6B7280', COLORES['fondo'], 'normal'),
    ('Etiqueta blanca sobre barra Película', '#FFFFFF', COLORES['Película'], 'normal'),
    ('EP3 · Etiqueta blanca sobre barra Serie (#F59E0B)', '#FFFFFF', COLORES_EP3['Serie'], 'normal'),
    ('Etiqueta blanca sobre barra Serie', '#FFFFFF', COLORES['Serie'], 'normal'),
    ('Etiqueta Serie fuera de la barra', COLORES['Serie'], COLORES['fondo_pagina'], 'normal'),
    ('Etiqueta blanca sobre barra de mercado (verde)', '#FFFFFF', COLORES['mercado'], 'normal'),
    ('Etiqueta blanca sobre alto potencial (violeta)', '#FFFFFF', COLORES['alto_potencial'], 'normal'),
    ('Texto blanco sobre encabezado azul oscuro', '#FFFFFF', COLORES['neutro'], 'grande'),
    ('EP3 · Botón de navegación: blanco sobre #4285F4', '#FFFFFF', COLORES_EP3['boton'], 'normal'),
    ('EFT · Botón de navegación: blanco sobre azul', '#FFFFFF', COLORES['boton'], 'normal'),
]
# Colores de datos frente al fondo blanco (objetos gráficos, WCAG 1.4.11).
OBJETOS = [
    ('Barra o línea Película', COLORES['Película']),
    ('EP3 · Barra o línea Serie (#F59E0B)', COLORES_EP3['Serie']),
    ('EFT · Barra o línea Serie', COLORES['Serie']),
    ('Alto potencial (violeta)', COLORES['alto_potencial']),
    ('Mercado destacado (verde)', COLORES['mercado']),
    ('Países e idiomas (azul oscuro)', COLORES['neutro']),
    ('EP3 · Barras de contexto (#9CA3AF)', COLORES_EP3['contexto']),
    ('EFT · Barras de contexto', COLORES['contexto']),
]
# Pares que la audiencia debe distinguir.
PARES = [
    ('EP3 · Película frente a Serie (#F59E0B)', COLORES['Película'], COLORES_EP3['Serie']),
    ('EFT · Película frente a Serie', COLORES['Película'], COLORES['Serie']),
    ('Alto potencial frente a resto (gris)', COLORES['alto_potencial'], COLORES['contexto']),
    ('Alta nota y baja popularidad (verde azulado) frente a alto potencial', '#0F766E', COLORES['alto_potencial']),
    ('Mercado destacado (verde) frente a resto (gris)', COLORES['mercado'], COLORES['contexto']),
    ('Película frente a países e idiomas (azul oscuro)', COLORES['Película'], COLORES['neutro']),
]


# ---------- color ----------
def hex_a_rgb(h: str) -> np.ndarray:
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255


def a_lineal(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def a_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def luminancia(h: str) -> float:
    r, g, b = a_lineal(hex_a_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(c1: str, c2: str) -> float:
    l1, l2 = sorted([luminancia(c1), luminancia(c2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def simular_rgb(rgb: np.ndarray, matriz: np.ndarray) -> np.ndarray:
    return a_srgb(a_lineal(rgb) @ matriz.T)


def rgb_a_lab(rgb: np.ndarray) -> np.ndarray:
    lin = a_lineal(rgb)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = (m @ lin) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def ciede2000(lab1: np.ndarray, lab2: np.ndarray) -> float:
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    cm = (c1 + c2) / 2
    g = 0.5 * (1 - math.sqrt(cm ** 7 / (cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dl, dc = L2 - L1, c2p - c1p
    dh = 0.0 if c1p * c2p == 0 else (h2p - h1p if abs(h2p - h1p) <= 180 else h2p - h1p - 360 * np.sign(h2p - h1p))
    dH = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    lm, cmp_ = (L1 + L2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        hm = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hm = (h1p + h2p) / 2
    else:
        hm = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(hm - 30)) + 0.24 * math.cos(math.radians(2 * hm))
         + 0.32 * math.cos(math.radians(3 * hm + 6)) - 0.20 * math.cos(math.radians(4 * hm - 63)))
    sl = 1 + 0.015 * (lm - 50) ** 2 / math.sqrt(20 + (lm - 50) ** 2)
    sc = 1 + 0.045 * cmp_
    sh = 1 + 0.015 * cmp_ * t
    rt = (-2 * math.sqrt(cmp_ ** 7 / (cmp_ ** 7 + 25 ** 7))
          * math.sin(math.radians(60 * math.exp(-(((hm - 275) / 25) ** 2)))))
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2 + rt * (dc / sc) * (dH / sh))


def a_hex(rgb: np.ndarray) -> str:
    return '#' + ''.join(f'{int(round(v * 255)):02X}' for v in np.clip(rgb, 0, 1))


# ---------- pruebas ----------
def prueba_contraste() -> pd.DataFrame:
    filas = []
    for nombre, texto, fondo, tam in TEXTOS:
        r = contraste(texto, fondo)
        minimo = 3.0 if tam == 'grande' else 4.5
        filas.append({'elemento': nombre, 'tipo': f'Texto {tam}', 'primer_plano': texto, 'fondo': fondo,
                      'contraste': round(r, 2), 'minimo_wcag': minimo,
                      'resultado': 'Cumple AA' if r >= minimo else 'No cumple'})
    for nombre, color in OBJETOS:
        r = contraste(color, COLORES['fondo'])
        filas.append({'elemento': nombre, 'tipo': 'Objeto gráfico', 'primer_plano': color, 'fondo': COLORES['fondo'],
                      'contraste': round(r, 2), 'minimo_wcag': 3.0,
                      'resultado': 'Cumple' if r >= 3 else 'No cumple: reforzar con borde, etiqueta o color más oscuro'})
    return pd.DataFrame(filas)


def clasificar(de: float) -> str:
    if de >= 20:
        return 'Se distinguen con claridad'
    if de >= 10:
        return 'Distinguibles'
    return 'Riesgo: apoyar con etiqueta, símbolo o trama'


def prueba_daltonismo() -> pd.DataFrame:
    filas = []
    for nombre, c1, c2 in PARES:
        rgb1, rgb2 = hex_a_rgb(c1), hex_a_rgb(c2)
        fila = {'par': nombre, 'color_1': c1, 'color_2': c2,
                'visión_típica_dE': round(ciede2000(rgb_a_lab(rgb1), rgb_a_lab(rgb2)), 1)}
        peor = fila['visión_típica_dE']
        for tipo, m in MATRICES.items():
            s1, s2 = simular_rgb(rgb1, m), simular_rgb(rgb2, m)
            de = ciede2000(rgb_a_lab(s1), rgb_a_lab(s2))
            fila[f'{tipo}_dE'] = round(de, 1)
            peor = min(peor, de)
        l1, l2 = rgb_a_lab(rgb1)[0], rgb_a_lab(rgb2)[0]
        fila['diferencia_luminosidad_L'] = round(abs(l1 - l2), 1)
        fila['peor_caso_dE'] = round(peor, 1)
        fila['resultado'] = clasificar(peor)
        filas.append(fila)
    return pd.DataFrame(filas)


def simular_imagen(img: Image.Image, matriz: np.ndarray) -> Image.Image:
    arr = np.asarray(img.convert('RGB'), dtype=float) / 255
    sim = a_srgb(a_lineal(arr) @ matriz.T)
    return Image.fromarray((sim * 255).round().astype('uint8'))


def fuente(tam: int):
    for nombre in ('arialbd.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf'):
        try:
            return ImageFont.truetype(nombre, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def paneles_daltonismo() -> list:
    generados = []
    for captura in sorted((IMAGES / 'dashboard').glob('pagina_*.png')):
        original = Image.open(captura).convert('RGB')
        ancho = 900
        original = original.resize((ancho, int(original.height * ancho / original.width)))
        vistas = [('Visión típica', original)] + [(n, simular_imagen(original, m)) for n, m in MATRICES.items()]
        alto_titulo = 44
        panel = Image.new('RGB', (ancho * 2 + 30, (original.height + alto_titulo) * 2 + 30), 'white')
        dibujo = ImageDraw.Draw(panel)
        for i, (titulo, vista) in enumerate(vistas):
            x = 10 + (i % 2) * (ancho + 10)
            y = 10 + (i // 2) * (original.height + alto_titulo + 10)
            dibujo.text((x, y + 8), titulo, fill=COLORES['texto'], font=fuente(26))
            panel.paste(vista, (x, y + alto_titulo))
        destino = SALIDA_IMG / f'{captura.stem}_daltonismo.png'
        panel.save(destino, optimize=True)
        generados.append(destino)
    return generados


def captura_movil() -> str:
    html = DASHBOARD / 'interactivo' / 'explorador_streamview.html'
    destino = SALIDA_IMG / 'explorador_movil.png'
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        if destino.exists():
            return ('Se conserva la captura previa (images/accesibilidad/explorador_movil.png, ancho 390 px). Para '
                    'regenerarla: pip install playwright y luego playwright install chromium.')
        return 'Omitida: Playwright no está instalado (opcional: pip install playwright y playwright install chromium).'
    if not html.exists():
        return 'Omitida: primero ejecute src/graficos_interactivos.py.'
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        pagina = navegador.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True)
        pagina.goto(html.as_uri())
        pagina.wait_for_timeout(2500)
        desborde = pagina.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
        pagina.screenshot(path=str(destino), clip={'x': 0, 'y': 0, 'width': 390, 'height': 1700}, full_page=True)
        navegador.close()
    return ('Realizada: ancho 390 px (iPhone 12-14). '
            + ('Hay desplazamiento horizontal: revisar.' if desborde else 'Sin desplazamiento horizontal; gráficos adaptados al ancho.'))


def tabla_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lineas = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    for _, fila in df.iterrows():
        lineas.append('| ' + ' | '.join(str(fila[c]).replace('.', ',') if isinstance(fila[c], float) else str(fila[c])
                                        for c in cols) + ' |')
    return '\n'.join(lineas)


def reporte(contr: pd.DataFrame, dalt: pd.DataFrame, paneles: list, movil: str) -> str:
    eft = contr[~contr.elemento.str.startswith('EP3')]
    eft_fallos = eft[~eft.resultado.str.startswith('Cumple')]
    ep3_fallos = contr[contr.elemento.str.startswith('EP3') & ~contr.resultado.str.startswith('Cumple')]
    riesgo = dalt[dalt.resultado.str.startswith('Riesgo') & ~dalt.par.str.startswith('EP3')]
    imagenes = '\n'.join(f'- `{p.relative_to(RAIZ).as_posix()}`' for p in paneles) or '- (sin capturas en images/dashboard/)'
    return f'''# Validación de accesibilidad

Generado por `src/validar_accesibilidad.py` el {date.today().strftime("%d/%m/%Y")}. Responde a la
retroalimentación del indicador de legibilidad y accesibilidad: se pasa de declarar la limitación de Looker
Studio a medirla y mitigarla.

## 1. Contraste de texto y de objetos gráficos (WCAG 2.1, criterios 1.4.3 y 1.4.11)

{tabla_md(contr)}

**Resultado de la paleta EFT:** {len(eft) - len(eft_fallos)} de {len(eft)} combinaciones cumplen.
{'Pendientes: ' + ', '.join(eft_fallos.elemento) + '.' if len(eft_fallos) else 'Todas cumplen.'}
Fallaban en EP3: {', '.join(ep3_fallos.elemento) if len(ep3_fallos) else 'ninguna'}.

Las filas marcadas **EP3** son la paleta de la entrega anterior; las marcadas **EFT** son la corrección aplicada.

Acciones derivadas (antes → después):
- Serie: `{COLORES_EP3["Serie"]}` → `{COLORES["Serie"]}`. El naranja anterior tenía 2,15:1 frente al blanco (bajo el
  mínimo de 3:1); el nuevo lo supera y conserva la distinción con el azul de Película en los tres tipos de daltonismo.
- Barras de contexto: `{COLORES_EP3["contexto"]}` → `{COLORES["contexto"]}`.
- Botones de navegación: `{COLORES_EP3["boton"]}` → `{COLORES["boton"]}` para que el texto blanco cumpla 4,5:1.
- Las etiquetas sobre barras naranjas van en texto oscuro, nunca blanco.
- Además del color, cada serie lleva etiqueta de valor, leyenda con texto y, en el explorador, símbolo (círculo o
  rombo) y trama diagonal en las barras de series.

## 2. Distinción de colores con daltonismo (simulación Machado et al., 2009; diferencia CIEDE2000)

{tabla_md(dalt)}

Criterio: ΔE00 ≥ 20 se distinguen con claridad; 10 a 20, distinguibles; menor a 10, riesgo de confusión.
`diferencia_luminosidad_L` indica si el par se separa también en escala de grises (impresión en blanco y negro).

**Resultado:** {'ningún par crítico queda en riesgo.' if riesgo.empty else 'pares en riesgo: ' + ', '.join(riesgo.par) + '; se apoyan con etiquetas, símbolos o trama.'}
El par Película/Serie (azul/naranja) se mantiene distinguible en los tres tipos de daltonismo porque difiere en
tono y en luminosidad. Las capturas siguientes corresponden al dashboard de EP3; deben regenerarse con las
capturas del dashboard final de la EFT (ejecutar de nuevo este script).

Simulación sobre las capturas del dashboard (visión típica, protanopía, deuteranopía y tritanopía):

{imagenes}

## 3. Visualización en pantallas pequeñas

- Explorador interactivo (Plotly): {movil}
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
'''


def main():
    SALIDA_DOCS.mkdir(parents=True, exist_ok=True)
    SALIDA_IMG.mkdir(parents=True, exist_ok=True)
    contr = prueba_contraste()
    dalt = prueba_daltonismo()
    contr.to_csv(SALIDA_DOCS / 'contraste_wcag.csv', index=False)
    dalt.to_csv(SALIDA_DOCS / 'daltonismo_pares.csv', index=False)
    paneles = paneles_daltonismo()
    movil = captura_movil()
    (SALIDA_DOCS / 'validacion_accesibilidad.md').write_text(reporte(contr, dalt, paneles, movil), encoding='utf-8')
    print(contr[['elemento', 'contraste', 'resultado']].to_string(index=False))
    print(dalt[['par', 'peor_caso_dE', 'resultado']].to_string(index=False))
    print(f'Paneles de daltonismo: {len(paneles)} · Prueba móvil: {movil}')
    print('Reporte: docs/accesibilidad/validacion_accesibilidad.md')


if __name__ == '__main__':
    main()
