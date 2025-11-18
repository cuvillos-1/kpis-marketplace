"""
KPI: Sellers Distintos por Marketplace

Este script analiza cuántos sellers únicos vendieron en cada marketplace.

Autor: Generado automáticamente
Fecha: 2025-11-18
Versión: PyCharm (con rutas relativas)
"""

import pandas as pd
import sys
from pathlib import Path
import os


def cargar_datos(ruta_archivo):
    """
    Carga el archivo CSV de pedidos.

    Args:
        ruta_archivo (str): Ruta al archivo CSV

    Returns:
        pd.DataFrame: DataFrame con los datos cargados
    """
    try:
        # Convertir a Path para mejor manejo de rutas
        ruta = Path(ruta_archivo)

        # Verificar si el archivo existe
        if not ruta.exists():
            print(f"✗ Error: No se encontró el archivo {ruta}")
            print(f"✗ Ruta absoluta buscada: {ruta.absolute()}")
            sys.exit(1)

        df = pd.read_csv(ruta)
        print(f"✓ Archivo cargado exitosamente: {len(df):,} registros")
        print(f"✓ Columnas encontradas: {', '.join(df.columns.tolist())}")
        return df
    except Exception as e:
        print(f"✗ Error al cargar el archivo: {e}")
        sys.exit(1)


def calcular_sellers_por_marketplace(df):
    """
    Calcula el número de sellers distintos por marketplace.

    Args:
        df (pd.DataFrame): DataFrame con los datos de pedidos

    Returns:
        pd.DataFrame: DataFrame con el conteo de sellers por marketplace
    """
    print("\n⏳ Calculando sellers únicos por marketplace...")

    # Agrupar por marketplace y contar sellers únicos
    resultado = df.groupby('marketplace')['sellerId'].nunique().reset_index()
    resultado.columns = ['Marketplace', 'Sellers_Distintos']

    # Ordenar por número de sellers descendente
    resultado = resultado.sort_values('Sellers_Distintos', ascending=False)

    print(f"✓ Análisis completado para {len(resultado)} marketplaces")

    return resultado


def generar_resumen(resultado):
    """
    Genera un resumen estadístico del análisis.

    Args:
        resultado (pd.DataFrame): DataFrame con los resultados

    Returns:
        dict: Diccionario con estadísticas resumidas
    """
    resumen = {
        'total_marketplaces': len(resultado),
        'total_sellers_unicos': resultado['Sellers_Distintos'].sum(),
        'marketplace_mas_sellers': resultado.iloc[0]['Marketplace'],
        'max_sellers': int(resultado.iloc[0]['Sellers_Distintos']),
        'marketplace_menos_sellers': resultado.iloc[-1]['Marketplace'],
        'min_sellers': int(resultado.iloc[-1]['Sellers_Distintos']),
        'promedio_sellers': resultado['Sellers_Distintos'].mean()
    }
    return resumen


