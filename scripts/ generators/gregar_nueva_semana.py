"""
Script: Agregar Nueva Semana al Reporte de KPIs

Este script:
1. Lee la plantilla de KPIs existente
2. Identifica la última semana registrada
3. Calcula la siguiente semana (lunes a domingo)
4. Agrega una nueva columna con el formato correcto
5. Copia toda la estructura pero sin datos (vacía para llenar)

Autor: Sistema automatizado de KPIs
Fecha: 2025-11-18
"""

import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from datetime import datetime, timedelta
from pathlib import Path
import sys


def obtener_lunes_anterior():
    """
    Obtiene el lunes de la semana anterior.

    Returns:
        datetime: Fecha del lunes de la semana anterior
    """
    hoy = datetime.now()
    dias_desde_lunes = hoy.weekday()  # 0 = lunes, 6 = domingo

    # Calcular el lunes de esta semana
    lunes_esta_semana = hoy - timedelta(days=dias_desde_lunes)

    # Retroceder 7 días para obtener el lunes anterior
    lunes_anterior = lunes_esta_semana - timedelta(days=7)

    return lunes_anterior


def calcular_semana_siguiente(fecha_lunes_actual):
    """
    Calcula las fechas de la siguiente semana (lunes a domingo).

    Args:
        fecha_lunes_actual (datetime): Fecha del lunes actual

    Returns:
        tuple: (lunes_siguiente, domingo_siguiente)
    """
    lunes_siguiente = fecha_lunes_actual + timedelta(days=7)
    domingo_siguiente = lunes_siguiente + timedelta(days=6)

    return lunes_siguiente, domingo_siguiente


def obtener_numero_semana(fecha):
    """
    Obtiene el número de semana del año (formato ISO).

    Args:
        fecha (datetime): Fecha a consultar

    Returns:
        int: Número de semana
    """
    return fecha.isocalendar()[1]


def formatear_fecha(fecha):
    """
    Formatea una fecha en el formato usado en la plantilla.
    Ejemplo: "10 Oct"

    Args:
        fecha (datetime): Fecha a formatear

    Returns:
        str: Fecha formateada
    """
    meses = {
        1: 'Ene', 2: 'Feb', 3: 'Mar', 4: 'Abr',
        5: 'May', 6: 'Jun', 7: 'Jul', 8: 'Ago',
        9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dic'
    }

    dia = fecha.day
    mes = meses[fecha.month]

    return f"{dia} {mes}"


def copiar_formato_celda(celda_origen, celda_destino):
    """
    Copia el formato completo de una celda a otra (sin copiar el valor).

    Args:
        celda_origen: Celda de origen
        celda_destino: Celda de destino
    """
    from copy import copy

    if celda_origen.has_style:
        celda_destino.font = copy(celda_origen.font)
        celda_destino.border = copy(celda_origen.border)
        celda_destino.fill = copy(celda_origen.fill)
        celda_destino.number_format = celda_origen.number_format
        celda_destino.protection = copy(celda_origen.protection)
        celda_destino.alignment = copy(celda_origen.alignment)


