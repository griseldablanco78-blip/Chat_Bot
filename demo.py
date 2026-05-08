#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DEMO Script - Ejecuta todo lo que necesitás ver VITALIX funcionando
"""

import subprocess
import sys
import time
import webbrowser
from pathlib import Path

def main():
    print("""
╔════════════════════════════════════════════════════════════════╗
║            VITALIX PoC - DEMO INTERACTIVA                     ║
║              Elige qué deseas probar                          ║
╚════════════════════════════════════════════════════════════════╝
""")
    
    opciones = {
        "1": {
            "nombre": "Chat Local (Sin WebSocket)",
            "descripcion": "Prueba VITALIX por consola",
            "comando": ["python", "vitalix_poc.py"],
            "info": "✅ Más rápido, no requiere servidor externo"
        },
        "2": {
            "nombre": "Test Automático Local",
            "descripcion": "Ejecuta 5 pruebas predefinidas",
            "comando": ["python", "vitalix_poc.py", "--test"],
            "info": "✅ Verifica que VITALIX funciona correctamente"
        },
        "3": {
            "nombre": "Chat WebSocket por Consola",
            "descripcion": "Cliente Python conectado a servidor",
            "prerequisito": "Requiere: python vitalix_server.py en otra terminal",
            "comando": ["python", "vitalix_client.py"],
            "info": "✅ Chat en tiempo real, ideal para testing"
        },
        "4": {
            "nombre": "Test WebSocket Automático",
            "descripcion": "Tests del cliente WebSocket",
            "prerequisito": "Requiere: python vitalix_server.py en otra terminal",
            "comando": ["python", "vitalix_client.py", "--test"],
            "info": "✅ Verifica toda la cadena WebSocket"
        },
        "5": {
            "nombre": "Abrir Chat en Navegador",
            "descripcion": "Interfaz web bonita",
            "prerequisito": "Requiere: python vitalix_server.py en otra terminal",
            "archivo": "chat.html",
            "info": "✅ Mejor interfaz para demostración"
        },
        "6": {
            "nombre": "Ver Catálogo",
            "descripcion": "Listar todos los tratamientos",
            "comando": ["python", "catalogo_utils.py", "--mostrar"],
            "info": "✅ Muestra el catálogo actual"
        },
        "7": {
            "nombre": "Instalar/Actualizar Dependencias",
            "descripcion": "pip install -r requirements.txt",
            "comando": ["pip", "install", "-r", "requirements.txt"],
            "info": "✅ Necesario antes de usar VITALIX"
        },
        "0": {
            "nombre": "Salir",
            "descripcion": "Terminar la demo"
        }
    }
    
    while True:
        print("\n" + "="*64)
        print("OPCIONES DISPONIBLES:")
        print("="*64)
        
        for key, opcion in opciones.items():
            print(f"\n  {key}. {opcion['nombre']}")
            print(f"     {opcion['descripcion']}")
            if 'info' in opcion:
                print(f"     {opcion['info']}")
            if 'prerequisito' in opcion:
                print(f"     ⚠️  {opcion['prerequisito']}")
        
        print("\n" + "-"*64)
        eleccion = input("Elige opción [0-7]: ").strip()
        
        if eleccion not in opciones:
            print("❌ Opción inválida")
            continue
        
        if eleccion == "0":
            print("\n👋 ¡Hasta pronto!")
            break
        
        opcion = opciones[eleccion]
        
        print(f"\n🚀 Iniciando: {opcion['nombre']}")
        print("="*64)
        
        try:
            if "comando" in opcion:
                # Ejecutar comando
                subprocess.run(opcion["comando"], check=False)
            
            elif "archivo" in opcion:
                # Abrir archivo
                archivo = Path(opcion["archivo"])
                if archivo.exists():
                    # Convertir a URI file://
                    uri = archivo.resolve().as_uri()
                    print(f"📂 Abriendo: {uri}")
                    webbrowser.open(uri)
                    print("\n💡 El navegador se abrió en segundo plano")
                    print("   Nota: Requiere que el servidor esté corriendo:")
                    print("   python vitalix_server.py")
                else:
                    print(f"❌ Archivo no encontrado: {opcion['archivo']}")
        
        except FileNotFoundError:
            print(f"❌ Error: Comando no encontrado")
        except KeyboardInterrupt:
            print("\n⏹️  Interrumpido por usuario")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        input("\n✅ Presiona Enter para continuar...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Demo terminada")
        sys.exit(0)