def exportar_resultados(resultado, resumen, archivo_salida):
    """
    Exporta los resultados a un archivo CSV.

    Args:
        resultado (pd.DataFrame): DataFrame con los resultados
        resumen (dict): Diccionario con el resumen estadístico
        archivo_salida (str): Ruta del archivo de salida
    """
    # Crear directorio si no existe
    ruta_salida = Path(archivo_salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    # Guardar resultados principales
    resultado.to_csv(ruta_salida, index=False, encoding='utf-8-sig')
    print(f"\n✓ Resultados exportados a: {ruta_salida}")

    # Guardar resumen en archivo de texto
    archivo_resumen = ruta_salida.parent / f"{ruta_salida.stem}_resumen.txt"
    with open(archivo_resumen, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("RESUMEN: SELLERS DISTINTOS POR MARKETPLACE\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total de marketplaces: {resumen['total_marketplaces']}\n")
        f.write(f"Total de sellers únicos (sumados): {resumen['total_sellers_unicos']}\n")
        f.write(f"Promedio de sellers por marketplace: {resumen['promedio_sellers']:.2f}\n\n")
        f.write(
            f"Marketplace con MÁS sellers: {resumen['marketplace_mas_sellers']} ({resumen['max_sellers']} sellers)\n")
        f.write(
            f"Marketplace con MENOS sellers: {resumen['marketplace_menos_sellers']} ({resumen['min_sellers']} sellers)\n")
        f.write("\n" + "=" * 60 + "\n")
        f.write("DETALLE POR MARKETPLACE\n")
        f.write("=" * 60 + "\n\n")

        # Agregar tabla de resultados
        for idx, row in resultado.iterrows():
            f.write(f"{row['Marketplace']:>10s} | {row['Sellers_Distintos']:>6d} sellers\n")

    print(f"✓ Resumen exportado a: {archivo_resumen}")


def mostrar_resultados(resultado, resumen):
    """
    Muestra los resultados en consola de forma formateada.

    Args:
        resultado (pd.DataFrame): DataFrame con los resultados
        resumen (dict): Diccionario con el resumen estadístico
    """
    print("\n" + "=" * 60)
    print("KPI: SELLERS DISTINTOS POR MARKETPLACE")
    print("=" * 60)

    print("\n📊 Detalle por Marketplace:")
    print("-" * 60)
    for idx, row in resultado.iterrows():
        barra = "█" * int(row['Sellers_Distintos'] / 5)  # Barra visual
        print(f"{row['Marketplace']:>10s} | {row['Sellers_Distintos']:>6d} sellers {barra}")

    print("\n" + "=" * 60)
    print("📈 RESUMEN ESTADÍSTICO")
    print("=" * 60)
    print(f"🏪 Total de marketplaces: {resumen['total_marketplaces']}")
    print(f"👥 Total de sellers únicos (sumados): {resumen['total_sellers_unicos']}")
    print(f"📊 Promedio de sellers por marketplace: {resumen['promedio_sellers']:.2f}")
    print(f"\n🥇 Marketplace con MÁS sellers: {resumen['marketplace_mas_sellers']} ({resumen['max_sellers']} sellers)")
    print(f"🥉 Marketplace con MENOS sellers: {resumen['marketplace_menos_sellers']} ({resumen['min_sellers']} sellers)")
    print("=" * 60 + "\n")


def main():
    """
    Función principal que ejecuta el análisis completo.
    """
    # ============================================================================
    # CONFIGURACIÓN - CAMBIA ESTAS RUTAS SEGÚN TU ESTRUCTURA DE PROYECTO
    # ============================================================================

    # Obtener el directorio del script actual
    DIRECTORIO_ACTUAL = Path(__file__).parent

    # Configurar rutas relativas
    ARCHIVO_ENTRADA = DIRECTORIO_ACTUAL.parent / 'data' / 'detalle_pedidos_mkp_t1comercios_18112025.csv'
    DIRECTORIO_RESULTADOS = DIRECTORIO_ACTUAL.parent / 'resultados'
    ARCHIVO_SALIDA = DIRECTORIO_RESULTADOS / 'sellers_por_marketplace.csv'

    # ============================================================================

    print("\n" + "=" * 60)
    print("🚀 INICIANDO ANÁLISIS DE SELLERS POR MARKETPLACE")
    print("=" * 60)
    print(f"\n📂 Directorio de trabajo: {DIRECTORIO_ACTUAL.parent}")
    print(f"📄 Archivo de entrada: {ARCHIVO_ENTRADA.name}")
    print(f"💾 Directorio de salida: {DIRECTORIO_RESULTADOS}\n")

    # 1. Cargar datos
    df = cargar_datos(ARCHIVO_ENTRADA)

    # 2. Calcular sellers por marketplace
    resultado = calcular_sellers_por_marketplace(df)

    # 3. Generar resumen estadístico
    resumen = generar_resumen(resultado)

    # 4. Mostrar resultados en consola
    mostrar_resultados(resultado, resumen)

    # 5. Exportar resultados
    exportar_resultados(resultado, resumen, ARCHIVO_SALIDA)

    print("\n✅ Análisis completado exitosamente\n")
    print(f"💡 Tip: Revisa los archivos generados en la carpeta '{DIRECTORIO_RESULTADOS.name}'\n")


if __name__ == "__main__":
    main()
