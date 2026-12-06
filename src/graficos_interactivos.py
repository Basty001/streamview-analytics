"""Explorador interactivo en Plotly que complementa el dashboard de Looker Studio.

Uso desde la raíz:  python src/graficos_interactivos.py
Salida:             dashboard/interactivo/explorador_streamview.html (autocontenido, funciona sin internet)

Agrega lo que Looker Studio no permite: dispersión con cuadrantes y escala logarítmica, texto
alternativo y una tabla de datos equivalente por gráfico, y codificación redundante (símbolo y
trama además del color).
"""
import html

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from eft_comun import (COLORES, DASHBOARD, MIN_EVALUABLES_GRUPO, PERIODO, SIMBOLOS,
                       cargar_catalogo, cargar_finanzas, fmt_num, fmt_pct, spearman, tasa)

SALIDA = DASHBOARD / 'interactivo' / 'explorador_streamview.html'
FUENTE = 'Fuente: content_clean.csv (Netflix Movies y TV Shows Detailed up to 2025), elaboración propia.'
TIPOS = ['Película', 'Serie']
MIN_EVALUABLES_PAIS = 150

LAYOUT_BASE = dict(
    font=dict(family='Arial, Helvetica, sans-serif', size=15, color=COLORES['texto']),
    paper_bgcolor=COLORES['fondo'],
    plot_bgcolor=COLORES['fondo'],
    separators=',.',  # coma decimal y punto de miles
    margin=dict(l=20, r=30, t=30, b=60),
    hoverlabel=dict(font_size=15, bgcolor='white'),
    legend=dict(font=dict(size=15), orientation='h', yanchor='bottom', y=1.02, x=0),
)
EJE = dict(showgrid=True, gridcolor='#E5E7EB', zeroline=False, linecolor='#6B7280',
           tickfont=dict(size=14), title_font=dict(size=15))


