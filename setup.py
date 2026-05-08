#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup interactivo para VITALIX
Guía paso a paso
"""

import os
import sys
import subprocess
from pathlib import Path

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\n✏️  Presiona Enter para continuar...")

def header(titulo):
    clear_screen()
    print("╔" + "═"*62 + "╗")
    print("║ " + titulo.center(60) + " ║")
    print("╚" + "═"*62 + "╝\n")

def main():
    header("VITALIX - Setup Asistido")
    
    print("""
Hola! 👋 Te guiaré a través del setup de VITALIX.

Este proceso tardará ~5 minutos e incluye:
✅ Verificar Python
✅ Instalar dependencias
✅ Configurar OpenAI API
✅ Ejecutar tests
✅ Abrirte opciones de uso

¿Deseas continuar? (s/n)
""")
    
    respuesta = input("> ").strip().lower()
    if respuesta != "s":
        print("👋 Setup cancelado")
        return

    # ================================================================
    # 1. VERIFICAR PYTHON
    # ================================================================
    
    header("Paso 1: Verificar Python")
    
    try:
        version = subprocess.check_output(["python", "--version"], text=True)
        print(f"✅ Python encontrado: {version.strip()}")
    except FileNotFoundError:
        print("❌ Python no está instalado o no está en el PATH")
        print("\nDescarga desde: https://www.python.org/downloads/")
        return
    
    pause()

    # ================================================================
    # 2. INSTALAR DEPENDENCIAS
    # ================================================================
    
    header("Paso 2: Instalar Dependencias")
    
    print("🔄 Actualizando pip...")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    print("🔄 Instalando dependencias de VITALIX...")
    print("   (Esto puede tardar 1-2 minutos)\n")
    
    resultado = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                              capture_output=True, text=True)
    
    if resultado.returncode == 0:
        print("✅ Dependencias instaladas correctamente")
    else:
        print("❌ Error instalando dependencias:")
        print(resultado.stderr)
        print("\nIntenta manualmente:")
        print("python -m pip install -r requirements.txt")
        return
    
    pause()

    # ================================================================
    # 3. CONFIGURAR OPENAI API
    # ================================================================
    
    header("Paso 3: Configurar OpenAI API Key")
    
    print("""
Necesitamos tu API Key de OpenAI para que VITALIX funcione.

1. Ve a: https://platform.openai.com/api-keys
2. Crea una nueva API Key
3. Cópiala (formato: sk-...)

⚠️  Nota: Ten cuidado de no compartirla ni commitearla a Git
""")
    
    api_key = input("Pega tu API Key (o presiona Enter para saltar): ").strip()
    
    if api_key:
        if api_key.startswith("sk-"):
            # Crear .env file
            with open(".env", "w") as f:
                f.write(f"OPENAI_API_KEY={api_key}\n")
            
            print("✅ API Key guardada en .env")
            print("⚠️  Asegúrate de agregar .env a .gitignore")
            
            # También configurar variable de entorno para esta sesión
            os.environ["OPENAI_API_KEY"] = api_key
            print("✅ Variable de entorno configurada para esta sesión")
        else:
            print("⚠️  API Key parece inválida (no comienza con 'sk-')")
    else:
        print("⏭️  API Key no configurada (intenta después)")
    
    pause()

    # ================================================================
    # 4. EJECUTAR TESTS
    # ================================================================
    
    header("Paso 4: Ejecutar Tests")
    
    print("🧪 Ejecutando tests automáticos...\n")
    
    resultado = subprocess.run([sys.executable, "vitalix_poc.py", "--test"],
                              capture_output=False)
    
    if resultado.returncode == 0:
        print("\n✅ Tests pasados correctamente!")
    else:
        print("\n⚠️  Algunos tests pueden haber fallado")
        print("Verifica la salida anterior")
    
    pause()

    # ================================================================
    # 5. OPCIONES DE USO
    # ================================================================
    
    header("Paso 5: ¿Cómo deseas usar VITALIX?")
    
    print("""
Ahora tienes VITALIX completamente configurado!

Tienes varias opciones:

A) 💬 CHAT POR CONSOLA (Local, sin WebSocket)
   python vitalix_poc.py
   
   Rápido para testing, sin servidor externo

B) 🔌 WEBSOCKET + NAVEGADOR (Recomendado)
   Terminal 1:
   python vitalix_server.py
   
   Terminal 2 (o navegador):
   python vitalix_client.py
   O abre: chat.html

C) 🎮 DEMO INTERACTIVA
   python demo.py
   
   Menú interactivo con todas las opciones

D) 📚 VER DOCUMENTACIÓN
   - README.md: Documentación completa
   - QUICKSTART.md: Guía rápida
   - WEBSOCKET_QUICKSTART.md: WebSocket
""")
    
    print("\n¿Qué deseas hacer ahora?")
    print("  1. Abrir Chat (local)")
    print("  2. Iniciar Servidor WebSocket")
    print("  3. Ver Demo Interactiva")
    print("  4. Salir")
    
    opcion = input("\n> ").strip()
    
    if opcion == "1":
        subprocess.run([sys.executable, "vitalix_poc.py"])
    elif opcion == "2":
        print("\n🚀 Iniciando servidor WebSocket...")
        print("Abre otra terminal para: python vitalix_client.py")
        print("O abre en navegador: chat.html\n")
        subprocess.run([sys.executable, "vitalix_server.py"])
    elif opcion == "3":
        subprocess.run([sys.executable, "demo.py"])
    else:
        print("✅ Setup completado!")

    # ================================================================
    # RESUMEN FINAL
    # ================================================================
    
    header("Setup Completado! 🎉")
    
    print("""
✅ VITALIX está listo para usar!

📝 PRÓXIMOS PASOS:

1. Lee la documentación:
   cat README.md
   cat WEBSOCKET_QUICKSTART.md

2. Prueba el chat:
   python vitalix_poc.py

3. Inicia el servidor:
   python vitalix_server.py

4. Conecta el cliente:
   python vitalix_client.py

5. O abre en navegador:
   chat.html

❓ Dudas?
   Ver WEBSOCKET_GUIDE.md para documentación técnica
   Ver QUICKSTART.md para guía rápida

👋 ¡A disfrutar VITALIX!
""")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Setup cancelado")
        sys.exit(0)
