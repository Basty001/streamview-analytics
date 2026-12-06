"""Infografía ejecutiva de la EFT, generada desde los datos (no se edita a mano).

Uso desde la raíz:  python src/generar_infografia.py
Requiere:           data/decisiones_clave.csv (python src/preparar_eft.py)
Salidas:            images/infografia/infografia_streamview_eft.png y .pdf (tamaño A4 vertical)
"""
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from eft_comun import (COLORES, DATA, IMAGES, PERIODO, cargar_catalogo, fmt_num,  # noqa: E402
                       fmt_pct, tasa)

SALIDA = IMAGES / 'infografia'
ANCHO, ALTO = 8.27, 11.69  # A4 en pulgadas
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False})


def tarjeta(fig, x, y, w, h, color='#FFFFFF', borde='#D1D5DB'):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.004,rounding_size=0.012',
                                      transform=fig.transFigure, facecolor=color, edgecolor=borde, linewidth=1,
                                      zorder=-1))


def texto(fig, x, y, s, **kw):
    kw.setdefault('color', COLORES['texto'])
    fig.text(x, y, s, transform=fig.transFigure, **kw)


def barras_simples(ax, etiquetas, valores, colores, sufijo='%', ref=None, ref_texto=None, xmax=None):
    pos = range(len(valores))[::-1]
    ax.barh(list(pos), valores, color=colores, height=0.62)
    for p, v in zip(pos, valores):
        ax.text(v + (xmax or max(valores)) * 0.02, p, f'{fmt_num(v, 1)}{sufijo}', va='center', fontsize=9.5,
                fontweight='bold', color=COLORES['texto'])
    ax.set_yticks(list(pos), etiquetas, fontsize=9.5)
    ax.set_xlim(0, xmax or max(valores) * 1.3)
    ax.tick_params(axis='x', labelsize=8, colors=COLORES['referencia'])
    ax.tick_params(axis='y', length=0)
    if ref is not None:
        ax.axvline(ref, color=COLORES['referencia'], ls='--', lw=1.2)
        ax.text(ref, len(valores) - 0.35, ref_texto, fontsize=8.5, color=COLORES['referencia'], ha='center')
    ax.spines['left'].set_visible(False)