def figura_dispersion(df: pd.DataFrame) -> tuple:
    ev = df[df['es_confiable'] == 1].copy()
    ev['segmento'] = 'Resto de evaluables'
    ev.loc[ev['es_alto_potencial'] == 1, 'segmento'] = 'Alto potencial'
    ev.loc[ev['es_alta_nota_baja_pop'] == 1, 'segmento'] = 'Alta valoración y baja popularidad'
    estilos = {
        'Resto de evaluables': dict(color=COLORES['contexto'], opacity=0.35),
        'Alta valoración y baja popularidad': dict(color='#0F766E', opacity=0.55),
        'Alto potencial': dict(color=COLORES['alto_potencial'], opacity=0.6),
    }
    fig = make_subplots(rows=1, cols=2, subplot_titles=[f'Películas (n = {fmt_num((ev.content_type == "Película").sum())})',
                                                        f'Series (n = {fmt_num((ev.content_type == "Serie").sum())})'],
                        horizontal_spacing=0.08)
    filas_tabla = []
    for col, tipo in enumerate(TIPOS, start=1):
        sub = ev[ev['content_type'] == tipo]
        med_nota, med_pop = sub['valoracion'].median(), sub['popularidad'].median()
        for segmento, estilo in estilos.items():
            s = sub[sub['segmento'] == segmento]
            fig.add_trace(go.Scattergl(
                x=s['popularidad'], y=s['valoracion'], mode='markers', name=segmento,
                legendgroup=segmento, showlegend=(col == 1),
                marker=dict(size=6, symbol=SIMBOLOS[tipo], color=estilo['color'], opacity=estilo['opacity'],
                            line=dict(width=0)),
                customdata=s[['title_label', 'genre_main', 'country_main', 'vote_count']].values,
                hovertemplate=('<b>%{customdata[0]}</b><br>Género: %{customdata[1]}<br>País: %{customdata[2]}'
                               '<br>Valoración: %{y:.2f}<br>Popularidad: %{x:.1f}<br>Votos: %{customdata[3]:,}'
                               f'<extra>{segmento}</extra>'),
            ), row=1, col=col)
            filas_tabla.append((tipo, segmento, len(s)))
        fig.add_vline(x=med_pop, line=dict(color=COLORES['referencia'], dash='dash', width=1.5), row=1, col=col)
        fig.add_hline(y=med_nota, line=dict(color=COLORES['referencia'], dash='dash', width=1.5), row=1, col=col)
        fig.add_annotation(x=0.99, y=0.02, xref=f'x{col if col > 1 else ""} domain', yref=f'y{col if col > 1 else ""} domain',
                           text=f'Medianas de {tipo.lower()}s: nota {fmt_num(med_nota, 2)} · popularidad {fmt_num(med_pop, 1)}',
                           showarrow=False, xanchor='right', yanchor='bottom', font=dict(size=13),
                           bgcolor='rgba(255,255,255,0.85)')
        fig.update_xaxes(type='log', title_text='Índice de popularidad (escala logarítmica)', row=1, col=col, **EJE)
        fig.update_yaxes(title_text='Valoración (0 a 10)' if col == 1 else None, range=[0, 10.2], row=1, col=col, **EJE)
    fig.update_layout(**{**LAYOUT_BASE, 'margin': dict(l=20, r=30, t=80, b=60),
                         'legend': dict(font=dict(size=15), orientation='h', yanchor='bottom', y=1.10, x=0)}, height=600)

    pel = ev[ev.content_type == 'Película']
    ser = ev[ev.content_type == 'Serie']
    rho_p = spearman(pel['valoracion'], pel['popularidad'])
    rho_s = spearman(ser['valoracion'], ser['popularidad'])
    info = dict(
        id='dispersion',
        titulo='La nota y la popularidad casi no se relacionan: por eso alto potencial exige ambas',
        pregunta='¿Existe relación entre popularidad y calificación?',
        lectura=(f'Correlación de Spearman {fmt_num(rho_p, 2)} en películas y {fmt_num(rho_s, 2)} en series: una asociación '
                 f'débil. Los {fmt_num(ev.es_alto_potencial.sum())} títulos violetas (cuadrante superior derecho) superan las '
                 f'dos medianas de su tipo; los {fmt_num(ev.es_alta_nota_baja_pop.sum())} verdes tienen buena nota pero poca '
                 'visibilidad, la lista para Marketing.'),
        alt=('Dos gráficos de dispersión, películas y series. Eje horizontal: índice de popularidad en escala logarítmica. '
             'Eje vertical: valoración de 0 a 10. Líneas discontinuas marcan las medianas de cada tipo y dividen cuatro '
             'cuadrantes. Los puntos de alto potencial (violeta) ocupan el cuadrante superior derecho; los de alta '
             'valoración y baja popularidad (verde azulado) el superior izquierdo.'),
        limitacion='Solo títulos con 50 votos o más. La popularidad es un índice externo (TMDB), no reproducciones.',
        tabla=pd.DataFrame(filas_tabla, columns=['Tipo', 'Segmento', 'Títulos']),
    )
    return fig, info


