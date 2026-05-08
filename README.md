# VITALIX PoC - Chatbot IA para MD Estética

## 📋 Descripción

VITALIX es una prueba de concepto de chatbot inteligente para MD Estética que utiliza:
- **LangChain**: Framework para aplicaciones con IA
- **FAISS**: Vector store para búsqueda semántica
- **OpenAI Embeddings**: Embeddings de texto 3-small

El sistema busca el tratamiento más relevante basándose en la pregunta del usuario y proporciona una respuesta personalizada con beneficios, instrucciones y preguntas de cierre.

## ⚙️ Requisitos Previos

1. **Python 3.9+** instalado
2. **API Key de OpenAI** (obtener en https://platform.openai.com/api-keys)

## 🚀 Instalación

### Paso 1: Instalar dependencias

```powershell
# En PowerShell (Windows)
pip install -r requirements.txt
```

### Paso 2: Configurar API Key de OpenAI

```powershell
# En PowerShell (Windows)
$env:OPENAI_API_KEY="sk-tu-clave-openai-aqui"

# O agregarlo permanentemente a tu perfil de PowerShell:
Add-Content -Path $PROFILE -Value '$env:OPENAI_API_KEY="sk-tu-clave-openai-aqui"'
```

> ⚠️ **Nota**: Nunca compartas tu API key. Mantén este archivo seguro.

## 💬 Uso

### Modo Interactivo (Chat en Consola)

```powershell
python vitalix_poc.py
```

Ejemplo de interacción:
```
👤 Vos: Tengo muchos puntos negros en la nariz, ¿qué me recomendás?

🤖 VITALIX:
💆 Limpieza Facial Profunda
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✨ Eliminación de impurezas y puntos negros para un rostro radiante.

📝 Importante antes de tu sesión:
   Evitá usar maquillaje las 4 horas posteriores al tratamiento.

Precio de referencia: $8.500

¿Preferís turno por la mañana o por la tarde para tu limpieza?
```

### Modo Test (Preguntas Automáticas)

```powershell
python vitalix_poc.py --test
```

Ejecuta automáticamente 5 preguntas de prueba predefinidas.

## 📊 Catálogo Actual

| Tratamiento | Categoría | Precio |
|-------------|-----------|---------|
| Depilación Láser Soprano | Corporal | $15.000 |
| Limpieza Facial Profunda | Facial | $8.500 |
| Criolipólisis Plana | Reductor | $22.000 |
| Peeling Químico | Facial | $12.000 |
| Combo Full Relax | Combo | $18.500 |

## 🔧 Cómo Agregar Nuevos Tratamientos

Edita la sección `CATALOGO_TRATAMIENTOS` en `vitalix_poc.py`:

```python
CATALOGO_TRATAMIENTOS = [
    {
        "id": 6,
        "nombre": "Tu Nuevo Tratamiento",
        "categoria": "Categoría",
        "beneficio": "Descripción de beneficios...",
        "precio": "$X.XXX",
        "instruccion": "Instrucción pre/post tratamiento...",
        "pregunta_cierre": "Tu pregunta de cierre...",
        "keywords": "palabra1, palabra2, palabra3"
    },
    # ... más tratamientos
]
```

## 📁 Estructura del Proyecto

```
Procesamiento del Habla/
├── vitalix_poc.py              # Script PoC (LangChain + FAISS, CLI)
├── vitalix_server.py           # 🆕 Servidor WebSocket (FastAPI)
├── vitalix_client.py           # 🆕 Cliente Python WebSocket
├── chat.html                   # 🆕 Chat en Navegador (HTML5)
├── catalogo_utils.py           # Utilidades para Excel
├── requirements.txt            # Dependencias Python
├── README.md                   # Este archivo
├── WEBSOCKET_GUIDE.md          # Guía técnica WebSocket
├── WEBSOCKET_QUICKSTART.md     # Guía rápida WebSocket
└── QUICKSTART.md               # Inicio rápido CLI
```

---

## 🔌 WebSocket Server (NUEVO!)

Para integración con frontend en **tiempo real**:

```powershell
# Terminal 1: Iniciar servidor
python vitalix_server.py

# Terminal 2: Cliente Python
python vitalix_client.py

# Navegador: Abre chat.html
# file:///c:/Users/grise/Proyectos/Procesamiento%20del%20Habla/chat.html
```

Ver: [WEBSOCKET_QUICKSTART.md](WEBSOCKET_QUICKSTART.md)

## 🔍 Cómo Funciona

1. **Inicialización**: Se cargan todos los tratamientos en FAISS como embeddings
2. **Búsqueda**: Cuando el usuario escribe, se convierte a embedding y se busca el más similar
3. **Matching**: Se encuentra el tratamiento más relevante por similitud vectorial
4. **Respuesta**: Se genera la respuesta combinando: beneficio + instrucción + pregunta de cierre

## 📈 Próximos Pasos (Para Producción)

- [ ] Integrar con base de datos (PostgreSQL)
- [ ] Agregar persistencia de conversaciones
- [ ] Conectar a API de calendarización de turnos
- [ ] Implementar WebSocket para chat en tiempo real
- [ ] Agregar soporte para imágenes y video
- [ ] Fine-tuning con más ejemplos de preguntas reales

## 🆘 Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'langchain'"
```powershell
pip install -r requirements.txt
```

### Error: "OpenAI API key not found"
```powershell
$env:OPENAI_API_KEY="sk-tu-clave-aqui"
```

### Error: "FAISS index not available"
```powershell
pip install faiss-cpu
```

## 📞 Soporte

Para dudas sobre la integración, consulta:
- LangChain Docs: https://python.langchain.com/
- FAISS Docs: https://ai.meta.com/tools/faiss/
- OpenAI API: https://platform.openai.com/docs/

---
**Versión**: 1.0 PoC  
**Última actualización**: Mayo 2026
