#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VITALIX PoC - Chatbot IA para MD Estética
Usa LangChain + FAISS + Embeddings OpenAI para búsqueda vectorial
"""

import os
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
import pandas as pd

# ============================================================================
# 1. DEFINICIÓN DEL CATÁLOGO DE TRATAMIENTOS
# ============================================================================

CATALOGO_TRATAMIENTOS = [
    {
        "id": 1,
        "nombre": "Depilación Láser Soprano",
        "categoria": "Corporal",
        "beneficio": "Piel suave y eliminación definitiva del vello desde la primera sesión.",
        "precio": "$15.000",
        "instruccion": "Venir con la zona rasurada y sin cremas ni desodorante.",
        "pregunta_cierre": "¿Querés que te reserve un turno para tu prueba de piel gratuita?",
        "keywords": "vello, pelos, depilación, laser, suave, corporal"
    },
    {
        "id": 2,
        "nombre": "Limpieza Facial Profunda",
        "categoria": "Facial",
        "beneficio": "Eliminación de impurezas y puntos negros para un rostro radiante.",
        "precio": "$8.500",
        "instruccion": "Evitá usar maquillaje las 4 horas posteriores al tratamiento.",
        "pregunta_cierre": "¿Preferís turno por la mañana o por la tarde para tu limpieza?",
        "keywords": "puntos negros, granitos, impurezas, facial, limpieza, radiante"
    },
    {
        "id": 3,
        "nombre": "Criolipólisis Plana",
        "categoria": "Reductor",
        "beneficio": "Reducción de grasa localizada mediante frío sin cirugías.",
        "precio": "$22.000",
        "instruccion": "Es fundamental beber 2 litros de agua después de la aplicación.",
        "pregunta_cierre": "¿Buscás reducir abdomen o la zona de piernas en esta sesión?",
        "keywords": "grasa, abdomen, piernas, reductor, criolipólisis, adelgazar"
    },
    {
        "id": 4,
        "nombre": "Peeling Químico",
        "categoria": "Facial",
        "beneficio": "Renovación celular profunda para eliminar manchas y marcas.",
        "precio": "$12.000",
        "instruccion": "Uso obligatorio de protector solar factor 50+ después del proceso.",
        "pregunta_cierre": "¡Solo nos quedan dos cupos esta semana! ¿Te anoto en uno?",
        "keywords": "manchas, marcas, peeling, renovación, facial, rejuvenecimiento"
    },
    {
        "id": 5,
        "nombre": "Combo Full Relax",
        "categoria": "Combo",
        "beneficio": "Masaje descontracturante + hidratación facial de cortesía.",
        "precio": "$18.500",
        "instruccion": "Disponé de 90 minutos de tranquilidad absoluta para vos.",
        "pregunta_cierre": "¿Te gustaría regalarte este momento de bienestar hoy mismo?",
        "keywords": "relax, masaje, descontractura, hidratación, combo, bienestar"
    }
]

# ============================================================================
# 2. INICIALIZACIÓN DEL VECTOR STORE CON FAISS
# ============================================================================

def inicializar_vitalix():
    """
    Inicializa el catálogo en FAISS usando embeddings OpenAI.
    Retorna el vector store configurado.
    """
    
    # Verificar que exista la API key de OpenAI
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠️  ERROR: No se encontró OPENAI_API_KEY en variables de entorno")
        print("   Para usar embeddings OpenAI, configura:")
        print("   $env:OPENAI_API_KEY='tu-clave-aqui' (PowerShell)")
        print("   export OPENAI_API_KEY='tu-clave-aqui' (Bash)")
        return None
    
    # Crear documentos combinando nombre, beneficio y keywords
    documentos = []
    for tratamiento in CATALOGO_TRATAMIENTOS:
        contenido = f"""
