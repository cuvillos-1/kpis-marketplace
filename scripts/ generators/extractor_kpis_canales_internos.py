"""
Extractor de KPIs: Sellers en Canales Internos (Sears/Sanborns)

Este script extrae y calcula:
1. Sellers que vendieron por canal (SR=Sears, SN=Sanborns, Interno=Total)
2. Total de sellers que vendieron
3. Partidas fincadas por canal (SR, SN)
4. **TOTAL ÚNICO de sellers que vendieron en TODOS los canales** (externos + internos)

Fuente: detalle_pedidos_SN-SR_t1comercios_{{fecha}}.csv

Notas:
- SR = Sears
- SN = Sanborns
- CS (Claroshop) no está presente en este archivo, siempre se reporta como 0
- Usa sellers de marketplaces externos para calcular total único

Autor: Sistema automatizado de KPIs
Fecha: 2025-11-18
"""

import pandas as pd
import glob
import sys
import os
from pathlib import Path
from datetime import datetime

# Agregar el directorio actual al path para poder importar
directorio_actual = os.path.dirname(os.path.abspath(__file__))
if directorio_actual not in sys.path:
    sys.path.insert(0, directorio_actual)

# Importar función de marketplaces externos
PUEDE_CALCULAR_TOTAL_UNICO = False
obtener_sellers_unicos_externos = None

try:
    from extractor_kpis_marketplaces_externos import obtener_sellers_unicos_externos
    PUEDE_CALCULAR_TOTAL_UNICO = True
    print("✓ Módulo de marketplaces externos cargado correctamente")
except ImportError as e:
    print(f"⚠️ No se pudo importar función de marketplaces externos: {e}")
    print("   El total único de sellers no estará disponible")
    print(f"   Directorio actual: {directorio_actual}")
    PUEDE_CALCULAR_TOTAL_UNICO = False

# ============================================================================
# MAPEO DE CANALES INTERNOS
# ============================================================================

# Códigos de canales en el archivo
# Nota: Claroshop (CS) no está presente en este archivo, siempre es 0
CANALES = {
    'SR': 'Sears',      # Sears (SR)
    'SN': 'Sanborns'    # Sanborns (SN)
}

# ============================================================================
# FUNCIONES DE CARGA DE ARCHIVOS
# ============================================================================

def buscar_archivo_por_patron(directorio, patron):
    """
    Busca un archivo que coincida con el patrón especificado.

    Args:
        directorio (str): Directorio donde buscar
        patron (str): Patrón del nombre del archivo

    Returns:
        str: Ruta del archivo encontrado o None
    """
    archivos = glob.glob(f"{directorio}/{patron}")
    if archivos:
        # Si hay múltiples archivos, retorna el más reciente
        archivos.sort(key=lambda x: Path(x).stat().st_mtime, reverse=True)
        return archivos[0]
    return None


def cargar_datos_ventas_internas(directorio_data):
    """
    Carga el archivo de ventas internas detalle_pedidos_SN-SR_t1comercios_*.csv

    Args:
        directorio_data (str): Ruta al directorio data

    Returns:
        pd.DataFrame: DataFrame con las ventas internas
    """
    print("📂 Buscando archivo de ventas internas (detalle_pedidos_SN-SR_t1comercios_*)...")

    archivo = buscar_archivo_por_patron(directorio_data, "detalle_pedidos_SN-SR_t1comercios_*.csv")

    if not archivo:
        print("❌ No se encontró archivo de ventas internas")
        return None

    print(f"✓ Archivo encontrado: {Path(archivo).name}")
    df = pd.read_csv(archivo)
    print(f"✓ Registros cargados: {len(df):,}")

    return df


# ============================================================================
# FUNCIONES DE CÁLCULO - SELLERS POR CANAL
# ============================================================================

