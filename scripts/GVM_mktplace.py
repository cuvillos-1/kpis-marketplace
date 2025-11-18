"""
KPI: GVM por Marketplace (Gross Merchandise Value)

Este script analiza:
1. Número de partidas (renglones) por marketplace
2. Valor total de ventas (totalSale) por marketplace

Autor: Generado automáticamente
Fecha: 2025-11-18
Versión: PyCharm (con rutas relativas)
"""

import pandas as pd
import sys
from pathlib import Path


def cargar_datos(ruta_archivo):
    """
    Carga el archivo CSV de pedidos.

    Args:
        ruta_archivo (str): Ruta al archivo CSV

    Returns:
        pd.DataFrame: DataFrame con los datos cargados
    """
    try:
        ruta = Path(ruta_archivo)

        if not ruta.exists():
            print(f"✗ Error: No se encontró el archivo {ruta}")
            print(f"✗ Ruta absoluta buscada: {ruta.absolute()}")
            sys.exit(1)

        df = pd.read_csv(ruta)
        print(f"✓ Archivo cargado exitosamente: {len(df):,} registros")
        return df
    except Exception as e:
        print(f"✗ Error al cargar el archivo: {e}")
        sys.exit(1)


def calcular_gvm_por_marketplace(df):
    """
    Calcula el GVM (partidas y valor total) por marketplace.

    Args:
        df (pd.DataFrame): DataFrame con los datos de pedidos

    Returns:
        pd.DataFrame: DataFrame con las métricas por marketplace
    """
    print("\n⏳ Calculando GVM por marketplace...")

    # Agrupar por marketplace y calcular métricas
    resultado = df.groupby('marketplace').agg(
        Partidas=('marketplace', 'count'),  # Contar renglones (partidas)
        Venta_Total=('totalSale', 'sum')  # Sumar totalSale
    ).reset_index()

    # Renombrar columna
    resultado.columns = ['Marketplace', 'Partidas', 'Venta_Total']

    # Calcular venta promedio por partida
    resultado['Venta_Promedio_Partida'] = resultado['Venta_Total'] / resultado['Partidas']

    # Ordenar por venta total descendente
    resultado = resultado.sort_values('Venta_Total', ascending=False)

    # Calcular porcentaje del total
    total_ventas = resultado['Venta_Total'].sum()
    resultado['Porcentaje_Ventas'] = (resultado['Venta_Total'] / total_ventas * 100)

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
        'total_partidas': int(resultado['Partidas'].sum()),
        'total_ventas': float(resultado['Venta_Total'].sum()),
        'marketplace_mayor_ventas': resultado.iloc[0]['Marketplace'],
        'ventas_mayor_marketplace': float(resultado.iloc[0]['Venta_Total']),
        'marketplace_menor_ventas': resultado.iloc[-1]['Marketplace'],
        'ventas_menor_marketplace': float(resultado.iloc[-1]['Venta_Total']),
        'promedio_ventas_marketplace': float(resultado['Venta_Total'].mean()),
        'promedio_partidas_marketplace': float(resultado['Partidas'].mean()),
        'venta_promedio_por_partida_global': float(resultado['Venta_Total'].sum() / resultado['Partidas'].sum())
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
        f.write("=" * 70 + "\n")
        f.write("RESUMEN: GVM POR MARKETPLACE\n")
        f.write("=" * 70 + "\n\n")
        f.write("📊 MÉTRICAS GLOBALES\n")
        f.write("-" * 70 + "\n")
        f.write(f"Total de marketplaces:              {resumen['total_marketplaces']}\n")
        f.write(f"Total de partidas:                  {resumen['total_partidas']:,}\n")
        f.write(f"Total de ventas:                    ${resumen['total_ventas']:,.2f}\n")
        f.write(f"Promedio de ventas por marketplace: ${resumen['promedio_ventas_marketplace']:,.2f}\n")
        f.write(f"Promedio de partidas por marketplace: {resumen['promedio_partidas_marketplace']:,.1f}\n")
        f.write(f"Venta promedio por partida (global): ${resumen['venta_promedio_por_partida_global']:,.2f}\n")

        f.write("\n🏆 TOP & BOTTOM MARKETPLACES\n")
        f.write("-" * 70 + "\n")
        f.write(f"Mayor ventas: {resumen['marketplace_mayor_ventas']} - ${resumen['ventas_mayor_marketplace']:,.2f}\n")
        f.write(f"Menor ventas: {resumen['marketplace_menor_ventas']} - ${resumen['ventas_menor_marketplace']:,.2f}\n")

        f.write("\n" + "=" * 70 + "\n")
        f.write("DETALLE POR MARKETPLACE\n")
        f.write("=" * 70 + "\n\n")
        f.write(
            f"{'Marketplace':>12} | {'Partidas':>10} | {'Venta Total':>15} | {'Venta/Partida':>15} | {'% Total':>8}\n")
        f.write("-" * 70 + "\n")

        # Agregar tabla de resultados
        for idx, row in resultado.iterrows():
            f.write(f"{row['Marketplace']:>12} | "
                    f"{int(row['Partidas']):>10,} | "
                    f"${row['Venta_Total']:>14,.2f} | "
                    f"${row['Venta_Promedio_Partida']:>14,.2f} | "
                    f"{row['Porcentaje_Ventas']:>7.2f}%\n")

    print(f"✓ Resumen exportado a: {archivo_resumen}")