def figura_generos(df: pd.DataFrame) -> tuple:
    g = df.groupby(['genre_main', 'content_type']).agg(evaluables=('es_confiable', 'sum'),
                                                        alto=('es_alto_potencial', 'sum')).reset_index()
    validos = g[g['evaluables'] >= MIN_EVALUABLES_GRUPO].groupby('genre_main')['content_type'].nunique()
    generos = validos[validos == 2].index
    g = g[g['genre_main'].isin(generos)].copy()
    g['tasa'] = 100 * g['alto'] / g['evaluables']
    orden = g[g.content_type == 'Película'].sort_values('tasa')['genre_main'].tolist()
    promedio = tasa(df['es_alto_potencial'].sum(), df['es_confiable'].sum())

    fig = go.Figure()
    for tipo, trama in zip(TIPOS[::-1], ['/', '']):
        s = g[g['content_type'] == tipo].set_index('genre_main').loc[orden].reset_index()
        fig.add_trace(go.Bar(
            y=s['genre_main'], x=s['tasa'], orientation='h', name=tipo,
            marker=dict(color=COLORES[tipo], pattern=dict(shape=trama, fgcolor='#451A03', solidity=0.25)),
            text=[f'{fmt_pct(v)}' for v in s['tasa']], textposition='outside', textfont=dict(size=14), cliponaxis=False,
            customdata=s[['alto', 'evaluables']].values,
            hovertemplate=f'<b>%{{y}} · {tipo}</b><br>%{{x:.1f}}% de alto potencial<br>'
                          '%{customdata[0]} de %{customdata[1]} evaluables<extra></extra>',
        ))
    fig.add_vline(x=promedio, line=dict(color=COLORES['referencia'], dash='dash', width=2), layer='below',
                  annotation_text=f'Promedio {fmt_pct(promedio)}', annotation_position='top',
                  annotation_font_size=14)
    fig.update_layout(**LAYOUT_BASE, barmode='group', height=540, bargap=0.25)
    fig.update_layout(legend_traceorder='reversed')
    fig.update_xaxes(title_text='% de títulos evaluables con alto potencial', range=[0, 72], ticksuffix='%', **EJE)
    fig.update_yaxes(**{**EJE, 'showgrid': False})

    anim = g[(g.genre_main == 'Animation') & (g.content_type == 'Película')].iloc[0]
    tabla = g.pivot(index='genre_main', columns='content_type', values='tasa').loc[orden[::-1]].round(1).reset_index()
    tabla.columns = ['Género', 'Películas (%)', 'Series (%)']
    info = dict(
        id='generos',
        titulo=f'Animation en películas duplica el promedio de alto potencial ({fmt_pct(anim.tasa)} frente a {fmt_pct(promedio)})',
        pregunta='¿Qué géneros deberían priorizarse para futuras adquisiciones?',
        lectura=(f'{int(anim.alto)} de {int(anim.evaluables)} películas animadas evaluables tienen alto potencial. Drama '
                 'aporta muchos candidatos por su tamaño, pero su proporción está cerca del promedio: el volumen no '
                 'equivale a oportunidad.'),
        alt=('Barras horizontales agrupadas por género: azul lisa para películas y naranja con trama diagonal para series. '
             'El largo indica el porcentaje de títulos evaluables con alto potencial. Una línea discontinua marca el '
             f'promedio de {fmt_pct(promedio)}. Animation en películas es la barra más larga.'),
        limitacion=('Solo géneros con al menos 50 títulos evaluables en películas y en series; la tasa usa como '
                    'denominador los títulos con 50 votos o más del mismo tipo y género.'),
        tabla=tabla,
    )
    return fig, info


