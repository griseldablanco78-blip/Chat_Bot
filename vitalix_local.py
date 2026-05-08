#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VITALIX PoC - Versión sin OpenAI (para testing)
Usa embeddings locales con sentence-transformers
"""

import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict, Any

# ============================================================================
# CATÁLOGO DE TRATAMIENTOS (MISMO QUE ANTES)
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
# CLASE PARA EMBEDDINGS LOCALES
# ============================================================================

class LocalEmbeddings:
    """Embeddings usando sentence-transformers (local, sin API)"""

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        print(f"🔄 Cargando modelo de embeddings local: {model_name}")
        self.model = SentenceTransformer(model_name)
        print("✅ Modelo cargado correctamente")

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Convierte textos a embeddings"""
        return self.model.encode(texts, convert_to_numpy=True).tolist()

    def embed_query(self, text: str) -> List[float]:
        """Convierte una query a embedding"""
        return self.model.encode([text], convert_to_numpy=True)[0].tolist()

# ============================================================================
# VECTOR STORE LOCAL (SIN FAISS)
# ============================================================================

class LocalVectorStore:
    """Vector store simple usando numpy (sin FAISS)"""

    def __init__(self, embeddings):
        self.embeddings = embeddings
        self.documents = []
        self.vectors = []
        self.metadata = []

    def add_documents(self, documents):
        """Agrega documentos al store"""
        texts = [doc.page_content for doc in documents]
        vectors = self.embeddings.embed_documents(texts)

        self.documents.extend(documents)
        self.vectors.extend(vectors)
        self.metadata.extend([doc.metadata for doc in documents])

    def similarity_search(self, query: str, k: int = 1):
        """Busca documentos similares"""
        query_vector = self.embeddings.embed_query(query)
        query_vector = np.array(query_vector)

        # Calcular similitud coseno
        vectors = np.array(self.vectors)
        similarities = cosine_similarity([query_vector], vectors)[0]

        # Obtener top k
        top_indices = np.argsort(similarities)[::-1][:k]

        results = []
        for idx in top_indices:
            results.append(self.documents[idx])

        return results

# ============================================================================
# FUNCIONES PRINCIPALES (ADAPTADAS)
# ============================================================================

def inicializar_vitalix():
    """
    Inicializa el catálogo con embeddings locales.
    """
    print("🔄 Inicializando VITALIX con embeddings locales...")

    # Crear embeddings locales
    embeddings = LocalEmbeddings()

    # Crear documentos
    documentos = []
    for tratamiento in CATALOGO_TRATAMIENTOS:
        contenido = f"""
Nombre: {tratamiento['nombre']}
Categoría: {tratamiento['categoria']}
Beneficio: {tratamiento['beneficio']}
Instrucción: {tratamiento['instruccion']}
Keywords: {tratamiento['keywords']}
"""

        from langchain_core.documents import Document
        doc = Document(
            page_content=contenido,
            metadata={"id": tratamiento["id"], "nombre": tratamiento["nombre"]}
        )
        documentos.append(doc)

    # Crear vector store local
    vector_store = LocalVectorStore(embeddings)
    vector_store.add_documents(documentos)

    print("✅ VITALIX inicializado correctamente (sin OpenAI)\n")
    return vector_store, CATALOGO_TRATAMIENTOS

# ============================================================================
# FUNCIONES DE BÚSQUEDA Y RESPUESTA (MISMA LÓGICA)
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
# LOOP INTERACTIVO
# ============================================================================

def chat_vitalix():
    """
    Loop principal para testear VITALIX por consola.
    """
    print("╔════════════════════════════════════════════════════════╗")
    print("║       BIENVENIDO A VITALIX - MD ESTÉTICA PoC          ║")
    print("║              (Versión Local - Sin OpenAI)             ║")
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
# MODO TEST
# ============================================================================

def test_preguntas_predefinidas():
    """
    Prueba VITALIX con las preguntas de ejemplo del PoC.
    """
    print("╔════════════════════════════════════════════════════════╗")
    print("║         VITALIX - TEST DE PREGUNTAS PREDEFINIDAS       ║")
    print("║              (Versión Local - Sin OpenAI)             ║")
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
# MAIN
# ============================================================================

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Modo testing automático
        test_preguntas_predefinidas()
    else:
        # Modo chat interactivo
        chat_vitalix()