def calcular_sellers_por_canal(df_ventas):
    """
    Calcula cuántos sellers vendieron en cada canal interno.

    Args:
        df_ventas (pd.DataFrame): DataFrame del archivo de ventas internas

    Returns:
        dict: Diccionario con sellers por canal
    """
    print("\n⏳ Calculando sellers que vendieron por canal...")

    resultados = {}

    # Verificar si existe la columna 'canal' o 'channel'
    columna_canal = None
    for col in ['canal', 'channel', 'Canal', 'Channel', 'marketplace']:
        if col in df_ventas.columns:
            columna_canal = col
            print(f"✓ Usando columna de canal: '{columna_canal}'")
            break

    if not columna_canal:
        print(f"❌ No se encontró columna de canal. Columnas disponibles: {list(df_ventas.columns)}")
        return resultados

    # Calcular sellers por cada canal
    for codigo, nombre in CANALES.items():
        sellers = df_ventas[
            df_ventas[columna_canal] == codigo
        ]['sellerId'].nunique()

        resultados[nombre] = sellers
        print(f"  {nombre:<20} | {sellers:>6,} sellers vendieron")

    # Calcular sellers en canal "Interno" (todos los canales internos combinados)
    sellers_interno = df_ventas['sellerId'].nunique()
    resultados['Interno'] = sellers_interno
    print(f"  {'Interno (Total)':<20} | {sellers_interno:>6,} sellers vendieron")

    # Total general de sellers que vendieron (puede ser igual a Interno)
    resultados['TOTAL_SELLERS'] = sellers_interno

    return resultados


# ============================================================================
# FUNCIONES DE CÁLCULO - PARTIDAS FINCADAS
# ============================================================================

def calcular_partidas_fincadas(df_ventas):
    """
    Calcula el total de partidas fincadas por canal.
    Una partida fincada = un registro en el archivo

    Args:
        df_ventas (pd.DataFrame): DataFrame del archivo de ventas internas

    Returns:
        dict: Diccionario con partidas por canal
    """
    print("\n⏳ Calculando partidas fincadas por canal...")

    resultados = {}

    # Verificar columna de canal
    columna_canal = None
    for col in ['canal', 'channel', 'Canal', 'Channel', 'marketplace']:
        if col in df_ventas.columns:
            columna_canal = col
            break

    if not columna_canal:
        print(f"❌ No se encontró columna de canal.")
        return resultados

    # Calcular partidas (registros) por cada canal
    for codigo, nombre in CANALES.items():
        partidas = len(df_ventas[df_ventas[columna_canal] == codigo])
        resultados[nombre] = partidas
        print(f"  {nombre:<20} | {partidas:>10,} partidas fincadas")

    # Total general
    total_partidas = len(df_ventas)
    resultados['TOTAL_PARTIDAS'] = total_partidas
    print(f"\n  {'TOTAL GENERAL':<20} | {total_partidas:>10,} partidas")

    return resultados


# ============================================================================
# FUNCIÓN PARA CALCULAR TOTAL ÚNICO DE SELLERS (EXTERNOS + INTERNOS)
# ============================================================================

def calcular_total_unico_sellers(df_ventas, directorio_data):
    """
    Calcula el total ÚNICO de sellers que vendieron en TODOS los canales
    (marketplaces externos + canales internos).

    Args:
        df_ventas (pd.DataFrame): DataFrame de ventas internas
        directorio_data (str): Directorio de datos para obtener sellers externos

    Returns:
        dict: Diccionario con totales únicos y desglose
    """
    print("\n⏳ Calculando total único de sellers (todos los canales)...")

    resultados = {}

    # 1. Obtener sellers de canales internos
    sellers_internos = set(df_ventas['sellerId'].unique())
    resultados['sellers_internos'] = len(sellers_internos)

    # 2. Obtener sellers de marketplaces externos
    if PUEDE_CALCULAR_TOTAL_UNICO:
        try:
            sellers_externos = obtener_sellers_unicos_externos(directorio_data)
            resultados['sellers_externos'] = len(sellers_externos)

            # 3. Calcular total único (unión de ambos sets)
            sellers_totales = sellers_internos.union(sellers_externos)
            resultados['total_unico'] = len(sellers_totales)

            # 4. Calcular intersecciones
            solo_internos = sellers_internos - sellers_externos
            solo_externos = sellers_externos - sellers_internos
            en_ambos = sellers_internos.intersection(sellers_externos)

            resultados['solo_internos'] = len(solo_internos)
            resultados['solo_externos'] = len(solo_externos)
            resultados['en_ambos'] = len(en_ambos)

            print(f"✓ Total único calculado: {len(sellers_totales):,} sellers")

        except Exception as e:
            print(f"\n⚠️ Error al obtener sellers externos: {e}")
            print("   Solo se calcularán sellers de canales internos")
            resultados['total_unico'] = len(sellers_internos)
            resultados['sellers_externos'] = 0
            resultados['solo_internos'] = len(sellers_internos)
            resultados['solo_externos'] = 0
            resultados['en_ambos'] = 0
    else:
        print("\n⚠️ No se puede calcular total único (función de externos no disponible)")
        print("   Solo se reportarán sellers de canales internos")
        resultados['total_unico'] = len(sellers_internos)
        resultados['sellers_externos'] = 0
        resultados['solo_internos'] = len(sellers_internos)
        resultados['solo_externos'] = 0
        resultados['en_ambos'] = 0

    return resultados