def main():
    df = cargar_catalogo()
    dec = pd.read_csv(DATA / 'decisiones_clave.csv').set_index('orden')
    n, n_eval = len(df), int(df.es_confiable.sum())
    alto, baja_vis = int(df.es_alto_potencial.sum()), int(df.es_alta_nota_baja_pop.sum())
    promedio = tasa(alto, n_eval)
    pel, ser = df[df.content_type == 'Película'], df[df.content_type == 'Serie']

    fig = plt.figure(figsize=(ANCHO, ALTO), dpi=150, facecolor=COLORES['fondo_pagina'])

    # Encabezado
    fig.patches.append(plt.Rectangle((0, 0.885), 1, 0.115, transform=fig.transFigure, color=COLORES['neutro']))
    texto(fig, 0.05, 0.968, 'STREAMVIEW ANALYTICS · EVALUACIÓN FINAL TRANSVERSAL', color='#C7D2FE', fontsize=9,
          fontweight='bold')
    texto(fig, 0.05, 0.932, 'Qué contenidos conviene revisar primero', color='white', fontsize=21, fontweight='bold')
    texto(fig, 0.05, 0.903, f'Gerencia de Adquisición y Gestión de Contenidos · Gerencia General · {PERIODO} · vista sin filtros',
          color='white', fontsize=9.5)

    # Embudo: del catálogo a la lista de revisión
    texto(fig, 0.05, 0.855, 'De todo el catálogo a una lista de revisión', fontsize=13, fontweight='bold')
    pasos = [
        (n, 'títulos integrados', f'{fmt_num(len(pel))} películas + {fmt_num(len(ser))} series', COLORES['neutro']),
        (n_eval, 'evaluables (50 votos o más)', f'{fmt_pct(100 * n_eval / n)} del catálogo', '#3B5BDB'),
        (alto, 'de alto potencial', f'{fmt_pct(promedio)} de los evaluables · {fmt_pct(100 * alto / n)} del catálogo',
         COLORES['alto_potencial']),
        (int(dec.loc[1, 'titulos_a_revisar']), 'películas de Animation para empezar', 'decisión 1', '#4C1D95'),
    ]
    y = 0.815
    for valor, etiqueta, detalle, color in pasos:
        ancho = 0.9 * max(valor / n, 0.08)
        fig.patches.append(FancyBboxPatch((0.05, y), ancho, 0.03, boxstyle='round,pad=0,rounding_size=0.006',
                                          transform=fig.transFigure, color=color))
        texto(fig, 0.06, y + 0.009, fmt_num(valor), color='white', fontsize=12, fontweight='bold')
        tx = 0.05 + ancho + 0.015 if ancho < 0.5 else 0.2
        col = COLORES['texto'] if ancho < 0.5 else 'white'
        texto(fig, tx, y + 0.016, etiqueta, fontsize=10, fontweight='bold', color=col)
        texto(fig, tx, y + 0.003, detalle, fontsize=8.5, color=col if ancho >= 0.5 else COLORES['referencia'])
        y -= 0.041

    # Cuatro decisiones (2 x 2)
    texto(fig, 0.05, 0.635, 'Cuatro decisiones que respalda la evidencia', fontsize=13, fontweight='bold')
    cajas = [(0.05, 0.345), (0.52, 0.345), (0.05, 0.065), (0.52, 0.065)]
    w, h = 0.43, 0.27
    for (x, y0), orden in zip(cajas, [1, 2, 3, 4]):
        d = dec.loc[orden]
        tarjeta(fig, x, y0, w, h)
        texto(fig, x + 0.015, y0 + h - 0.028, f'{orden}. {d.pregunta}', fontsize=9, color=COLORES['referencia'],
              fontweight='bold')
        texto(fig, x + 0.015, y0 + h - 0.052, d.decision.replace(' (50 votos o más)', ' (≥50 votos)'),
              fontsize=10, fontweight='bold')
        texto(fig, x + 0.015, y0 + h - 0.088, d.valor_texto, fontsize=19, fontweight='bold',
              color=COLORES['alto_potencial'] if orden != 2 else COLORES['Serie'])
        texto(fig, x + 0.015, y0 + h - 0.103, d.referencia_texto, fontsize=8.5, color=COLORES['referencia'])

    # Mini gráfico 1: Animation frente a otros géneros (películas)
    g = pel.groupby('genre_main').agg(ev=('es_confiable', 'sum'), al=('es_alto_potencial', 'sum'))
    g = g[g.ev >= 50]
    g['t'] = 100 * g.al / g.ev
    sel = g.loc[['Animation', 'Action', 'Drama', 'Comedy']]
    ax = fig.add_axes([0.15, 0.36, 0.30, 0.12])
    barras_simples(ax, sel.index.tolist(), sel.t.round(1).tolist(),
                   [COLORES['alto_potencial']] + [COLORES['contexto']] * 3, ref=promedio,
                   ref_texto=f'prom. {fmt_pct(promedio)}', xmax=80)

    # Mini gráfico 2: películas frente a series (tres métricas, cada una con su escala)
    metricas = [
        ('Valoración', pel[pel.es_confiable == 1].valoracion.mean(), ser[ser.es_confiable == 1].valoracion.mean(), ''),
        ('Pop. mediana', pel.popularidad.median(), ser.popularidad.median(), ''),
        ('Con ≥50 votos', 100 * pel.es_confiable.mean(), 100 * ser.es_confiable.mean(), '%'),
    ]
    for i, (nombre, vp, vs, suf) in enumerate(metricas):
        ax = fig.add_axes([0.63, 0.442 - i * 0.045, 0.27, 0.027])
        ax.barh([1, 0], [vp, vs], color=[COLORES['Película'], COLORES['Serie']], height=0.75)
        tope = max(vp, vs) * 1.45
        for p, v in zip([1, 0], [vp, vs]):
            ax.text(v + tope * 0.02, p, f'{fmt_num(v, 1 if suf else 2 if nombre == "Valoración" else 1)}{suf}',
                    va='center', fontsize=8.5, fontweight='bold')
        ax.set_xlim(0, tope)
        ax.set_yticks([1, 0], ['Película', 'Serie'], fontsize=8)
        ax.set_xticks([])
        ax.tick_params(axis='y', length=0)
        for lado in ('left', 'bottom'):
            ax.spines[lado].set_visible(False)
        texto(fig, 0.535, 0.4735 - i * 0.045, nombre, fontsize=8.5, color=COLORES['referencia'], fontweight='bold')

    # Mini gráfico 3: mercados
    unicos = df[df.tipo_produccion == 'Un solo país'].groupby('country_main').agg(
        ev=('es_confiable', 'sum'), al=('es_alto_potencial', 'sum'))
    unicos['t'] = 100 * unicos.al / unicos.ev
    selp = unicos.loc[['Japan', 'South Korea', 'United States', 'United Kingdom']]
    ax = fig.add_axes([0.17, 0.08, 0.28, 0.12])
    barras_simples(ax, ['Japón', 'Corea del Sur', 'EE. UU.', 'Reino Unido'], selp.t.round(1).tolist(),
                   [COLORES['mercado']] * 2 + [COLORES['contexto']] * 2, ref=promedio,
                   ref_texto=f'prom. {fmt_pct(promedio)}', xmax=62)

    # Mini gráfico 4: popularidad mediana por año de estreno
    serie_anual = df[df.release_year <= 2024].groupby(['release_year', 'content_type']).popularidad.median().unstack()
    ax = fig.add_axes([0.58, 0.085, 0.36, 0.115])
    ax.axvspan(2015.5, 2019.5, color=COLORES['Serie'], alpha=0.12, lw=0)
    ax.plot(serie_anual.index, serie_anual['Serie'], color=COLORES['Serie'], marker='D', ms=3.5, lw=2, ls='--',
            label='Serie')
    ax.plot(serie_anual.index, serie_anual['Película'], color=COLORES['Película'], marker='o', ms=3.5, lw=2,
            label='Película')
    ax.text(2017.5, serie_anual['Serie'].max() * 1.04, '2016-2019', ha='center', fontsize=8, color='#92400E',
            fontweight='bold')
    ax.set_xticks([2010, 2016, 2019, 2024], ['2010', '2016', '2019', '2024'], fontsize=8)
    ax.set_xlim(2009.5, 2024.5)  # 2025 se omite: cohorte incompleta
    ax.set_ylim(0, serie_anual['Serie'].max() * 1.2)
    ax.tick_params(axis='y', labelsize=8)
    ax.set_ylabel('Popularidad mediana', fontsize=8)
    ax.legend(fontsize=8, frameon=False, loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2)

    # Pie: reglas y alcance
    pie = [
        ('Alto potencial: 50 votos o más y nota y popularidad iguales o superiores a la mediana de su tipo. '
         'Ordena la revisión;'),
        (f'no pronostica audiencia ni ingresos. Además, {fmt_num(baja_vis)} títulos tienen buena nota y baja '
         'popularidad: lista para Marketing.'),
        'La popularidad es un índice externo (TMDB), no reproducciones. El gráfico 4 omite 2025, cohorte incompleta.',
        ('Fuentes: Netflix Movies y TV Shows Detailed up to 2025 · Abraham Abanto, Bastián Soto, Andrés Silva · '
         'Duoc UC · ADY1104'),
    ]
    for i, linea in enumerate(pie):
        texto(fig, 0.05, 0.047 - i * 0.0115, linea, fontsize=7, color=COLORES['referencia'])

    SALIDA.mkdir(parents=True, exist_ok=True)
    for ext in ('png', 'pdf'):
        fig.savefig(SALIDA / f'infografia_streamview_eft.{ext}', facecolor=fig.get_facecolor(),
                    metadata={'Title': 'StreamView Analytics · Infografía EFT'} if ext == 'pdf' else None)
    plt.close(fig)
    print('Infografía: images/infografia/infografia_streamview_eft.png y .pdf')


if __name__ == '__main__':
    main()
