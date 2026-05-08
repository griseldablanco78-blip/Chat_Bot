#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VITALIX WebSocket Server
Servidor en tiempo real para conectar VITALIX con frontend
Usa: FastAPI + WebSockets + LangChain + FAISS
"""

from contextlib import asynccontextmanager
import asyncio
import os
import json
from datetime import datetime
from typing import Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import uvicorn

# Importar VITALIX (versión local sin OpenAI)
from vitalix_local import inicializar_vitalix, buscar_tratamiento, generar_respuesta_vitalix

# ============================================================================
# VARIABLES GLOBALES
# ============================================================================

# Vector store y catálogo (inicializado al startup)
VECTOR_STORE = None
CATALOGO = None

# Conexiones activas
conexiones_activas: Set[WebSocket] = set()

# ============================================================================
# CONTEXTO DE INICIO/CIERRE
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Contexto para inicializar y limpiar recursos.
    """
    global VECTOR_STORE, CATALOGO
    
    print("\n" + "="*60)
    print("🚀 INICIANDO VITALIX WEBSOCKET SERVER")
    print("="*60)
    
    # Inicializar VITALIX al startup
    resultado = inicializar_vitalix()
    if resultado:
        VECTOR_STORE, CATALOGO = resultado
        print(f"✅ VITALIX inicializado con {len(CATALOGO)} tratamientos")
    else:
        print("❌ ERROR: No se pudo inicializar VITALIX")
    
    print(f"🌐 Servidor escuchando en: ws://localhost:8000/ws")
    print("="*60 + "\n")
    
    yield
    
    # Cleanup al shutdown
    print("\n" + "="*60)
    print("⏹️  CERRANDO VITALIX WEBSOCKET SERVER")
    print("="*60 + "\n")

# ============================================================================
# CREAR APP
# ============================================================================

app = FastAPI(
    title="VITALIX WebSocket Server",
    description="Servidor en tiempo real para MD Estética",
    lifespan=lifespan
)

# ============================================================================
# MODELOS DE DATOS
# ============================================================================

class Mensaje:
    """Estructura de mensaje client-server"""
    def __init__(self, tipo: str, contenido: str, timestamp=None):
        self.tipo = tipo  # "pregunta", "respuesta", "error", "info"
        self.contenido = contenido
        self.timestamp = timestamp or datetime.now().isoformat()
    
    def a_dict(self):
        return {
            "tipo": self.tipo,
            "contenido": self.contenido,
            "timestamp": self.timestamp
        }

# ============================================================================
# MANAGER DE CONEXIONES
# ============================================================================

class ConnectionManager:
    """Gestiona las conexiones WebSocket activas"""
    
    def __init__(self):
        self.activas: Set[WebSocket] = set()
    
    async def conectar(self, websocket: WebSocket):
        """Acepta una nueva conexión"""
        await websocket.accept()
        self.activas.add(websocket)
        print(f"📌 Cliente conectado. Total conexiones: {len(self.activas)}")
    
    async def desconectar(self, websocket: WebSocket):
        """Elimina una conexión"""
        self.activas.discard(websocket)
        print(f"📴 Cliente desconectado. Total conexiones: {len(self.activas)}")
    
    async def enviar_personal(self, websocket: WebSocket, mensaje: Mensaje):
        """Envía un mensaje a un cliente específico"""
        try:
            await websocket.send_json(mensaje.a_dict())
        except Exception as e:
            print(f"❌ Error al enviar: {e}")
    
    async def broadcast(self, mensaje: Mensaje):
        """Envía un mensaje a todos los clientes"""
        desconectadas = set()
        for websocket in self.activas:
            try:
                await websocket.send_json(mensaje.a_dict())
            except Exception as e:
                desconectadas.add(websocket)
        
        # Limpiar conexiones rotas
        for ws in desconectadas:
            await self.desconectar(ws)

# Instancia global del manager
manager = ConnectionManager()

# ============================================================================
# PROCESAMIENTO DE PREGUNTAS
# ============================================================================

async def procesar_pregunta(pregunta: str) -> dict:
    """
    Procesa una pregunta y retorna la respuesta de VITALIX.
    Retorna: {"tratamiento": str, "respuesta": str}
    """
    if not VECTOR_STORE or not CATALOGO:
        return {
            "tratamiento": None,
            "respuesta": "❌ Error: VITALIX no está inicializado correctamente"
        }
    
    # Buscar tratamiento
    tratamiento = buscar_tratamiento(VECTOR_STORE, pregunta)
    
    # Generar respuesta
    respuesta = generar_respuesta_vitalix(tratamiento)
    
    return {
        "tratamiento": tratamiento["nombre"] if tratamiento else None,
        "respuesta": respuesta
    }

