#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Utilidad para generar un archivo Excel con el catálogo de tratamientos
y cargar datos desde Excel a VITALIX
"""

import pandas as pd
from pathlib import Path

# ============================================================================
# CATÁLOGO EMBEBIDO
# ============================================================================

CATALOGO_DATOS = {
    "Tratamiento": [
        "Depilación Láser Soprano",
        "Limpieza Facial Profunda",
        "Criolipólisis Plana",
        "Peeling Químico",
        "Combo Full Relax"
    ],
    "Categoría": [
        "Corporal",
        "Facial",
        "Reductor",
        "Facial",
        "Combo"
    ],
    "Beneficio Principal": [
        "Piel suave y eliminación definitiva del vello desde la primera sesión.",
        "Eliminación de impurezas y puntos negros para un rostro radiante.",
        "Reducción de grasa localizada mediante frío sin cirugías.",
        "Renovación celular profunda para eliminar manchas y marcas.",
        "Masaje descontracturante + hidratación facial de cortesía."
    ],
    "Precio (Ref)": [
        "$15.000",
        "$8.500",
        "$22.000",
        "$12.000",
        "$18.500"
    ],
    "Instrucción / Requisito": [
        "Venir con la zona rasurada y sin cremas ni desodorante.",
        "Evitá usar maquillaje las 4 horas posteriores al tratamiento.",
        "Es fundamental beber 2 litros de agua después de la aplicación.",
        "Uso obligatorio de protector solar factor 50+ después del proceso.",
        "Disponé de 90 minutos de tranquilidad absoluta para vos."
    ],
    "Pregunta de Cierre": [
        "¿Querés que te reserve un turno para tu prueba de piel gratuita?",
        "¿Preferís turno por la mañana o por la tarde para tu limpieza?",
        "¿Buscás reducir abdomen o la zona de piernas en esta sesión?",
        "¡Solo nos quedan dos cupos esta semana! ¿Te anoto en uno?",
        "¿Te gustaría regalarte este momento de bienestar hoy mismo?"
    ],
    "Keywords": [
        "vello, pelos, depilación, laser, suave, corporal",
        "puntos negros, granitos, impurezas, facial, limpieza, radiante",
        "grasa, abdomen, piernas, reductor, criolipólisis, adelgazar",
        "manchas, marcas, peeling, renovación, facial, rejuvenecimiento",
        "relax, masaje, descontractura, hidratación, combo, bienestar"
    ]
}

# ============================================================================
# FUNCIONES UTILITARIAS
# ============================================================================

def generar_excel_catalogo(archivo_salida: str = "catalogo_vitalix.xlsx"):
    """
    Genera un archivo Excel con el catálogo de tratamientos.
    Útil para que lo copyes y pegues en tu sistema de gestión.
    """
    df = pd.DataFrame(CATALOGO_DATOS)
    
    # Crear writer de Excel con formato
    with pd.ExcelWriter(archivo_salida, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Catálogo', index=False)
        
        # Ajustar ancho de columnas
        worksheet = writer.sheets['Catálogo']
        for idx, col in enumerate(df.columns, 1):
            max_length = max(
                df[col].astype(str).map(len).max(),
                len(col)
            )
            worksheet.column_dimensions[chr(64 + idx)].width = min(max_length + 2, 50)
    
    print(f"✅ Archivo generado: {archivo_salida}")
    return archivo_salida

def cargar_excel_catalogo(archivo_entrada: str) -> dict:
    """
    Carga un archivo Excel y convierte a formato compatible con VITALIX.
    
    Parámetros:
        archivo_entrada: Ruta al archivo Excel
    
    Retorna:
        Lista de diccionarios con tratamientos
    """
    if not Path(archivo_entrada).exists():
        print(f"❌ Archivo no encontrado: {archivo_entrada}")
        return []
    
    df = pd.read_excel(archivo_entrada, sheet_name='Catálogo')
    
    tratamientos = []
    for idx, row in df.iterrows():
        tratamiento = {
            "id": idx + 1,
            "nombre": row.get("Tratamiento", ""),
            "categoria": row.get("Categoría", ""),
            "beneficio": row.get("Beneficio Principal", ""),
            "precio": row.get("Precio (Ref)", ""),
            "instruccion": row.get("Instrucción / Requisito", ""),
            "pregunta_cierre": row.get("Pregunta de Cierre", ""),
            "keywords": row.get("Keywords", "")
        }
        tratamientos.append(tratamiento)
    
    print(f"✅ {len(tratamientos)} tratamientos cargados desde Excel")
    return tratamientos

def mostrar_catalogo():
    """
    Muestra el catálogo actual en formato tabla.
    """
    df = pd.DataFrame(CATALOGO_DATOS)
    print("\n" + "="*100)
    print("CATÁLOGO VITALIX - MD ESTÉTICA")
    print("="*100)
    print(df.to_string(index=False))
    print("="*100 + "\n")

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import sys
    
    print("╔════════════════════════════════════════════════════════╗")
    print("║    VITALIX - Generador de Catálogo Excel              ║")
    print("╚════════════════════════════════════════════════════════╝\n")
    
    if len(sys.argv) > 1:
        comando = sys.argv[1]
        
        if comando == "--generar":
            archivo = sys.argv[2] if len(sys.argv) > 2 else "catalogo_vitalix.xlsx"
            generar_excel_catalogo(archivo)
        
        elif comando == "--cargar":
            archivo = sys.argv[2] if len(sys.argv) > 2 else "catalogo_vitalix.xlsx"
            tratamientos = cargar_excel_catalogo(archivo)
            for t in tratamientos:
                print(f"  • {t['nombre']} ({t['precio']})")
        
        elif comando == "--mostrar":
            mostrar_catalogo()
        
        else:
            print(f"Comando desconocido: {comando}")
    else:
        # Mostrar menú
        print("Uso:")
        print("  python catalogo_utils.py --generar [archivo.xlsx]  # Generar archivo Excel")
        print("  python catalogo_utils.py --cargar [archivo.xlsx]   # Cargar datos desde Excel")
        print("  python catalogo_utils.py --mostrar                 # Mostrar catálogo actual\n")
        
        mostrar_catalogo()
