"""Genera todos los productos de la Evaluación Final Transversal (EFT) con un solo comando.

Uso desde la raíz:
    python src/ejecutar_eft.py            # usa los CSV ya incluidos en data/
    python src/ejecutar_eft.py --con-eda  # primero regenera los CSV y las figuras con el notebook

Orden:
  0. (opcional) src/ejecutar_eda.py      notebook: limpieza, EDA, validaciones y CSV
  1. src/preparar_eft.py                 decisiones, resumen por país, pruebas de filtros y control de cifras
  2. src/graficos_interactivos.py        explorador interactivo en Plotly
  3. src/generar_infografia.py           infografía en PNG y PDF
  4. src/validar_accesibilidad.py        contraste, daltonismo y prueba en celular
"""
import sys
import time

import generar_infografia
import graficos_interactivos
import preparar_eft
import validar_accesibilidad

PASOS = [
    ('Preparar tablas y verificar cifras', preparar_eft.main),
    ('Explorador interactivo (Plotly)', graficos_interactivos.main),
    ('Infografía', generar_infografia.main),
    ('Validación de accesibilidad', validar_accesibilidad.main),
]


def main():
    if '--con-eda' in sys.argv:
        import ejecutar_eda
        PASOS.insert(0, ('Notebook de limpieza y EDA', ejecutar_eda.main))
    inicio = time.time()
    for i, (nombre, funcion) in enumerate(PASOS, start=1):
        print(f'\n[{i}/{len(PASOS)}] {nombre}')
        funcion()
    print(f'\nProductos EFT generados en {time.time() - inicio:.0f} s.')


if __name__ == '__main__':
    main()