def figura_paises(df: pd.DataFrame) -> tuple:
    unicos = df[df['tipo_produccion'] == 'Un solo país']
    g = unicos.groupby('country_main').agg(evaluables=('es_confiable', 'sum'),
                                           alto=('es_alto_potencial', 'sum')).reset_index()
    g = g[g['evaluables'] >= MIN_EVALUABLES_PAIS].copy()
    g['tasa'] = 100 * g['alto'] / g['evaluables']
    g = g.sort_values('tasa')
    promedio = tasa(df['es_alto_potencial'].sum(), df['es_confiable'].sum())
    destacados = {'Japan', 'South Korea'}
    colores = [COLORES['mercado'] if p in destacados else COLORES['contexto'] for p in g['country_main']]
    etiquetas = [f'{fmt_pct(t)}  ({fmt_num(a)} títulos)' for t, a in zip(g['tasa'], g['alto'])]

    fig = go.Figure(go.Bar(
        y=g['country_main'], x=g['tasa'], orientation='h', marker_color=colores, text=etiquetas,
        textposition='outside', textfont=dict(size=14), cliponaxis=False, customdata=g[['alto', 'evaluables']].values,
        hovertemplate='<b>%{y}</b><br>%{x:.1f}% de alto potencial<br>%{customdata[0]} de %{customdata[1]} evaluables'
                      '<extra></extra>', showlegend=False,
    ))
    fig.add_vline(x=promedio, line=dict(color=COLORES['referencia'], dash='dash', width=2), layer='below',
                  annotation_text=f'Promedio {fmt_pct(promedio)}', annotation_position='top',
                  annotation_font_size=14)
    fig.update_layout(**LAYOUT_BASE, height=520)
    fig.update_xaxes(title_text='% de títulos evaluables con alto potencial', range=[0, 62], ticksuffix='%', **EJE)
    fig.update_yaxes(**{**EJE, 'showgrid': False})

    tabla = g.sort_values('tasa', ascending=False)[['country_main', 'evaluables', 'alto', 'tasa']].round(1)
    tabla.columns = ['País', 'Evaluables', 'Alto potencial', 'Tasa (%)']
    jp = g.set_index('country_main').loc['Japan']
    kr = g.set_index('country_main').loc['South Korea']
    us = g.set_index('country_main').loc['United States']
    info = dict(
        id='paises',
        titulo='Japón y Corea del Sur superan el promedio; EE. UU. aporta volumen, no proporción',
        pregunta='¿Qué mercados muestran mayor potencial para futuras adquisiciones?',
        lectura=(f'Japón ({fmt_pct(jp.tasa)}) y Corea del Sur ({fmt_pct(kr.tasa)}) superan el promedio de {fmt_pct(promedio)}. '
                 f'EE. UU. reúne {fmt_num(us.alto)} candidatos, pero con una tasa de {fmt_pct(us.tasa)}, cercana al promedio.'),
        alt=('Barras horizontales por país de producción única, ordenadas de mayor a menor tasa de alto potencial. '
             'Japón y Corea del Sur en verde y sobre la línea discontinua del promedio; el resto en gris. Cada barra '
             'muestra el porcentaje y la cantidad de títulos de alto potencial.'),
        limitacion=(f'Solo producciones de un único país con al menos {MIN_EVALUABLES_PAIS} títulos evaluables; las '
                    'coproducciones se agrupan aparte y no se asignan a un país.'),
        tabla=tabla,
    )
    return fig, info


