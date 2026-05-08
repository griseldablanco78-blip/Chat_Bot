#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de inicio rápido para VITALIX Agenda
Inicia el servidor web con todas las funcionalidades
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def verificar_dependencias():
    """Verifica que las dependencias estén instaladas"""
    try:
        import fastapi
        import uvicorn
        import google.api_core
        import pytz
        import jinja2
        print("✅ Dependencias verificadas")
        return True
    except ImportError as e:
        print(f"❌ Dependencia faltante: {e}")
        print("Ejecuta: pip install -r requirements.txt")
        return False

def verificar_archivos():
    """Verifica que los archivos necesarios existan"""
    archivos_requeridos = [
        'agenda_server.py',
        'agenda_vitalix.py',
        'google_calendar_integration.py',
        'templates/cliente_agendar.html',
        'templates/empleados_panel.html',
        'templates/admin_panel.html'
    ]

    faltantes = []
    for archivo in archivos_requeridos:
        if not Path(archivo).exists():
            faltantes.append(archivo)

    if faltantes:
        print(f"❌ Archivos faltantes: {', '.join(faltantes)}")
        return False

    print("✅ Archivos verificados")
    return True

def configurar_google_calendar():
    """Pregunta si quiere configurar Google Calendar"""
    print("\n🔗 CONFIGURACIÓN GOOGLE CALENDAR")
    print("-" * 40)
    print("¿Quieres integrar Google Calendar? (Recomendado)")
    print("Esto permitirá sincronizar citas automáticamente.")
    print()

    if Path('credentials.json').exists():
        print("✅ Archivo credentials.json encontrado")
        respuesta = input("¿Usar configuración existente? (s/n): ").strip().lower()
        if respuesta == 's':
            return True

    respuesta = input("¿Configurar Google Calendar ahora? (s/n): ").strip().lower()
    if respuesta != 's':
        print("ℹ️  Google Calendar omitido. Puedes configurarlo después.")
        return False

    print("\n📋 INSTRUCCIONES:")
    print("1. Ve a https://console.cloud.google.com/")
    print("2. Crea un proyecto o selecciona uno existente")
    print("3. Habilita la Google Calendar API")
    print("4. Crea credenciales OAuth 2.0 (Desktop application)")
    print("5. Descarga el archivo JSON como 'credentials.json'")
    print("6. Coloca el archivo en esta carpeta")
    print()

    input("Presiona Enter cuando hayas completado los pasos...")
    return Path('credentials.json').exists()

def iniciar_servidor():
    """Inicia el servidor web"""
    print("\n🚀 INICIANDO SERVIDOR VITALIX AGENDA")
    print("=" * 50)

    try:
        # Importar y ejecutar el servidor
        from agenda_server import app, inicializar_sistema
        import uvicorn

        # Inicializar sistema
        inicializar_sistema()

        print("🌐 Servidor iniciado correctamente!")
        print("\n📍 ACCEDE A:")
        print("   📅 Agendar cita (clientes): http://localhost:8001/")
        print("   👥 Panel empleados:        http://localhost:8001/empleados")
        print("   ⚙️  Panel administración:  http://localhost:8001/admin")
        print("   📚 API Documentation:      http://localhost:8001/docs")
        print("\n🛑 Presiona Ctrl+C para detener el servidor")
        print("=" * 50)

        # Iniciar servidor
        uvicorn.run(app, host="0.0.0.0", port=8001)

    except KeyboardInterrupt:
        print("\n\n⏹️  Servidor detenido por el usuario")
    except Exception as e:
        print(f"\n❌ Error iniciando servidor: {e}")
        return False

    return True

def mostrar_menu():
    """Muestra el menú principal"""
    print("💆 VITALIX AGENDA - INICIO RÁPIDO")
    print("=" * 50)
    print("Sistema completo de agendamiento con Google Calendar")
    print("=" * 50)

def main():
    """Función principal"""
    mostrar_menu()

    # Verificaciones iniciales
    if not verificar_dependencias():
        return False

    if not verificar_archivos():
        return False

    # Configuración opcional
    google_configurado = configurar_google_calendar()

    # Iniciar servidor
    if google_configurado:
        print("\n✅ Google Calendar configurado - Citas se sincronizarán automáticamente")
    else:
        print("\n⚠️  Google Calendar no configurado - Funcionalidad limitada")

    return iniciar_servidor()

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        sys.exit(1)