def mostrar_resultados(resultado, resumen):
    """
    Muestra los resultados en consola de forma formateada.

    Args:
        resultado (pd.DataFrame): DataFrame con los resultados
        resumen (dict): Diccionario con el resumen estadístico
    """
    print("\n" + "=" * 80)
    print("💰 KPI: GVM POR MARKETPLACE (Gross Merchandise Value)")
    print("=" * 80)

    print("\n📊 MÉTRICAS GLOBALES")
    print("-" * 80)
    print(f"🏪 Total de marketplaces:              {resumen['total_marketplaces']}")
    print(f"📦 Total de partidas:                  {resumen['total_partidas']:,}")
    print(f"💵 Total de ventas:                    ${resumen['total_ventas']:,.2f}")
    print(f"📈 Promedio de ventas por marketplace: ${resumen['promedio_ventas_marketplace']:,.2f}")
    print(f"📊 Promedio de partidas por marketplace: {resumen['promedio_partidas_marketplace']:,.1f}")
    print(f"💰 Venta promedio por partida (global): ${resumen['venta_promedio_por_partida_global']:,.2f}")

    print("\n🏆 TOP MARKETPLACES POR VENTAS")
    print("-" * 80)
    print(f"{'Marketplace':>12} | {'Partidas':>10} | {'Venta Total':>15} | {'Venta/Partida':>15} | {'% Total':>8}")
    print("-" * 80)

    for idx, row in resultado.head(10).iterrows():  # Top 10
        # Barra visual proporcional al porcentaje
        barra_length = int(row['Porcentaje_Ventas'] / 2)
        barra = "█" * barra_length

        print(f"{row['Marketplace']:>12} | "
              f"{int(row['Partidas']):>10,} | "
              f"${row['Venta_Total']:>14,.2f} | "
              f"${row['Venta_Promedio_Partida']:>14,.2f} | "
              f"{row['Porcentaje_Ventas']:>7.2f}% {barra}")

    print("\n" + "=" * 80)
    print("📈 RESUMEN DE RANKINGS")
    print("=" * 80)
    print(f"🥇 Mayor ventas: {resumen['marketplace_mayor_ventas']} - ${resumen['ventas_mayor_marketplace']:,.2f}")
    print(f"🥉 Menor ventas: {resumen['marketplace_menor_ventas']} - ${resumen['ventas_menor_marketplace']:,.2f}")
    print("=" * 80 + "\n")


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
    ARCHIVO_SALIDA = DIRECTORIO_RESULTADOS / 'gvm_por_marketplace.csv'

    # ============================================================================

    print("\n" + "=" * 80)
    print("🚀 INICIANDO ANÁLISIS DE GVM POR MARKETPLACE")
    print("=" * 80)
    print(f"\n📂 Directorio de trabajo: {DIRECTORIO_ACTUAL.parent}")
    print(f"📄 Archivo de entrada: {ARCHIVO_ENTRADA.name}")
    print(f"💾 Directorio de salida: {DIRECTORIO_RESULTADOS}\n")

    # 1. Cargar datos
    df = cargar_datos(ARCHIVO_ENTRADA)

    # 2. Calcular GVM por marketplace
    resultado = calcular_gvm_por_marketplace(df)

    # 3. Generar resumen estadístico
    resumen = generar_resumen(resultado)

    # 4. Mostrar resultados en consola
    mostrar_resultados(resultado, resumen)

    # 5. Exportar resultados
    exportar_resultados(resultado, resumen, ARCHIVO_SALIDA)

    print("\n✅ Análisis de GVM completado exitosamente\n")
    print(f"💡 Tip: Revisa los archivos generados en la carpeta '{DIRECTORIO_RESULTADOS.name}'\n")


if __name__ == "__main__":
    main()