def figura_tendencia(df: pd.DataFrame) -> tuple:
    g = df.groupby(['release_year', 'content_type'])['popularidad'].median().reset_index()
    fig = go.Figure()
    fig.add_vrect(x0=2015.5, x1=2019.5, fillcolor=COLORES['Serie'], opacity=0.10, line_width=0,
                  annotation_text='Series 2016-2019', annotation_position='top left', annotation_font_size=14)
    fig.add_vrect(x0=2024.5, x1=2025.5, fillcolor=COLORES['contexto'], opacity=0.18, line_width=0,
                  annotation_text='2025 incompleto', annotation_position='top right', annotation_font_size=13)
    for tipo, guion in zip(TIPOS, ['solid', 'dash']):
        s = g[g['content_type'] == tipo]
        fig.add_trace(go.Scatter(
            x=s['release_year'], y=s['popularidad'], name=tipo, mode='lines+markers+text',
            line=dict(color=COLORES[tipo], width=3, dash=guion),
            marker=dict(symbol=SIMBOLOS[tipo], size=9, color=COLORES[tipo]),
            text=[tipo if a == 2010 else '' for a in s['release_year']], textposition='top center',
            textfont=dict(size=14, color=COLORES[tipo]),
            hovertemplate=f'<b>{tipo}</b> · %{{x}}<br>Popularidad mediana: %{{y:.1f}}<extra></extra>',
        ))
    fig.update_layout(**LAYOUT_BASE, height=480)
    fig.update_xaxes(title_text='Año de estreno', dtick=1, **EJE)
    fig.update_yaxes(title_text='Popularidad mediana', rangemode='tozero', **EJE)

    ser = df[df['content_type'] == 'Serie']
    p1619 = ser[ser.release_year.between(2016, 2019)]['popularidad'].median()
    p2024 = ser[ser.release_year.between(2020, 2024)]['popularidad'].median()
    tabla = g.pivot(index='release_year', columns='content_type', values='popularidad').round(1).reset_index()
    tabla.columns = ['Año de estreno', 'Películas', 'Series']
    info = dict(
        id='tendencia',
        titulo='Las series de 2016 a 2019 siguen más vigentes que las de 2020-2024',
        pregunta='¿Cómo ha evolucionado el catálogo? ¿Solo conviene adquirir estrenos recientes?',
        lectura=(f'La popularidad mediana de las series de 2016-2019 es {fmt_num(p1619, 1)}, frente a {fmt_num(p2024, 1)} en '
                 '2020-2024. Las películas se mantienen estables y más bajas en todo el período.'),
        alt=('Gráfico de líneas por año de estreno, 2010 a 2025. Línea naranja discontinua con rombos para series y '
             'línea azul continua con círculos para películas. Una franja sombreada destaca 2016-2019, donde las series '
             'alcanzan su máximo, y otra marca 2025 como cohorte incompleta.'),
        limitacion=('El extracto se tomó a inicios de 2025: esos estrenos aún no acumulan votos ni popularidad, por lo que '
                    'su caída no indica menor interés. Los años son cohortes de estreno, no fechas de incorporación.'),
        tabla=tabla,
    )
    return fig, info


def figura_finanzas(fin: pd.DataFrame) -> tuple:
    # Se omiten los importes bajos marcados para revisión (p. ej. presupuesto de 1 US$).
    f = fin[fin['monto_financiero_revisar'] != 'Sí'].copy()
    omitidos = len(fin) - len(f)
    f['presupuesto_m'] = f['budget'] / 1e6
    f['ingresos_m'] = f['revenue'] / 1e6
    gana = f['revenue'] > f['budget']
    fig = go.Figure()
    for nombre, mascara, color, simbolo in [('Ingresos superiores al presupuesto', gana, COLORES['Película'], 'circle'),
                                            ('Ingresos inferiores o iguales', ~gana, '#B91C1C', 'x')]:
        s = f[mascara]
        fig.add_trace(go.Scattergl(
            x=s['presupuesto_m'], y=s['ingresos_m'], mode='markers', name=f'{nombre} ({fmt_num(len(s))})',
            marker=dict(color=color, symbol=simbolo, size=6, opacity=0.5),
            customdata=s[['title_label', 'ingresos_sobre_presupuesto']].values,
            hovertemplate=('<b>%{customdata[0]}</b><br>Presupuesto: US$ %{x:,.1f} M<br>Ingresos: US$ %{y:,.1f} M'
                           '<br>Ingresos ÷ presupuesto: %{customdata[1]:.2f}×<extra></extra>'),
        ))
    lim = [max(0.01, f['presupuesto_m'].min()), f[['presupuesto_m', 'ingresos_m']].max().max()]
    fig.add_trace(go.Scatter(x=lim, y=lim, mode='lines', name='Equilibrio (ingresos = presupuesto)',
                             line=dict(color=COLORES['referencia'], dash='dash', width=2), hoverinfo='skip'))
    fig.update_layout(**LAYOUT_BASE, height=500)
    fig.update_xaxes(type='log', title_text='Presupuesto (millones de US$, escala log)', **EJE)
    fig.update_yaxes(type='log', title_text='Ingresos (millones de US$, escala log)', **EJE)

    mediana = fin['ingresos_sobre_presupuesto'].median()
    rho = spearman(f['budget'], f['revenue'])
    tabla = pd.DataFrame({'Indicador': ['Películas con presupuesto e ingresos positivos', 'Ingresos superiores al presupuesto',
                                        'Ingresos ÷ presupuesto mediano'],
                          'Valor': [fmt_num(len(fin)), fmt_num(int((fin.revenue > fin.budget).sum())), f'{fmt_num(mediana, 2)}×']})
    info = dict(
        id='finanzas',
        titulo=f'El presupuesto se asocia a mayores ingresos, pero el retorno mediano es {fmt_num(mediana, 2)}×',
        pregunta='¿Existe relación entre presupuesto e ingresos? (solo películas)',
        lectura=(f'Correlación de Spearman entre presupuesto e ingresos: {fmt_num(rho, 2)}. De las {fmt_num(len(f))} películas '
                 f'graficadas, {fmt_num(int(gana.sum()))} quedan sobre la línea de equilibrio. Los puntos altos y a la '
                 'izquierda son éxitos con presupuesto reducido.'),
        alt=('Dispersión con escalas logarítmicas: presupuesto en el eje horizontal e ingresos en el vertical, en millones '
             'de dólares. Círculos azules sobre la diagonal discontinua de equilibrio; cruces rojas bajo ella.'),
        limitacion=(f'Se omiten {omitidos} importes bajos marcados para revisión. Apoyo acotado: solo 3.540 películas tienen presupuesto e ingresos positivos. No es margen de '
                    'utilidad ni rentabilidad de la plataforma; las series no tienen estos datos.'),
        tabla=tabla,
    )
    return fig, info