Nombre: {tratamiento['nombre']}
Categoría: {tratamiento['categoria']}
Beneficio: {tratamiento['beneficio']}
Instrucción: {tratamiento['instruccion']}
Keywords: {tratamiento['keywords']}
"""
        doc = Document(
            page_content=contenido,
            metadata={"id": tratamiento["id"], "nombre": tratamiento["nombre"]}
        )
        documentos.append(doc)
    
    # Crear embeddings y vector store
    print("🔄 Inicializando embeddings OpenAI y FAISS...")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vector_store = FAISS.from_documents(documentos, embeddings)
    
    print("✅ VITALIX inicializado correctamente\n")
    return vector_store, CATALOGO_TRATAMIENTOS

# ============================================================================
# 3. BÚSQUEDA Y RESPUESTA
# ============================================================================

def buscar_tratamiento(vector_store, query: str, k: int = 1):
    """
    Busca el tratamiento más relevante usando similitud vectorial.
    """
    resultados = vector_store.similarity_search(query, k=k)
    
    if resultados:
        # Obtener el ID del tratamiento desde el metadata
        metadata = resultados[0].metadata
        tratamiento_id = metadata.get("id")
        
        # Buscar el tratamiento en el catálogo
        for tratamiento in CATALOGO_TRATAMIENTOS:
            if tratamiento["id"] == tratamiento_id:
                return tratamiento
    
    return None

def generar_respuesta_vitalix(tratamiento: dict) -> str:
    """
    Genera la respuesta de VITALIX basada en el tratamiento encontrado.
    Sigue el formato: Beneficio + Instrucción + Pregunta de Cierre
    """
    if not tratamiento:
        return "No encontré un tratamiento que se adapte a tu consulta. ¿Podés contarme más sobre qué buscás?"
    
    respuesta = f"""
💆 {tratamiento['nombre']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✨ {tratamiento['beneficio']}

📝 Importante antes de tu sesión:
   {tratamiento['instruccion']}

Precio de referencia: {tratamiento['precio']}

{tratamiento['pregunta_cierre']}
"""
    return respuesta

# ============================================================================
# 4. LOOP INTERACTIVO POR CONSOLA
# ============================================================================

def chat_vitalix():
    """
    Loop principal para testear VITALIX por consola.
    """
    print("╔════════════════════════════════════════════════════════╗")
    print("║       BIENVENIDO A VITALIX - MD ESTÉTICA PoC          ║")
    print("╚════════════════════════════════════════════════════════╝\n")
    
    # Inicializar
    resultado = inicializar_vitalix()
    if resultado is None:
        return
    
    vector_store, catalogo = resultado
    
    print("💬 Podés escribir preguntas sobre nuestros tratamientos.")
    print("   Escribe 'salir' para terminar.\n")
    
    while True:
        pregunta = input("👤 Vos: ").strip()
        
        if pregunta.lower() in ['salir', 'exit', 'quit']:
            print("\n👋 ¡Gracias por usar VITALIX! Nos vemos pronto en MD Estética.")
            break
        
        if not pregunta:
            continue
        
        # Buscar tratamiento relevante
        tratamiento = buscar_tratamiento(vector_store, pregunta)
        
        # Generar y mostrar respuesta
        respuesta = generar_respuesta_vitalix(tratamiento)
        print(f"\n🤖 VITALIX:{respuesta}\n")

# ============================================================================
# 5. MODO BATCH (Para testing automatizado)
# ============================================================================

def test_preguntas_predefinidas():
    """
    Prueba VITALIX con las preguntas de ejemplo del PoC.
    """
    print("╔════════════════════════════════════════════════════════╗")
    print("║         VITALIX - TEST DE PREGUNTAS PREDEFINIDAS       ║")
    print("╚════════════════════════════════════════════════════════╝\n")
    
    resultado = inicializar_vitalix()
    if resultado is None:
        return
    
    vector_store, catalogo = resultado
    
    preguntas_test = [
        "Tengo muchos puntos negros en la nariz, ¿qué me recomendás?",
        "¿Qué tengo que hacer antes del láser?",
        "¿Tenés algo para relajarme después del trabajo?",
        "Quiero eliminar manchas de mi cara",
        "¿Algo para reducir grasa del abdomen?"
    ]
    
    for i, pregunta in enumerate(preguntas_test, 1):
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"🔹 PREGUNTA {i}: {pregunta}")
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        tratamiento = buscar_tratamiento(vector_store, pregunta)
        respuesta = generar_respuesta_vitalix(tratamiento)
        print(respuesta)
        print()

# ============================================================================
# 6. MAIN
# ============================================================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Modo testing automático
        test_preguntas_predefinidas()
    else:
        # Modo chat interactivo
        chat_vitalix()
