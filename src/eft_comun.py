"""Constantes y utilidades compartidas por los scripts de la Evaluación Final Transversal (EFT).

Los scripts de la EFT no repiten la limpieza: leen los CSV que exporta
notebooks/01_limpieza_datos.ipynb (data/content_clean.csv y data/content_financials.csv).
"""
import sys
from pathlib import Path

import pandas as pd

# La consola de Windows usa cp1252 por defecto; se fuerza UTF-8 para imprimir tildes y símbolos.
for flujo in (sys.stdout, sys.stderr):
    if hasattr(flujo, 'reconfigure'):
        flujo.reconfigure(encoding='utf-8')

RAIZ = Path(__file__).resolve().parents[1]
DATA = RAIZ / 'data'
IMAGES = RAIZ / 'images'
DASHBOARD = RAIZ / 'dashboard'
DOCS = RAIZ / 'docs'

# Paleta única del proyecto (misma asignación que Looker Studio, el informe y la infografía).
# EFT: el naranja de Serie pasa de #F59E0B a #B45309 y el gris de contexto de #9CA3AF a #6B7280 para
# cumplir el contraste mínimo de 3:1 de objetos gráficos (WCAG 1.4.11). Ver src/validar_accesibilidad.py.
COLORES = {
    'Película': '#2563EB',        # azul
    'Serie': '#B45309',           # naranja oscuro (admite etiquetas blancas, 5,02:1)
    'alto_potencial': '#6D28D9',  # violeta, solo para la métrica de alto potencial
    'neutro': '#1E3A8A',          # azul oscuro: gráficos sin separación por tipo
    'mercado': '#047857',         # verde: tasa por país (página 3)
    'contexto': '#6B7280',        # gris: barras o puntos de contexto
    'referencia': '#374151',      # gris oscuro: líneas de promedio y textos secundarios
    'boton': '#1D4ED8',           # botones de navegación con texto blanco
    'texto': '#111827',
    'fondo': '#FFFFFF',
    'fondo_pagina': '#F3F6FB',
}
# Codificación redundante: además del color, cada tipo tiene su propio símbolo.
SIMBOLOS = {'Película': 'circle', 'Serie': 'diamond'}

UMBRAL_VOTOS = 50           # mínimo de votos para considerar un título evaluable
MIN_EVALUABLES_GRUPO = 50   # mínimo de evaluables para mostrar la tasa de un género o país
PERIODO = 'Estrenos 2010-2025'


def cargar_catalogo() -> pd.DataFrame:
    """Lee content_clean.csv y agrega las columnas en escala real (sin los factores ×1000)."""
    df = pd.read_csv(DATA / 'content_clean.csv', low_memory=False)
    df['valoracion'] = df['vote_average_x1000'] / 1000
    df['popularidad'] = df['popularity_x1000'] / 1000
    return df


def cargar_finanzas() -> pd.DataFrame:
    df = pd.read_csv(DATA / 'content_financials.csv', low_memory=False)
    df['ingresos_sobre_presupuesto'] = df['roi_x1000000'] / 1_000_000
    return df


def spearman(x: pd.Series, y: pd.Series) -> float:
    """Correlación de Spearman como Pearson sobre rangos (no requiere scipy)."""
    datos = pd.concat([x, y], axis=1).dropna()
    return datos.iloc[:, 0].rank().corr(datos.iloc[:, 1].rank())


def tasa(alto: float, evaluables: float) -> float:
    return float('nan') if evaluables == 0 else 100 * alto / evaluables


def fmt_num(valor: float, decimales: int = 0) -> str:
    """Formato chileno: punto de miles y coma decimal."""
    texto = f'{valor:,.{decimales}f}'
    return texto.replace(',', '§').replace('.', ',').replace('§', '.')


def fmt_pct(valor: float, decimales: int = 1) -> str:
    return f'{fmt_num(valor, decimales)}%'

# Paleta usada hasta EP5/EP6, para documentar el antes y después.
COLORES_EP3 = {'Serie': '#F59E0B', 'contexto': '#9CA3AF', 'boton': '#4285F4'}