def bloque(fig: go.Figure, info: dict, incluir_js: bool) -> str:
    grafico = fig.to_html(full_html=False, include_plotlyjs=incluir_js, div_id=f'fig-{info["id"]}',
                          config={'displaylogo': False, 'responsive': True, 'locale': 'es',
                                  'toImageButtonOptions': {'format': 'png', 'filename': info['id'], 'scale': 2}})
    tabla = info['tabla'].to_html(index=False, border=0, classes='datos')
    e = html.escape
    return f'''
<section aria-labelledby="t-{info["id"]}">
  <p class="pregunta">{e(info["pregunta"])}</p>
  <h2 id="t-{info["id"]}">{e(info["titulo"])}</h2>
  <figure role="img" aria-label="{e(info["alt"])}">
    {grafico}
  </figure>
  <p class="lectura"><strong>Lectura:</strong> {e(info["lectura"])}</p>
  <p class="limitacion"><strong>Advertencia:</strong> {e(info["limitacion"])}</p>
  <details><summary>Ver los datos del gráfico en tabla (alternativa accesible)</summary>
    <p class="alt"><strong>Descripción:</strong> {e(info["alt"])}</p>
    {tabla}
  </details>
</section>'''


CSS = f'''
body {{ font-family: Arial, Helvetica, sans-serif; color: {COLORES["texto"]}; background: {COLORES["fondo_pagina"]};
       margin: 0; line-height: 1.5; font-size: 17px; }}
header {{ background: {COLORES["neutro"]}; color: #fff; padding: 28px 5vw; }}
header h1 {{ margin: 0 0 6px; font-size: 30px; }}
header p {{ margin: 4px 0; font-size: 17px; }}
nav {{ background: #fff; padding: 10px 5vw; border-bottom: 1px solid #D1D5DB; position: sticky; top: 0; z-index: 5; }}
nav a {{ color: {COLORES["neutro"]}; margin-right: 18px; font-weight: bold; }}
nav a:focus, summary:focus {{ outline: 3px solid {COLORES["Serie"]}; outline-offset: 2px; }}
main {{ padding: 10px 5vw 40px; max-width: 1300px; }}
section {{ background: #fff; border-radius: 10px; padding: 20px 24px; margin: 22px 0; border: 1px solid #E5E7EB; }}
h2 {{ font-size: 23px; margin: 2px 0 10px; }}
.pregunta {{ color: #374151; font-size: 15px; text-transform: uppercase; letter-spacing: .03em; margin: 0; }}
figure {{ margin: 0; }}
.lectura {{ background: #EEF2FF; border-left: 5px solid {COLORES["neutro"]}; padding: 10px 14px; }}
.limitacion {{ color: #374151; font-size: 15px; }}
.alt {{ font-size: 15px; }}
summary {{ cursor: pointer; font-weight: bold; color: {COLORES["neutro"]}; }}
table.datos {{ border-collapse: collapse; margin-top: 8px; font-size: 15px; }}
table.datos th, table.datos td {{ border-bottom: 1px solid #E5E7EB; padding: 5px 12px; text-align: left; }}
table.datos th {{ background: #F3F4F6; }}
footer {{ padding: 10px 5vw 30px; font-size: 15px; color: #374151; }}
'''