def agregar_columna_semana(archivo_plantilla, archivo_salida=None):
    """
    Agrega una nueva columna con la siguiente semana al reporte.

    Args:
        archivo_plantilla (str): Ruta del archivo plantilla
        archivo_salida (str): Ruta del archivo de salida (opcional)
    """
    print("\n" + "=" * 80)
    print("🚀 AGREGANDO NUEVA COLUMNA DE SEMANA AL REPORTE")
    print("=" * 80 + "\n")

    # Cargar el archivo
    print(f"📂 Cargando plantilla: {archivo_plantilla}")
    wb = openpyxl.load_workbook(archivo_plantilla)
    ws = wb.active

    # Calcular fechas de la nueva semana
    print("📅 Calculando fechas de la nueva semana...")
    lunes = obtener_lunes_anterior()
    lunes_siguiente, domingo_siguiente = calcular_semana_siguiente(lunes)

    numero_semana = obtener_numero_semana(lunes_siguiente)

    # Formatear las fechas
    fecha_inicio_str = formatear_fecha(lunes_siguiente)
    fecha_fin_str = formatear_fecha(domingo_siguiente)

    print(f"✓ Nueva semana calculada:")
    print(f"  - Semana #{numero_semana}")
    print(f"  - Período: {fecha_inicio_str} - {fecha_fin_str}")
    print(f"  - Lunes: {lunes_siguiente.strftime('%Y-%m-%d')}")
    print(f"  - Domingo: {domingo_siguiente.strftime('%Y-%m-%d')}")

    # Identificar la columna donde agregar (asumimos que B es la última con datos)
    # La nueva columna será C
    columna_nueva = 3  # C

    print(f"\n📝 Agregando columna en posición C (columna {columna_nueva})...")

    # Insertar nueva columna
    ws.insert_cols(columna_nueva)

    # Configurar encabezado de la columna (Fila 1)
    celda_encabezado = ws.cell(row=1, column=columna_nueva)
    celda_encabezado.value = f"{fecha_inicio_str} - {fecha_fin_str}"
    celda_encabezado.font = Font(name='Arial', size=11, bold=True)
    celda_encabezado.alignment = Alignment(horizontal='center', vertical='center')

    # Configurar las celdas de "Semana X" (filas 2, 25, 33 según análisis)
    filas_semana = [2, 25, 33]
    texto_semana = f"Semana {numero_semana}\n{fecha_inicio_str} - {fecha_fin_str}"

    for fila in filas_semana:
        if fila <= ws.max_row:
            celda = ws.cell(row=fila, column=columna_nueva)
            celda.value = texto_semana
            celda.font = Font(name='Arial', size=10, bold=True)
            celda.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

            # Copiar formato de la celda anterior (columna B)
            celda_ref = ws.cell(row=fila, column=2)
            copiar_formato_celda(celda_ref, celda)

    print(f"✓ Encabezados configurados en filas: {filas_semana}")

    # Copiar formato de TODAS las celdas de la columna B a la columna C
    print("✓ Copiando formato de columna B a columna C...")
    for fila in range(1, ws.max_row + 1):
        celda_origen = ws.cell(row=fila, column=2)  # Columna B
        celda_destino = ws.cell(row=fila, column=columna_nueva)  # Columna C

        # Copiar formato (pero no el valor, excepto para las celdas especiales)
        copiar_formato_celda(celda_origen, celda_destino)

        # Solo mantener valores para las filas especiales (encabezados y semanas)
        if fila not in [1] + filas_semana:
            celda_destino.value = None  # Dejar vacía para llenar después

    # Dejar las demás celdas de la columna vacías (para llenar después)
    print("✓ Columna de datos lista para ser llenada")

    # Ajustar ancho de columna igual al de la columna B
    ancho_columna_b = ws.column_dimensions['B'].width
    letra_columna_nueva = openpyxl.utils.get_column_letter(columna_nueva)
    ws.column_dimensions[letra_columna_nueva].width = ancho_columna_b if ancho_columna_b else 18

    print(f"✓ Ancho de columna ajustado: {ancho_columna_b if ancho_columna_b else 18}")

    # Guardar el archivo
    if archivo_salida is None:
        # Generar nombre con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo_salida = f"KPIS_con_nueva_semana_{timestamp}.xlsx"

    print(f"\n💾 Guardando archivo: {archivo_salida}")
    wb.save(archivo_salida)

    print("\n" + "=" * 80)
    print("✅ PROCESO COMPLETADO EXITOSAMENTE")
    print("=" * 80)
    print(f"\n📊 Resumen:")
    print(f"  - Archivo generado: {archivo_salida}")
    print(f"  - Nueva semana: Semana {numero_semana}")
    print(f"  - Período: {fecha_inicio_str} - {fecha_fin_str}")
    print(f"  - Columna agregada: C")
    print(f"  - Estado: Lista para llenar datos")
    print("\n")

    return archivo_salida


def main():
    """
    Función principal.
    """
    ARCHIVO_PLANTILLA = Path(r'C:\Users\cuvil\PycharmProjects\KPIS\templates\KPIS-3Nov-10Nov.xlsx')
    DIRECTORIO_OUTPUT = Path(r'C:\Users\cuvil\PycharmProjects\KPIS\output')
    DIRECTORIO_RAIZ = Path(r'C:\Users\cuvil\PycharmProjects\KPIS')

    # Crear directorio de salida si no existe
    DIRECTORIO_OUTPUT.mkdir(parents=True, exist_ok=True)

    # Generar nombre de archivo de salida
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ARCHIVO_SALIDA = DIRECTORIO_OUTPUT / f"KPIS_nueva_semana_{timestamp}.xlsx"

    print("\n" + "=" * 80)
    print("📊 SISTEMA DE GENERACIÓN DE REPORTES KPI")
    print("=" * 80)
    print(f"\n📂 Directorio de trabajo: {DIRECTORIO_RAIZ}")
    print(f"📄 Plantilla: {ARCHIVO_PLANTILLA.name}")
    print(f"💾 Salida: {DIRECTORIO_OUTPUT}")

    # Verificar que existe la plantilla
    if not ARCHIVO_PLANTILLA.exists():
        print(f"\n❌ ERROR: No se encontró la plantilla en {ARCHIVO_PLANTILLA}")
        print(f"   Ruta completa buscada: {ARCHIVO_PLANTILLA.absolute()}")
        print(f"\n💡 Solución:")
        print(f"   1. Verifica que el archivo existe en: {DIRECTORIO_RAIZ}/templates/")
        print(f"   2. El archivo debe llamarse: KPIS-3Nov-10Nov.xlsx")
        print(f"   3. Verifica que estás ejecutando desde la raíz del proyecto")
        sys.exit(1)

    # Agregar columna de semana
    archivo_generado = agregar_columna_semana(str(ARCHIVO_PLANTILLA), str(ARCHIVO_SALIDA))

    print(f"💡 Siguiente paso: Ejecutar scripts para llenar los datos de la semana")
    print(f"💡 El archivo está listo en: {archivo_generado}\n")


if __name__ == "__main__":
    main()