"""
SCRIPT PRINCIPAL - Ejecutor de KPIs en Secuencia

Este script ejecuta todos los análisis de KPIs en orden:
1. Sellers distintos por marketplace
2. GVM por marketplace (Gross Merchandise Value)

Autor: Generado automáticamente
Fecha: 2025-11-18
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime
import time


class ColoresTerminal:
    """Colores para la terminal (compatibilidad multiplataforma)"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def imprimir_banner(titulo, ancho=80):
    """Imprime un banner decorativo"""
    print("\n" + "=" * ancho)
    print(f"{ColoresTerminal.BOLD}{ColoresTerminal.OKCYAN}{titulo.center(ancho)}{ColoresTerminal.ENDC}")
    print("=" * ancho + "\n")


def imprimir_seccion(titulo):
    """Imprime un título de sección"""
    print(f"\n{ColoresTerminal.BOLD}{ColoresTerminal.OKBLUE}{'▶ ' + titulo}{ColoresTerminal.ENDC}")
    print("-" * 60)


def ejecutar_script(nombre_script, descripcion):
    """
    Ejecuta un script de Python y maneja errores.

    Args:
        nombre_script (str): Nombre del archivo .py a ejecutar
        descripcion (str): Descripción del análisis

    Returns:
        tuple: (exito: bool, tiempo_ejecucion: float)
    """
    ruta_script = Path(__file__).parent / nombre_script

    if not ruta_script.exists():
        print(f"{ColoresTerminal.FAIL}✗ Error: No se encontró el script '{nombre_script}'{ColoresTerminal.ENDC}")
        print(f"  Ruta buscada: {ruta_script}")
        return False, 0

    print(f"\n{ColoresTerminal.OKGREEN}🚀 Ejecutando: {descripcion}{ColoresTerminal.ENDC}")
    print(f"   Script: {nombre_script}")
    print(f"   Iniciando a las {datetime.now().strftime('%H:%M:%S')}")
    print("-" * 60)

    tiempo_inicio = time.time()

    try:
        # Ejecutar el script como subproceso
        resultado = subprocess.run(
            [sys.executable, str(ruta_script)],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )

        tiempo_fin = time.time()
        tiempo_ejecucion = tiempo_fin - tiempo_inicio

        # Mostrar la salida del script
        if resultado.stdout:
            print(resultado.stdout)

        # Verificar si hubo errores
        if resultado.returncode != 0:
            print(f"\n{ColoresTerminal.FAIL}✗ Error al ejecutar el script{ColoresTerminal.ENDC}")
            if resultado.stderr:
                print(f"{ColoresTerminal.FAIL}Error:{ColoresTerminal.ENDC}")
                print(resultado.stderr)
            return False, tiempo_ejecucion

        print(
            f"\n{ColoresTerminal.OKGREEN}✓ Script completado exitosamente en {tiempo_ejecucion:.2f} segundos{ColoresTerminal.ENDC}")
        return True, tiempo_ejecucion

    except Exception as e:
        tiempo_fin = time.time()
        tiempo_ejecucion = tiempo_fin - tiempo_inicio
        print(f"\n{ColoresTerminal.FAIL}✗ Error inesperado: {e}{ColoresTerminal.ENDC}")
        return False, tiempo_ejecucion