# ============================================================================
# FUNCIÓN PRINCIPAL DE EXTRACCIÓN
# ============================================================================

def extraer_kpis_canales_internos(directorio_data):
    """
    Extrae todos los KPIs de canales internos (Sears/Sanborns).
    Incluye el cálculo del TOTAL ÚNICO de sellers en todos los canales.

    Args:
        directorio_data (str): Ruta al directorio data

    Returns:
        dict: Diccionario con todos los KPIs
    """
    print("\n" + "=" * 80)
    print("📊 EXTRACCIÓN DE KPIs: CANALES INTERNOS (SEARS/SANBORNS)")
    print("=" * 80)

    kpis = {
        'sellers_por_canal': {},
        'partidas_fincadas': {},
        'total_unico_sellers': {}
    }

    # 1. Cargar archivo
    df_ventas = cargar_datos_ventas_internas(directorio_data)

    if df_ventas is None:
        print("\n❌ Error: No se pudo cargar el archivo de ventas internas")
        return None

    # 2. Calcular sellers por canal
    kpis['sellers_por_canal'] = calcular_sellers_por_canal(df_ventas)

    # 3. Calcular partidas fincadas
    kpis['partidas_fincadas'] = calcular_partidas_fincadas(df_ventas)

    # 4. Calcular TOTAL ÚNICO de sellers (externos + internos)
    kpis['total_unico_sellers'] = calcular_total_unico_sellers(df_ventas, directorio_data)

    print("\n" + "=" * 80)
    print("✅ EXTRACCIÓN COMPLETADA")
    print("=" * 80)

    return kpis


# ============================================================================
# FUNCIÓN PARA MOSTRAR RESUMEN
# ============================================================================

def mostrar_resumen(kpis):
    """
    Muestra un resumen de los KPIs extraídos.

    Args:
        kpis (dict): Diccionario con los KPIs
    """
    print("\n" + "=" * 80)
    print("📋 RESUMEN DE KPIs EXTRAÍDOS - CANALES INTERNOS")
    print("=" * 80)

    # TOTAL ÚNICO DE SELLERS (TODOS LOS CANALES)
    if 'total_unico_sellers' in kpis and kpis['total_unico_sellers']:
        print("\n🎯 TOTAL ÚNICO DE SELLERS QUE VENDIERON:")
        print("=" * 80)
        total_unico = kpis['total_unico_sellers']
        print(f"  {'TOTAL (Externos + Internos)':<30} | {total_unico.get('total_unico', 0):>6,} sellers")
        print(f"  {'- Solo en externos':<30} | {total_unico.get('solo_externos', 0):>6,} sellers")
        print(f"  {'- Solo en internos':<30} | {total_unico.get('solo_internos', 0):>6,} sellers")
        print(f"  {'- En ambos':<30} | {total_unico.get('en_ambos', 0):>6,} sellers")

    print("\n👥 SELLERS QUE VENDIERON POR CANAL:")
    print("-" * 80)
    for canal, cantidad in kpis['sellers_por_canal'].items():
        if canal not in ['TOTAL_SELLERS', 'Interno']:
            print(f"  {canal:<25} | {cantidad:>6,} sellers")

    print(f"\n  {'Interno (Total)':<25} | {kpis['sellers_por_canal'].get('Interno', 0):>6,} sellers")
    print(f"  {'TOTAL SELLERS':<25} | {kpis['sellers_por_canal'].get('TOTAL_SELLERS', 0):>6,} sellers")

    print("\n📦 PARTIDAS FINCADAS POR CANAL:")
    print("-" * 80)
    for canal, cantidad in kpis['partidas_fincadas'].items():
        if canal != 'TOTAL_PARTIDAS':
            print(f"  {canal:<25} | {cantidad:>10,} partidas")

    print(f"\n  {'TOTAL GENERAL':<25} | {kpis['partidas_fincadas'].get('TOTAL_PARTIDAS', 0):>10,} partidas")

    print("\n")


