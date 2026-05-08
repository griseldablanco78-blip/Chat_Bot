#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cliente WebSocket de ejemplo para VITALIX
Para testear la conexión con el servidor
"""

import asyncio
import websockets
import json
import sys
from datetime import datetime

class VitalixClient:
    """Cliente WebSocket para conectarse a VITALIX"""
    
    def __init__(self, uri="ws://localhost:8000/ws"):
        self.uri = uri
        self.websocket = None
        self.conectado = False
    
    async def conectar(self):
        """Conecta al servidor WebSocket"""
        try:
            self.websocket = await websockets.connect(self.uri)
            self.conectado = True
            print(f"✅ Conectado a {self.uri}\n")
            return True
        except Exception as e:
            print(f"❌ Error de conexión: {e}")
            return False
    
    async def desconectar(self):
        """Cierra la conexión"""
        if self.websocket:
            await self.websocket.close()
            self.conectado = False
            print("👋 Desconectado del servidor")
    
    async def enviar(self, tipo: str, contenido: str):
        """Envía un mensaje al servidor"""
        if not self.conectado:
            print("❌ No estás conectado al servidor")
            return None
        
        mensaje = {
            "tipo": tipo,
            "contenido": contenido
        }
        
        try:
            await self.websocket.send(json.dumps(mensaje))
            return True
        except Exception as e:
            print(f"❌ Error al enviar: {e}")
            return False
    
    async def recibir(self):
        """Recibe un mensaje del servidor"""
        if not self.conectado:
            return None
        
        try:
            respuesta = await asyncio.wait_for(
                self.websocket.recv(),
                timeout=30.0
            )
            return json.loads(respuesta)
        except asyncio.TimeoutError:
            print("⏱️  Timeout esperando respuesta")
            return None
        except Exception as e:
            print(f"❌ Error al recibir: {e}")
            return None
    
    async def hacer_pregunta(self, pregunta: str):
        """Hace una pregunta y obtiene respuesta"""
        print(f"\n👤 Pregunta: {pregunta}")
        
        if not await self.enviar("pregunta", pregunta):
            return
        
        respuesta = await self.recibir()
        
        if respuesta:
            print(f"\n🤖 VITALIX ({respuesta.get('timestamp', 'N/A')}):")
            print(respuesta.get('contenido', 'Sin contenido'))
        
        return respuesta
    
    async def obtener_catalogo(self):
        """Solicita el catálogo"""
        print("\n📚 Solicitando catálogo...")
        
        if not await self.enviar("catalogo", ""):
            return
        
        respuesta = await self.recibir()
        
        if respuesta:
            print(f"\n{respuesta.get('contenido', 'Sin contenido')}")
        
        return respuesta
    
    async def obtener_info(self):
        """Solicita información del servidor"""
        print("\nℹ️  Solicitando información del servidor...")
        
        if not await self.enviar("info", ""):
            return
        
        respuesta = await self.recibir()
        
        if respuesta:
            print(f"\n{respuesta.get('contenido', 'Sin contenido')}")
        
        return respuesta
    
    async def ping(self):
        """Envía un ping para verificar conexión"""
        if not await self.enviar("ping", ""):
            return
        
        respuesta = await self.recibir()
        
        if respuesta and respuesta.get('tipo') == 'pong':
            print("✅ Servidor respondió: PONG")
            return True
        
        return False
    
    async def chat_interactivo(self):
        """Loop de chat interactivo"""
        if not self.conectado:
            print("❌ No conectado al servidor")
            return
        
        print("\n" + "="*60)
        print("💬 CHAT INTERACTIVO CON VITALIX")
        print("="*60)
        print("Comandos:")
        print("  /catalogo  - Ver catálogo de tratamientos")
        print("  /info      - Información del servidor")
        print("  /ping      - Verificar conexión")
        print("  /salir     - Terminar chat")
        print("="*60 + "\n")
        
        while self.conectado:
            try:
                entrada = input("👤 Vos: ").strip()
                
                if not entrada:
                    continue
                
                if entrada.lower() == "/salir":
                    break
                
                elif entrada.lower() == "/catalogo":
                    await self.obtener_catalogo()
                
                elif entrada.lower() == "/info":
                    await self.obtener_info()
                
                elif entrada.lower() == "/ping":
                    await self.ping()
                
                else:
                    # Es una pregunta normal
                    await self.hacer_pregunta(entrada)
            
            except KeyboardInterrupt:
                print("\n\n⏹️  Interrumpido por el usuario")
                break
            
            except Exception as e:
                print(f"❌ Error: {e}")
                break

# ============================================================================
# PRUEBAS AUTOMÁTICAS
# ============================================================================

async def test_automatico():
    """Ejecuta pruebas automáticas"""
    print("\n" + "="*60)
    print("🧪 TEST AUTOMATICO - VITALIX CLIENT")
    print("="*60 + "\n")
    
    cliente = VitalixClient()
    
    # Conectar
    if not await cliente.conectar():
        return
    
    # Test 1: Ping
    print("📍 Test 1: Ping")
    await cliente.ping()
    
    await asyncio.sleep(1)
    
    # Test 2: Info del servidor
    print("\n📍 Test 2: Información del servidor")
    await cliente.obtener_info()
    
    await asyncio.sleep(1)
    
    # Test 3: Catálogo
    print("\n📍 Test 3: Catálogo")
    await cliente.obtener_catalogo()
    
    # Test 4: Preguntas de ejemplo
    preguntas_test = [
        "Tengo muchos puntos negros en la nariz, ¿qué me recomendás?",
        "¿Qué tengo que hacer antes del láser?",
        "Quiero eliminar manchas de mi cara"
    ]
    
    for i, pregunta in enumerate(preguntas_test, 1):
        print(f"\n📍 Test {3+i}: Pregunta de ejemplo")
        await cliente.hacer_pregunta(pregunta)
        await asyncio.sleep(1)
    
    # Desconectar
    await cliente.desconectar()
    
    print("\n" + "="*60)
    print("✅ Tests completados")
    print("="*60 + "\n")

# ============================================================================
# MAIN
# ============================================================================

async def main():
    """Función principal"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--test":
            await test_automatico()
        elif sys.argv[1] == "--help":
            print("""
Uso: python vitalix_client.py [OPCIÓN]

Opciones:
  --test      Ejecutar tests automáticos
  --help      Mostrar esta ayuda
  (sin argumentos) Iniciar chat interactivo

Ejemplos:
  python vitalix_client.py              # Chat interactivo
  python vitalix_client.py --test       # Pruebas automáticas
            """)
        else:
            print(f"Opción desconocida: {sys.argv[1]}")
            print("Usa --help para ver opciones disponibles")
    else:
        # Chat interactivo
        cliente = VitalixClient()
        
        if await cliente.conectar():
            await cliente.chat_interactivo()
            await cliente.desconectar()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Salida del cliente")
