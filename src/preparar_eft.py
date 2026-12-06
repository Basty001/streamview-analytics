"""Prepara las tablas de apoyo de la EFT y verifica las cifras de control.

Uso desde la raíz:  python src/preparar_eft.py

Genera:
  data/decisiones_clave.csv     Las cuatro decisiones con su cifra y su referencia (tarjetas de la
                                página 3 del dashboard, infografía e informe).
  data/resumen_pais_tipo.csv    Títulos, evaluables y tasa de alto potencial por país y tipo
                                (verificación del gráfico de mercados).
  dashboard/pruebas_filtros.csv Valores esperados de los KPIs para combinaciones de filtros: sirve
                                para comprobar en Looker Studio que filtros e interacciones funcionan.
Además agrega a data/diccionario_datos.csv la descripción de las dos tablas nuevas. El notebook
reescribe el diccionario al final, por eso este paso va aquí y se repite sin duplicar filas.

Si alguna cifra de control no coincide con la documentada en el README, el script se detiene.
"""
import sys

import pandas as pd

from eft_comun import (DASHBOARD, DATA, MIN_EVALUABLES_GRUPO, cargar_catalogo,
                       cargar_finanzas, fmt_num, fmt_pct, tasa)

# Cifras publicadas en el README, el informe y el dashboard de EP5/EP6.
CONTROL = {
    'titulos': 31991,
    'peliculas': 16000,
    'series': 15991,
    'evaluables': 15397,
    'alto_potencial': 4662,
    'alta_nota_baja_pop': 3411,
    'tasa_alto_potencial_pct': 30.3,
    'animation_peliculas_tasa_pct': 61.3,
    'japon_tasa_pct': 45.8,
    'corea_tasa_pct': 45.1,
    'eeuu_tasa_pct': 31.3,
    'series_2016_2019_pop_mediana': 44.5,
    'series_2020_2024_pop_mediana': 33.0,
    'finanzas_peliculas': 3540,
    'ingresos_presupuesto_mediano': 1.70,
}


def kpis(df: pd.DataFrame) -> dict:
    """Los mismos KPIs que muestran las páginas 1 y 2 del dashboard."""
    evaluables = df[df['es_confiable'] == 1]
    n_eval = len(evaluables)
    alto = int(df['es_alto_potencial'].sum())
    return {
        'titulos': len(df),
        'evaluables': n_eval,
        'valoracion_promedio': round(evaluables['valoracion'].mean(), 2) if n_eval else None,
        'nota_7_o_mas_pct': round(tasa(df['es_7_o_mas'].sum(), n_eval), 1) if n_eval else None,
        'popularidad_media': round(df['popularidad'].mean(), 2) if len(df) else None,
        'popularidad_mediana': round(df['popularidad'].median(), 2) if len(df) else None,
        'alto_potencial': alto,
        'tasa_alto_potencial_pct': round(tasa(alto, n_eval), 1) if n_eval else None,
        'alta_nota_baja_pop': int(df['es_alta_nota_baja_pop'].sum()),
    }


def resumen_por(df: pd.DataFrame, columnas: list) -> pd.DataFrame:
    g = df.groupby(columnas, dropna=False).agg(
        titulos=('content_id', 'size'),
        evaluables=('es_confiable', 'sum'),
        alto_potencial=('es_alto_potencial', 'sum'),
        alta_nota_baja_pop=('es_alta_nota_baja_pop', 'sum'),
    ).reset_index()
    g['tasa_alto_potencial_evaluables_pct'] = (100 * g['alto_potencial'] / g['evaluables']).round(1)
    g['muestra_suficiente'] = (g['evaluables'] >= MIN_EVALUABLES_GRUPO).map({True: 'Sí', False: 'No'})
    return g