# ============================================================================
# FUNCIÓN PARA EXPORTAR A EXCEL
# ============================================================================

def exportar_kpis_a_excel(kpis, archivo_salida='kpis_canales_internos.xlsx'):
    """
    Exporta los KPIs a un archivo Excel organizado.

    Args:
        kpis (dict): Diccionario con los KPIs
        archivo_salida (str): Nombre del archivo de salida
    """
    print(f"\n📊 Exportando KPIs a Excel: {archivo_salida}")

    # DataFrame 0: Total Único de Sellers (TODOS LOS CANALES)
    if 'total_unico_sellers' in kpis and kpis['total_unico_sellers']:
        total_unico = kpis['total_unico_sellers']
        df_total_unico = pd.DataFrame({
            'Métrica': [
                'TOTAL ÚNICO (Externos + Internos)',
                'Solo en canales externos',
                'Solo en canales internos',
                'En ambos (externos + internos)',
                '',
                'Sellers en externos',
                'Sellers en internos'
            ],
            'Cantidad': [
                total_unico.get('total_unico', 0),
                total_unico.get('solo_externos', 0),
                total_unico.get('solo_internos', 0),
                total_unico.get('en_ambos', 0),
                '',
                total_unico.get('sellers_externos', 0),
                total_unico.get('sellers_internos', 0)
            ]
        })
    else:
        df_total_unico = None

    # DataFrame 1: Sellers por Canal (incluyendo CS=0)
    df_sellers = pd.DataFrame({
        'Canal': ['CS', 'Sears', 'Sanborns', 'Interno', 'TOTAL'],
        'Sellers que Vendieron': [
            0,  # CS siempre es 0
            kpis['sellers_por_canal'].get('Sears', 0),
            kpis['sellers_por_canal'].get('Sanborns', 0),
            kpis['sellers_por_canal'].get('Interno', 0),
            kpis['sellers_por_canal'].get('TOTAL_SELLERS', 0)
        ]
    })

    # DataFrame 2: Partidas Fincadas (incluyendo CS=0)
    df_partidas = pd.DataFrame({
        'Canal': ['CS', 'Sears', 'Sanborns', 'TOTAL'],
        'Partidas Fincadas': [
            0,  # CS siempre es 0
            kpis['partidas_fincadas'].get('Sears', 0),
            kpis['partidas_fincadas'].get('Sanborns', 0),
            kpis['partidas_fincadas'].get('TOTAL_PARTIDAS', 0)
        ]
    })

    # Exportar a Excel
    with pd.ExcelWriter(archivo_salida, engine='openpyxl') as writer:
        if df_total_unico is not None:
            df_total_unico.to_excel(writer, sheet_name='Total Único Sellers', index=False)
        df_sellers.to_excel(writer, sheet_name='Sellers por Canal', index=False)
        df_partidas.to_excel(writer, sheet_name='Partidas Fincadas', index=False)

    print(f"✓ Archivo exportado exitosamente: {archivo_salida}")


# ============================================================================
# MAIN
# ============================================================================

def main():
    """
    Función principal para pruebas.
    """
    # Configuración
    DIRECTORIO_DATA = Path(r'C:\Users\cuvil\PycharmProjects\KPIS\data')

    print("\n" + "=" * 80)
    print("🚀 EXTRACTOR DE KPIs - CANALES INTERNOS (SEARS/SANBORNS)")
    print("=" * 80)
    print(f"\n📂 Directorio de datos: {DIRECTORIO_DATA}")

    # Extraer KPIs
    kpis = extraer_kpis_canales_internos(str(DIRECTORIO_DATA))

    if kpis:
        # Mostrar resumen
        mostrar_resumen(kpis)

        # Exportar a Excel (opcional)
        # exportar_kpis_a_excel(kpis, 'kpis_canales_internos.xlsx')

        # Retornar para uso posterior
        return kpis
    else:
        print("\n❌ No se pudieron extraer los KPIs")
        return None


if __name__ == "__main__":
    main()