def generar_reporte_final(resultados, tiempo_total):
    """
    Genera un reporte final de todos los análisis ejecutados.

    Args:
        resultados (list): Lista de tuplas (nombre, exito, tiempo)
        tiempo_total (float): Tiempo total de ejecución
    """
    imprimir_banner("📊 REPORTE FINAL DE EJECUCIÓN")

    exitosos = sum(1 for _, exito, _ in resultados if exito)
    fallidos = len(resultados) - exitosos

    print(f"Total de scripts ejecutados: {len(resultados)}")
    print(f"{ColoresTerminal.OKGREEN}✓ Exitosos: {exitosos}{ColoresTerminal.ENDC}")
    if fallidos > 0:
        print(f"{ColoresTerminal.FAIL}✗ Fallidos: {fallidos}{ColoresTerminal.ENDC}")
    print(f"\n⏱️  Tiempo total de ejecución: {tiempo_total:.2f} segundos")

    print("\n" + "-" * 60)
    print("Detalle de ejecuciones:")
    print("-" * 60)

    for i, (nombre, exito, tiempo) in enumerate(resultados, 1):
        estado = f"{ColoresTerminal.OKGREEN}✓{ColoresTerminal.ENDC}" if exito else f"{ColoresTerminal.FAIL}✗{ColoresTerminal.ENDC}"
        print(f"{i}. {estado} {nombre:<45} | {tiempo:>6.2f}s")

    print("=" * 60)

    # Guardar reporte en archivo
    directorio_resultados = Path(__file__).parent.parent / 'resultados'
    directorio_resultados.mkdir(parents=True, exist_ok=True)

    archivo_reporte = directorio_resultados / f"reporte_ejecucion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    with open(archivo_reporte, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("REPORTE FINAL DE EJECUCIÓN DE KPIs\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Fecha y hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total de scripts: {len(resultados)}\n")
        f.write(f"Exitosos: {exitosos}\n")
        f.write(f"Fallidos: {fallidos}\n")
        f.write(f"Tiempo total: {tiempo_total:.2f} segundos\n\n")
        f.write("-" * 60 + "\n")
        f.write("DETALLE DE EJECUCIONES\n")
        f.write("-" * 60 + "\n\n")

        for i, (nombre, exito, tiempo) in enumerate(resultados, 1):
            estado = "✓ EXITOSO" if exito else "✗ FALLIDO"
            f.write(f"{i}. {estado} | {nombre:<45} | {tiempo:>6.2f}s\n")

    print(f"\n💾 Reporte guardado en: {archivo_reporte.name}\n")


def main():
    """
    Función principal que ejecuta todos los scripts de KPIs en secuencia.
    """
    # ============================================================================
    # CONFIGURACIÓN DE SCRIPTS A EJECUTAR
    # ============================================================================

    scripts_a_ejecutar = [
        {
            'archivo': 'kpi_sellers_por_marketplace.py',
            'descripcion': 'Análisis de Sellers Distintos por Marketplace'
        },
        {
            'archivo': 'GVM_mktplace.py',
            'descripcion': 'Análisis de GVM por Marketplace (Gross Merchandise Value)'
        }
        # Aquí puedes agregar más scripts en el futuro:
        # {
        #     'archivo': 'kpi_otro_analisis.py',
        #     'descripcion': 'Descripción del análisis'
        # },
    ]

    # ============================================================================

    imprimir_banner("🚀 SISTEMA DE ANÁLISIS DE KPIs - EJECUCIÓN AUTOMÁTICA")

    print(f"📅 Fecha: {datetime.now().strftime('%Y-%m-%d')}")
    print(f"⏰ Hora de inicio: {datetime.now().strftime('%H:%M:%S')}")
    print(f"📊 Scripts a ejecutar: {len(scripts_a_ejecutar)}")
    print(f"📂 Directorio de trabajo: {Path(__file__).parent.parent}")

    input(f"\n{ColoresTerminal.WARNING}Presiona ENTER para comenzar...{ColoresTerminal.ENDC}")

    # Ejecutar todos los scripts
    tiempo_inicio_total = time.time()
    resultados = []

    for i, script_info in enumerate(scripts_a_ejecutar, 1):
        imprimir_seccion(f"PASO {i}/{len(scripts_a_ejecutar)}")

        exito, tiempo = ejecutar_script(
            script_info['archivo'],
            script_info['descripcion']
        )

        resultados.append((script_info['descripcion'], exito, tiempo))

        # Pausa entre scripts (excepto en el último)
        if i < len(scripts_a_ejecutar):
            print(f"\n{ColoresTerminal.OKCYAN}⏸️  Preparando siguiente análisis...{ColoresTerminal.ENDC}")
            time.sleep(1)

    tiempo_total = time.time() - tiempo_inicio_total

    # Generar reporte final
    generar_reporte_final(resultados, tiempo_total)

    # Mensaje final
    exitosos = sum(1 for _, exito, _ in resultados if exito)

    if exitosos == len(scripts_a_ejecutar):
        print(
            f"\n{ColoresTerminal.OKGREEN}{ColoresTerminal.BOLD}🎉 ¡Todos los análisis se completaron exitosamente!{ColoresTerminal.ENDC}")
    else:
        print(
            f"\n{ColoresTerminal.WARNING}⚠️  Algunos análisis presentaron errores. Revisa el reporte para más detalles.{ColoresTerminal.ENDC}")

    print(f"\n💡 Los resultados están disponibles en la carpeta 'resultados/'\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{ColoresTerminal.WARNING}⚠️  Ejecución interrumpida por el usuario{ColoresTerminal.ENDC}")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{ColoresTerminal.FAIL}✗ Error crítico: {e}{ColoresTerminal.ENDC}")
        sys.exit(1)