# ============================================================================
# ENDPOINTS HTTP
# ============================================================================

@app.get("/")
async def raiz():
    """Página de bienvenida"""
    return {
        "titulo": "VITALIX WebSocket Server",
        "version": "1.0",
        "descripcion": "Servidor en tiempo real para MD Estética",
        "websocket": "ws://localhost:8000/ws",
        "tratamientos": len(CATALOGO) if CATALOGO else 0
    }

@app.get("/salud")
async def salud():
    """Endpoint de healthcheck"""
    return {
        "estado": "ok" if VECTOR_STORE and CATALOGO else "error",
        "vector_store_inicializado": VECTOR_STORE is not None,
        "tratamientos_cargados": len(CATALOGO) if CATALOGO else 0,
        "conexiones_activas": len(manager.activas)
    }

@app.get("/catalogo")
async def obtener_catalogo():
    """Retorna el catálogo completo de tratamientos"""
    if not CATALOGO:
        return {"error": "Catálogo no inicializado"}
    
    return {
        "total": len(CATALOGO),
        "tratamientos": [
            {
                "id": t["id"],
                "nombre": t["nombre"],
                "categoria": t["categoria"],
                "precio": t["precio"]
            }
            for t in CATALOGO
        ]
    }

# ============================================================================
# WEBSOCKET ENDPOINT
# ============================================================================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Endpoint WebSocket principal.
    Cliente envia: {"tipo": "pregunta", "contenido": "tu pregunta aquí"}
    Server responde: {"tipo": "respuesta", "contenido": "respuesta VITALIX"}
    """
    await manager.conectar(websocket)
    
    try:
        while True:
            # Recibir mensaje del cliente
            datos = await websocket.receive_json()
            
            tipo = datos.get("tipo", "").lower()
            contenido = datos.get("contenido", "").strip()
            
            print(f"📨 Mensaje recibido | Tipo: {tipo} | Contenido: {contenido[:50]}...")
            
            # ================================================================
            # PROCESAR TIPOS DE MENSAJES
            # ================================================================
            
            if tipo == "pregunta":
                if not contenido:
                    msg_error = Mensaje("error", "La pregunta no puede estar vacía")
                    await manager.enviar_personal(websocket, msg_error)
                    continue
                
                # Procesar pregunta
                print(f"🤔 Procesando pregunta: {contenido}")
                resultado = await procesar_pregunta(contenido)
                
                respuesta_content = resultado["respuesta"]
                msg_respuesta = Mensaje("respuesta", respuesta_content)
                
                # Enviar respuesta
                await manager.enviar_personal(websocket, msg_respuesta)
                print(f"✅ Respuesta enviada")
            
            elif tipo == "catalogo":
                # Solicitar catálogo
                catalogo_text = "=== CATÁLOGO VITALIX ===\n\n"
                for t in CATALOGO:
                    catalogo_text += f"• {t['nombre']} ({t['precio']})\n"
                
                msg = Mensaje("catalogo", catalogo_text)
                await manager.enviar_personal(websocket, msg)
            
            elif tipo == "info":
                # Solicitar información del servidor
                info = f"""
VITALIX WebSocket Server v1.0
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tratamientos disponibles: {len(CATALOGO)}
Conexiones activas: {len(manager.activas)}
Servidor: Running ✅
                """.strip()
                msg = Mensaje("info", info)
                await manager.enviar_personal(websocket, msg)
            
            elif tipo == "ping":
                # Health check
                msg = Mensaje("pong", "pong")
                await manager.enviar_personal(websocket, msg)
            
            else:
                msg_error = Mensaje(
                    "error",
                    f"Tipo de mensaje desconocido: {tipo}\n"
                    "Tipos válidos: pregunta, catalogo, info, ping"
                )
                await manager.enviar_personal(websocket, msg_error)
    
    except WebSocketDisconnect:
        await manager.desconectar(websocket)
        print("❌ Cliente desconectado (WebSocketDisconnect)")
    
    except Exception as e:
        print(f"❌ Error en WebSocket: {e}")
        await manager.desconectar(websocket)

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import sys
    
    puerto = 8000
    if len(sys.argv) > 1:
        try:
            puerto = int(sys.argv[1])
        except ValueError:
            print(f"⚠️  Puerto inválido, usando puerto {puerto}")
    
    print(f"\n🚀 Iniciando VITALIX WebSocket Server en puerto {puerto}...\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=puerto,
        log_level="info"
    )