def resumen_paises(df: pd.DataFrame) -> pd.DataFrame:
    por_tipo = resumen_por(df, ['country_main', 'content_type'])
    total = resumen_por(df, ['country_main'])
    total.insert(1, 'content_type', 'Total')
    salida = pd.concat([total, por_tipo], ignore_index=True)
    salida = salida.rename(columns={'country_main': 'pais', 'content_type': 'tipo'})
    return salida.sort_values(['tipo', 'evaluables'], ascending=[True, False])


def decisiones(df: pd.DataFrame, paises: pd.DataFrame) -> pd.DataFrame:
    base = kpis(df)
    promedio = base['tasa_alto_potencial_pct']
    pel = df[df['content_type'] == 'Película']
    ser = df[df['content_type'] == 'Serie']
    k_pel, k_ser = kpis(pel), kpis(ser)

    anim = pel[pel['genre_main'] == 'Animation']
    anim_eval, anim_alto = int(anim['es_confiable'].sum()), int(anim['es_alto_potencial'].sum())
    anim_tasa = tasa(anim_alto, anim_eval)

    tot = paises[paises['tipo'] == 'Total'].set_index('pais')
    jp, kr, us = tot.loc['Japan'], tot.loc['South Korea'], tot.loc['United States']

    pop_1619 = ser[ser['release_year'].between(2016, 2019)]['popularidad'].median()
    pop_2024 = ser[ser['release_year'].between(2020, 2024)]['popularidad'].median()
    alto_1619 = int(ser[ser['release_year'].between(2016, 2019)]['es_alto_potencial'].sum())

    filas = [
        {
            'orden': 1,
            'pregunta': '¿Qué géneros priorizar?',
            'decision': 'Revisar primero Animation en películas',
            'indicador': 'Tasa de alto potencial, películas de Animation',
            'valor': round(anim_tasa, 1),
            'referencia': promedio,
            'valor_texto': fmt_pct(anim_tasa),
            'referencia_texto': f'promedio {fmt_pct(promedio)}',
            'titulos_a_revisar': anim_alto,
            'motivo': (f'{fmt_num(anim_alto)} de {fmt_num(anim_eval)} películas animadas evaluables tienen alto '
                       f'potencial: el doble del promedio.'),
        },
        {
            'orden': 2,
            'pregunta': '¿Películas o series?',
            'decision': 'Sumar series consolidadas (50 votos o más)',
            'indicador': 'Valoración promedio de series evaluables',
            'valor': k_ser['valoracion_promedio'],
            'referencia': k_pel['valoracion_promedio'],
            'valor_texto': fmt_num(k_ser['valoracion_promedio'], 2),
            'referencia_texto': f'películas {fmt_num(k_pel["valoracion_promedio"], 2)}',
            'titulos_a_revisar': k_ser['alto_potencial'],
            'motivo': (f'Las series tienen mejor nota y {fmt_num(k_ser["popularidad_mediana"] / k_pel["popularidad_mediana"], 1)} '
                       f'veces la popularidad mediana, pero solo el {fmt_pct(100 * k_ser["evaluables"] / k_ser["titulos"])} '
                       f'tiene votos suficientes.'),
        },
        {
            'orden': 3,
            'pregunta': '¿Seguir concentrados en EE. UU.?',
            'decision': 'Explorar catálogos de Japón y Corea del Sur',
            'indicador': 'Tasa de alto potencial, Japón y Corea del Sur',
            'valor': float(jp['tasa_alto_potencial_evaluables_pct']),
            'referencia': promedio,
            'valor_texto': (f'{fmt_pct(jp["tasa_alto_potencial_evaluables_pct"])} y '
                            f'{fmt_pct(kr["tasa_alto_potencial_evaluables_pct"])}'),
            'referencia_texto': f'promedio {fmt_pct(promedio)}',
            'titulos_a_revisar': int(jp['alto_potencial'] + kr['alto_potencial']),
            'motivo': (f'EE. UU. aporta volumen ({fmt_num(us["alto_potencial"])} candidatos) con una tasa de '
                       f'{fmt_pct(us["tasa_alto_potencial_evaluables_pct"])}; Japón y Corea del Sur la superan.'),
        },
        {
            'orden': 4,
            'pregunta': '¿Solo estrenos recientes?',
            'decision': 'Revisar también series de 2016 a 2019',
            'indicador': 'Popularidad mediana, series 2016-2019',
            'valor': round(pop_1619, 1),
            'referencia': round(pop_2024, 1),
            'valor_texto': fmt_num(pop_1619, 1),
            'referencia_texto': f'2020-2024: {fmt_num(pop_2024, 1)}',
            'titulos_a_revisar': alto_1619,
            'motivo': 'El catálogo no tan reciente sigue rindiendo: más popularidad mediana que los estrenos 2020-2024.',
        },
    ]
    return pd.DataFrame(filas)


