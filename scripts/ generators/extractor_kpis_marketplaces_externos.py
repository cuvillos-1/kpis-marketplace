"""
Extractor de KPIs: Marketplaces Externos (VERSIÓN MEJORADA)

Este script extrae y calcula:
1. Sellers conectados por marketplace (del archivo sisi_*.csv)
2. Sellers que vendieron por marketplace (del archivo detalle_pedidos_mkp_*.csv)
3. GVM (Gross Merchandise Value) - Monto total de ventas por marketplace
4. Partidas (Órdenes) - Total de órdenes por marketplace

Autor: Sistema automatizado de KPIs
Fecha: 2025-11-18
"""

import pandas as pd
import glob
from pathlib import Path
from datetime import datetime

# ============================================================================
# MAPEO DE MARKETPLACES
# ============================================================================

MAPEO_MARKETPLACES = {
    'ML': 'Mercadolibre',
    'SH': 'Shein',
    'AZ': 'Amazon',
    'WM': 'Walmart',
    'TK': 'tiktok',
    'SP': 'Shopify',
    'TN': 'Tienda Nube',
    'WC': 'Woocommerce',
    'TP': 'Total Play',
    'AE': 'Aliexpress'
}

# Columnas en archivo sisi (nombres exactos)
COLUMNAS_SISI = {
    'Mercadolibre': 'Mercadolibre',
    'Shein': 'Shein',
    'Amazon': 'Amazon',
    'Walmart': 'Walmart',
    'tiktok': 'tiktok',
    'Shopify': 'Shopify',
    'Tienda Nube': 'Tienda Nube',
    'Woocommerce': 'Woocommerce',
    'Total Play': 'Total Play',
    'Aliexpress': 'Aliexpress'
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
        return archivos[0]  # Retorna el primero encontrado
    return None


def cargar_datos_ventas(directorio_data):
    """
    Carga el archivo de ventas detalle_pedidos_mkp_*.csv

    Args:
        directorio_data (str): Ruta al directorio data

    Returns:
        pd.DataFrame: DataFrame con las ventas
    """
    print("📂 Buscando archivo de ventas (detalle_pedidos_mkp_*)...")

    archivo = buscar_archivo_por_patron(directorio_data, "detalle_pedidos_mkp_*.csv")

    if not archivo:
        print("❌ No se encontró archivo de ventas")
        return None

    print(f"✓ Archivo encontrado: {Path(archivo).name}")
    df = pd.read_csv(archivo)
    print(f"✓ Registros cargados: {len(df):,}")

    return df


def cargar_datos_sellers_conectados(directorio_data):
    """
    Carga el archivo de sellers conectados sisi_*.csv

    Args:
        directorio_data (str): Ruta al directorio data

    Returns:
        pd.DataFrame: DataFrame con los sellers conectados
    """
    print("\n📂 Buscando archivo de sellers conectados (sisi_*)...")

    archivo = buscar_archivo_por_patron(directorio_data, "sisi_*.csv")

    if not archivo:
        print("❌ No se encontró archivo de sellers conectados")
        return None

    print(f"✓ Archivo encontrado: {Path(archivo).name}")
    df = pd.read_csv(archivo)
    print(f"✓ Sellers cargados: {len(df):,}")

    return df


# ============================================================================
# FUNCIONES DE CÁLCULO - SELLERS CONECTADOS
# ============================================================================

def calcular_sellers_conectados(df_sisi):
    """
    Calcula cuántos sellers están conectados a cada marketplace.

    Args:
        df_sisi (pd.DataFrame): DataFrame del archivo sisi

    Returns:
        dict: Diccionario con sellers conectados por marketplace
    """
    print("\n⏳ Calculando sellers conectados por marketplace...")

    resultados = {}

    for codigo, nombre_completo in MAPEO_MARKETPLACES.items():
        # Buscar la columna correspondiente en sisi
        columna_sisi = COLUMNAS_SISI.get(nombre_completo)

        if columna_sisi and columna_sisi in df_sisi.columns:
            # Contar sellers donde la columna tiene "SI"
            sellers_conectados = df_sisi[df_sisi[columna_sisi] == 'SI']['sellerId'].nunique()
            resultados[nombre_completo] = sellers_conectados
            print(f"  {nombre_completo:<20} | {sellers_conectados:>6,} sellers conectados")
        else:
            resultados[nombre_completo] = 0
            print(f"  {nombre_completo:<20} | Columna no encontrada")

    # Calcular sellers con al menos 1 canal externo activo
    columnas_marketplaces = list(COLUMNAS_SISI.values())
    df_temp = df_sisi[columnas_marketplaces].fillna('')

    sellers_con_canal = df_sisi[
        (df_temp == 'SI').any(axis=1)
    ]['sellerId'].nunique()

    resultados['sellers_con_almenos_1_canal_externo'] = sellers_con_canal

    # Sellers con integración específica (ML, SH, TP)
    sellers_integracion = df_sisi[
        (df_sisi['Mercadolibre'] == 'SI') |
        (df_sisi['Shein'] == 'SI') |
        (df_sisi['Total Play'] == 'SI')
        ]['sellerId'].nunique()

    resultados['seller_con_integracion_ML_SH_TP'] = sellers_integracion

    print(f"\n  {'Sellers con >= 1 canal externo':<20} | {sellers_con_canal:>6,}")
    print(f"  {'Sellers con integración (ML/SH/TP)':<20} | {sellers_integracion:>6,}")

    return resultados


# ============================================================================
# FUNCIONES DE CÁLCULO - SELLERS QUE VENDIERON
# ============================================================================

def calcular_sellers_que_vendieron(df_ventas):
    """
    Calcula cuántos sellers vendieron en cada marketplace.

    Args:
        df_ventas (pd.DataFrame): DataFrame del archivo de ventas

    Returns:
        dict: Diccionario con sellers que vendieron por marketplace
    """
    print("\n⏳ Calculando sellers que vendieron por marketplace...")

    resultados = {}

    for codigo, nombre_completo in MAPEO_MARKETPLACES.items():
        # Filtrar ventas del marketplace
        sellers_vendieron = df_ventas[
            df_ventas['marketplace'] == codigo
            ]['sellerId'].nunique()

        resultados[nombre_completo] = sellers_vendieron
        print(f"  {nombre_completo:<20} | {sellers_vendieron:>6,} sellers vendieron")

    return resultados


# ============================================================================
# FUNCIONES DE CÁLCULO - GVM (GROSS MERCHANDISE VALUE)
# ============================================================================

def calcular_gvm_por_marketplace(df_ventas):
    """
    Calcula el monto total de ventas (GVM) por marketplace.

    Args:
        df_ventas (pd.DataFrame): DataFrame del archivo de ventas

    Returns:
        dict: Diccionario con GVM por marketplace
    """
    print("\n⏳ Calculando GVM (monto de ventas) por marketplace...")

    resultados = {}

    # Columna de monto en el archivo
    columna_monto = 'totalSale'

    if columna_monto not in df_ventas.columns:
        print(f"  ⚠️ Columna '{columna_monto}' no encontrada. Verificar nombre de columna.")
        # Intentar con nombres alternativos comunes
        columnas_posibles = ['total', 'Total', 'monto', 'Monto', 'amount', 'valor']
        for col in columnas_posibles:
            if col in df_ventas.columns:
                columna_monto = col
                print(f"  ✓ Usando columna alternativa: '{columna_monto}'")
                break
        else:
            print(f"  ❌ No se encontró columna de monto. Columnas disponibles: {list(df_ventas.columns)}")
            return resultados

    for codigo, nombre_completo in MAPEO_MARKETPLACES.items():
        # Calcular suma total de ventas del marketplace
        gvm = df_ventas[
            df_ventas['marketplace'] == codigo
            ][columna_monto].sum()

        resultados[nombre_completo] = gvm
        print(f"  {nombre_completo:<20} | ${gvm:>15,.2f}")

    # Total general
    total_gvm = df_ventas[columna_monto].sum()
    resultados['TOTAL_GVM'] = total_gvm
    print(f"\n  {'TOTAL GENERAL':<20} | ${total_gvm:>15,.2f}")

    return resultados


# ============================================================================
# FUNCIONES DE CÁLCULO - PARTIDAS (ÓRDENES)
# ============================================================================

def calcular_partidas_por_marketplace(df_ventas):
    """
    Calcula el total de partidas (registros) por marketplace.
    Cada registro representa una partida/línea de venta.

    Args:
        df_ventas (pd.DataFrame): DataFrame del archivo de ventas

    Returns:
        dict: Diccionario con partidas por marketplace
    """
    print("\n⏳ Calculando partidas (registros) por marketplace...")

    resultados = {}

    for codigo, nombre_completo in MAPEO_MARKETPLACES.items():
        # Contar registros (filas) del marketplace
        partidas = len(df_ventas[df_ventas['marketplace'] == codigo])

        resultados[nombre_completo] = partidas
        print(f"  {nombre_completo:<20} | {partidas:>10,} partidas")

    # Total general de registros
    total_partidas = len(df_ventas)
    resultados['TOTAL_PARTIDAS'] = total_partidas
    print(f"\n  {'TOTAL GENERAL':<20} | {total_partidas:>10,} partidas")

    return resultados


# ============================================================================
# FUNCIÓN PARA OBTENER SELLERS ÚNICOS (PARA COMPARTIR CON OTROS EXTRACTORES)
# ============================================================================

def obtener_sellers_unicos_externos(directorio_data):
    """
    Obtiene el set de sellers únicos que vendieron en marketplaces externos.
    Esta función puede ser llamada desde otros extractores.

    Args:
        directorio_data (str): Ruta al directorio data

    Returns:
        set: Set con los sellerIds únicos de marketplaces externos
    """
    print("\n🔍 Obteniendo sellers únicos de marketplaces externos...")

    # Cargar archivo de ventas
    df_ventas = cargar_datos_ventas(directorio_data)

    if df_ventas is None:
        print("❌ No se pudo cargar el archivo de ventas externas")
        return set()

    # Obtener sellers únicos
    sellers_unicos = set(df_ventas['sellerId'].unique())

    print(f"✓ Sellers únicos en externos: {len(sellers_unicos):,}")

    return sellers_unicos


# ============================================================================
# FUNCIÓN PRINCIPAL DE EXTRACCIÓN
# ============================================================================

def extraer_kpis_marketplaces_externos(directorio_data):
    """
    Extrae todos los KPIs de marketplaces externos.

    Args:
        directorio_data (str): Ruta al directorio data

    Returns:
        dict: Diccionario con todos los KPIs
    """
    print("\n" + "=" * 80)
    print("📊 EXTRACCIÓN DE KPIs: MARKETPLACES EXTERNOS")
    print("=" * 80)

    kpis = {
        'sellers_conectados': {},
        'sellers_vendieron': {},
        'gvm': {},
        'partidas': {}
    }

    # 1. Cargar archivos
    df_sisi = cargar_datos_sellers_conectados(directorio_data)
    df_ventas = cargar_datos_ventas(directorio_data)

    if df_sisi is None or df_ventas is None:
        print("\n❌ Error: No se pudieron cargar los archivos necesarios")
        return None

    # 2. Calcular sellers conectados
    kpis['sellers_conectados'] = calcular_sellers_conectados(df_sisi)

    # 3. Calcular sellers que vendieron
    kpis['sellers_vendieron'] = calcular_sellers_que_vendieron(df_ventas)

    # 4. Calcular GVM (monto de ventas)
    kpis['gvm'] = calcular_gvm_por_marketplace(df_ventas)

    # 5. Calcular Partidas (órdenes)
    kpis['partidas'] = calcular_partidas_por_marketplace(df_ventas)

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
    print("📋 RESUMEN DE KPIs EXTRAÍDOS")
    print("=" * 80)

    print("\n👥 SELLERS CONECTADOS:")
    print("-" * 80)
    for marketplace, cantidad in kpis['sellers_conectados'].items():
        if 'sellers_' not in marketplace:  # Excluir métricas especiales
            print(f"  {marketplace:<25} | {cantidad:>6,} sellers")

    print(f"\n  {'=' * 25}")
    print(
        f"  {'Con >= 1 canal externo':<25} | {kpis['sellers_conectados'].get('sellers_con_almenos_1_canal_externo', 0):>6,}")
    print(
        f"  {'Con integración (ML/SH/TP)':<25} | {kpis['sellers_conectados'].get('seller_con_integracion_ML_SH_TP', 0):>6,}")

    print("\n💰 SELLERS QUE VENDIERON:")
    print("-" * 80)
    for marketplace, cantidad in kpis['sellers_vendieron'].items():
        print(f"  {marketplace:<25} | {cantidad:>6,} sellers")

    print("\n💵 GVM (GROSS MERCHANDISE VALUE):")
    print("-" * 80)
    for marketplace, monto in kpis['gvm'].items():
        if marketplace != 'TOTAL_GVM':
            print(f"  {marketplace:<25} | ${monto:>15,.2f}")
    print(f"\n  {'=' * 25}")
    print(f"  {'TOTAL GENERAL':<25} | ${kpis['gvm'].get('TOTAL_GVM', 0):>15,.2f}")

    print("\n📦 PARTIDAS (ÓRDENES):")
    print("-" * 80)
    for marketplace, cantidad in kpis['partidas'].items():
        if marketplace != 'TOTAL_PARTIDAS':
            print(f"  {marketplace:<25} | {cantidad:>10,} partidas")
    print(f"\n  {'=' * 25}")
    print(f"  {'TOTAL GENERAL':<25} | {kpis['partidas'].get('TOTAL_PARTIDAS', 0):>10,} partidas")

    print("\n")


# ============================================================================
# FUNCIÓN PARA EXPORTAR A EXCEL
# ============================================================================

def exportar_kpis_a_excel(kpis, archivo_salida='kpis_marketplaces.xlsx'):
    """
    Exporta los KPIs a un archivo Excel organizado.

    Args:
        kpis (dict): Diccionario con los KPIs
        archivo_salida (str): Nombre del archivo de salida
    """
    print(f"\n📊 Exportando KPIs a Excel: {archivo_salida}")

    # Crear DataFrames para cada sección
    marketplaces = list(MAPEO_MARKETPLACES.values())

    # DataFrame 1: Sellers Conectados
    df_conectados = pd.DataFrame({
        'Marketplace': marketplaces,
        'Sellers Conectados': [kpis['sellers_conectados'].get(mkp, 0) for mkp in marketplaces]
    })

    # DataFrame 2: Sellers que Vendieron
    df_vendieron = pd.DataFrame({
        'Marketplace': marketplaces,
        'Sellers que Vendieron': [kpis['sellers_vendieron'].get(mkp, 0) for mkp in marketplaces]
    })

    # DataFrame 3: GVM
    df_gvm = pd.DataFrame({
        'Marketplace': marketplaces,
        'GVM ($)': [kpis['gvm'].get(mkp, 0) for mkp in marketplaces]
    })

    # DataFrame 4: Partidas
    df_partidas = pd.DataFrame({
        'Marketplace': marketplaces,
        'Partidas': [kpis['partidas'].get(mkp, 0) for mkp in marketplaces]
    })

    # Exportar a Excel
    with pd.ExcelWriter(archivo_salida, engine='openpyxl') as writer:
        df_conectados.to_excel(writer, sheet_name='Sellers Conectados', index=False)
        df_vendieron.to_excel(writer, sheet_name='Sellers Vendieron', index=False)
        df_gvm.to_excel(writer, sheet_name='GVM', index=False)
        df_partidas.to_excel(writer, sheet_name='Partidas', index=False)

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
    print("🚀 EXTRACTOR DE KPIs - MARKETPLACES EXTERNOS (VERSIÓN MEJORADA)")
    print("=" * 80)
    print(f"\n📂 Directorio de datos: {DIRECTORIO_DATA}")

    # Extraer KPIs
    kpis = extraer_kpis_marketplaces_externos(str(DIRECTORIO_DATA))

    if kpis:
        # Mostrar resumen
        mostrar_resumen(kpis)

        # Exportar a Excel (opcional)
        # exportar_kpis_a_excel(kpis, 'kpis_marketplaces_externos.xlsx')

        # Retornar para uso posterior
        return kpis
    else:
        print("\n❌ No se pudieron extraer los KPIs")
        return None


if __name__ == "__main__":
    main()