def main():
    df = cargar_catalogo()
    fin = cargar_finanzas()
    figuras = [figura_dispersion(df), figura_generos(df), figura_paises(df), figura_tendencia(df), figura_finanzas(fin)]
    secciones = [bloque(fig, info, incluir_js=(i == 0)) for i, (fig, info) in enumerate(figuras)]
    enlaces = ' '.join(f'<a href="#t-{info["id"]}">{n}</a>' for n, (_, info) in
                       zip(['Nota y popularidad', 'Géneros', 'Mercados', 'Tendencia', 'Finanzas'], figuras))
    pagina = f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StreamView Analytics · Explorador interactivo</title>
<style>{CSS}</style></head>
<body>
<header>
  <h1>StreamView Analytics · Explorador interactivo</h1>
  <p>Complemento del dashboard de Looker Studio para la Gerencia de Adquisición y Gestión de Contenidos.</p>
  <p>{PERIODO} · {fmt_num(len(df))} títulos ({fmt_num(int(df.es_confiable.sum()))} evaluables con 50 votos o más).
     Pase el cursor sobre un punto o barra para ver el detalle; arrastre para hacer zoom y haga clic en la leyenda para
     ocultar o mostrar grupos.</p>
</header>
<nav aria-label="Secciones">{enlaces}</nav>
<main>{''.join(secciones)}</main>
<script>
// Pantallas angostas (celular): la dispersión apila películas y series en vez de mostrarlas lado a lado.
window.addEventListener('load', function () {{
  if (window.innerWidth >= 700) return;
  var gd = document.getElementById('fig-dispersion');
  gd.style.height = '980px';
  gd.parentElement.style.height = '980px';
  Plotly.relayout(gd, {{
    'annotations[2].font.size': 11, 'annotations[3].font.size': 11,
    'xaxis.domain': [0, 1], 'xaxis2.domain': [0, 1],
    'yaxis.domain': [0.60, 1], 'yaxis2.domain': [0, 0.40],
    'yaxis2.title.text': 'Valoración (0 a 10)', 'xaxis.title.text': '',
    'annotations[0].x': 0.5, 'annotations[1].x': 0.5, 'annotations[1].y': 0.40,
    'legend.orientation': 'v', 'height': 980
  }});
  ['fig-generos', 'fig-paises'].forEach(function (id) {{
    var fig = document.getElementById(id);
    Plotly.relayout(fig, {{'margin.r': 70, 'xaxis.title.text': '% con alto potencial'}});
  }});
  // En celular, las barras de país muestran solo el porcentaje (la cantidad queda en el detalle al tocar).
  Plotly.restyle('fig-paises', {{'texttemplate': '%{{x:.1f}}%', 'text': null}});
}});
</script>
<footer>{FUENTE} El índice de popularidad no equivale a reproducciones ni a retención de StreamView.
Generado con <code>src/graficos_interactivos.py</code>.</footer>
</body></html>'''
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(pagina, encoding='utf-8')
    print(f'Explorador interactivo: {SALIDA.relative_to(SALIDA.parents[2])} ({SALIDA.stat().st_size / 1e6:.1f} MB)')


if __name__ == '__main__':
    main()