ESCENARIOS = [
    ('Sin filtros (Restablecer)', {}),
    ('Tipo = Película', {'content_type': ['Película']}),
    ('Tipo = Serie', {'content_type': ['Serie']}),
    ('Género = Animation', {'genre_main': ['Animation']}),
    ('Tipo = Película + Género = Animation', {'content_type': ['Película'], 'genre_main': ['Animation']}),
    ('Película + Animation + Año 2020-2025', {'content_type': ['Película'], 'genre_main': ['Animation'],
                                              'release_year': list(range(2020, 2026))}),
    ('País = Japan', {'country_main': ['Japan']}),
    ('País = South Korea', {'country_main': ['South Korea']}),
    ('País = United States + Género = Drama', {'country_main': ['United States'], 'genre_main': ['Drama']}),
    ('Idioma = Japanese', {'language': ['Japanese']}),
    ('Tipo = Serie + Año 2016-2019', {'content_type': ['Serie'], 'release_year': list(range(2016, 2020))}),
]


def pruebas_filtros(df: pd.DataFrame, fin: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for nombre, filtros in ESCENARIOS:
        sub = df
        for campo, valores in filtros.items():
            sub = sub[sub[campo].isin(valores)]
        fila = {'escenario': nombre}
        fila.update(kpis(sub))
        # Tarjeta financiera: en Looker solo recibe los filtros de tipo y año (sección 9 de
        # configuracion_looker.md). Con Tipo = Serie debe quedar sin datos.
        f = fin
        for campo, valores in filtros.items():
            if campo in ('content_type', 'release_year'):
                f = f[f[campo].isin(valores)]
        fila['ingresos_presupuesto_mediano'] = round(f['ingresos_sobre_presupuesto'].median(), 2) if len(f) else 'Sin datos'
        filas.append(fila)
    return pd.DataFrame(filas)


def verificar(df: pd.DataFrame, fin: pd.DataFrame, dec: pd.DataFrame) -> list:
    base = kpis(df)
    obtenido = {
        'titulos': base['titulos'],
        'peliculas': int((df['content_type'] == 'Película').sum()),
        'series': int((df['content_type'] == 'Serie').sum()),
        'evaluables': base['evaluables'],
        'alto_potencial': base['alto_potencial'],
        'alta_nota_baja_pop': base['alta_nota_baja_pop'],
        'tasa_alto_potencial_pct': base['tasa_alto_potencial_pct'],
        'animation_peliculas_tasa_pct': dec.loc[0, 'valor'],
        'japon_tasa_pct': dec.loc[2, 'valor'],
        'corea_tasa_pct': float(dec.loc[2, 'valor_texto'].split(' y ')[1].rstrip('%').replace(',', '.')),
        'eeuu_tasa_pct': None,
        'series_2016_2019_pop_mediana': dec.loc[3, 'valor'],
        'series_2020_2024_pop_mediana': dec.loc[3, 'referencia'],
        'finanzas_peliculas': len(fin),
        'ingresos_presupuesto_mediano': round(fin['ingresos_sobre_presupuesto'].median(), 2),
    }
    us = df[(df['country_main'] == 'United States')]
    obtenido['eeuu_tasa_pct'] = round(tasa(us['es_alto_potencial'].sum(), us['es_confiable'].sum()), 1)
    errores = []
    for clave, esperado in CONTROL.items():
        valor = obtenido[clave]
        ok = abs(float(valor) - esperado) < 0.051
        print(f'  {"OK " if ok else "ERR"} {clave:<32} esperado {esperado:>10}  obtenido {valor}')
        if not ok:
            errores.append(clave)
    return errores


DICCIONARIO_EFT = [
    ('decisiones_clave', 'orden', 'int64', 'Número de la decisión (1 a 4), mismo orden que la página 3'),
    ('decisiones_clave', 'pregunta', 'string', 'Pregunta de negocio que responde la decisión'),
    ('decisiones_clave', 'decision', 'string', 'Decisión recomendada'),
    ('decisiones_clave', 'indicador', 'string', 'Indicador que respalda la decisión'),
    ('decisiones_clave', 'valor', 'float64', 'Valor del indicador (porcentaje, nota o popularidad mediana)'),
    ('decisiones_clave', 'referencia', 'float64', 'Valor de comparación (promedio, otro tipo u otro período)'),
    ('decisiones_clave', 'valor_texto', 'string', 'Valor formateado para tarjetas e infografía'),
    ('decisiones_clave', 'referencia_texto', 'string', 'Referencia formateada'),
    ('decisiones_clave', 'titulos_a_revisar', 'int64', 'Títulos de alto potencial que cubre la decisión'),
    ('decisiones_clave', 'motivo', 'string', 'Por qué: frase con la evidencia'),
    ('resumen_pais_tipo', 'pais', 'string', 'country_main: país único, Coproducción internacional o Sin información'),
    ('resumen_pais_tipo', 'tipo', 'string', 'Película, Serie o Total'),
    ('resumen_pais_tipo', 'titulos', 'int64', 'Títulos del grupo'),
    ('resumen_pais_tipo', 'evaluables', 'int64', 'Títulos con 50 votos o más'),
    ('resumen_pais_tipo', 'alto_potencial', 'int64', 'Títulos de alto potencial'),
    ('resumen_pais_tipo', 'alta_nota_baja_pop', 'int64', 'Títulos de alta valoración y baja popularidad'),
    ('resumen_pais_tipo', 'tasa_alto_potencial_evaluables_pct', 'float64', 'alto_potencial / evaluables × 100'),
    ('resumen_pais_tipo', 'muestra_suficiente', 'string', 'Sí si el grupo tiene 50 evaluables o más'),
]


def actualizar_diccionario():
    ruta = DATA / 'diccionario_datos.csv'
    dic = pd.read_csv(ruta)
    dic = dic[~dic['tabla'].isin({fila[0] for fila in DICCIONARIO_EFT})]
    nuevas = pd.DataFrame(DICCIONARIO_EFT, columns=dic.columns)
    pd.concat([dic, nuevas], ignore_index=True).to_csv(ruta, index=False, lineterminator='\n')


def main():
    df = cargar_catalogo()
    fin = cargar_finanzas()

    paises = resumen_paises(df)
    paises.to_csv(DATA / 'resumen_pais_tipo.csv', index=False)

    dec = decisiones(df, paises)
    dec.to_csv(DATA / 'decisiones_clave.csv', index=False)

    pruebas = pruebas_filtros(df, fin)
    pruebas.to_csv(DASHBOARD / 'pruebas_filtros.csv', index=False)
    actualizar_diccionario()

    print('Control de cifras contra el README:')
    errores = verificar(df, fin, dec)
    if errores:
        sys.exit(f'Cifras que no coinciden: {errores}. Revise data/ antes de continuar.')
    print('Generados: data/decisiones_clave.csv, data/resumen_pais_tipo.csv, dashboard/pruebas_filtros.csv;'
          ' diccionario actualizado')


if __name__ == '__main__':
    main()
