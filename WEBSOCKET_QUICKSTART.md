# 🎯 VITALIX WebSocket - GUÍA COMPLETA DE USO

## 📋 Archivos Creados

```
Procesamiento del Habla/
├── vitalix_poc.py              ← Script PoC (LangChain + FAISS)
├── vitalix_server.py           ← 🆕 Servidor WebSocket (FastAPI)
├── vitalix_client.py           ← 🆕 Cliente Python para testing
├── chat.html                   ← 🆕 Chat en navegador (HTML5)
├── catalogo_utils.py           ← Utilidades Excel
├── requirements.txt            ← 🔄 Actualizado (agregar FastAPI, uvicorn, websockets)
├── README.md                   ← Documentación completa
├── WEBSOCKET_GUIDE.md          ← 🆕 Guía técnica WebSocket
├── QUICKSTART.md               ← Inicio rápido
└── install.bat                 ← Script instalación Windows
```

---

## 🚀 FLUJO DE TRABAJO COMPLETO (Paso a Paso)

### PASO 1: Instalación (5 min)

```powershell
cd "c:\Users\grise\Proyectos\Procesamiento del Habla"

# Instalar todas las dependencias (incluye FastAPI, uvicorn, websockets)
pip install -r requirements.txt
```

### PASO 2: Configurar OpenAI API Key

```powershell
# En PowerShell:
$env:OPENAI_API_KEY="sk-tu-clave-openai-aqui"
```

### PASO 3: Iniciar el servidor WebSocket

```powershell
# Terminal 1 - Servidor
python vitalix_server.py
```

**Output esperado**:
```
============================================================
🚀 INICIANDO VITALIX WEBSOCKET SERVER
============================================================
✅ VITALIX inicializado con 5 tratamientos
🌐 Servidor escuchando en: ws://localhost:8000/ws
============================================================

INFO:     Uvicorn running on http://0.0.0.0:8000
```

### PASO 4: Conectar Cliente Python (Testing)

```powershell
# Terminal 2 - Cliente Python
python vitalix_client.py

# O ejecutar tests automáticos:
python vitalix_client.py --test
```

### PASO 5: Probar desde Navegador

```powershell
# Abre el archivo HTML en tu navegador:
# file:///c:/Users/grise/Proyectos/Procesamiento del Habla/chat.html

# O desde PowerShell:
Start-Process chat.html
```

---

## 💬 3 FORMAS DE USAR VITALIX

### Opción A: Chat por Consola (Python)
```powershell
# Sin WebSocket, local, simple
python vitalix_poc.py

# Modo test
python vitalix_poc.py --test
```

**Ventajas**: Rápido, sin dependencias externas
**Desventajas**: No es tiempo real

---

### Opción B: Cliente Python + Servidor WebSocket
```powershell
# Terminal 1: Servidor
python vitalix_server.py

# Terminal 2: Cliente
python vitalix_client.py
```

**Ventajas**: Chat en tiempo real, testing automático, verificación de conexión
**Desventajas**: Requiere dos terminales

---

### Opción C: Navegador + Servidor WebSocket (RECOMENDADO PARA FRONTEND)
```powershell
# Terminal 1: Servidor
python vitalix_server.py

# Abre chat.html en navegador
# file:///c:/Users/grise/Proyectos/Procesamiento del Habla/chat.html
```

**Ventajas**: Interfaz visual bonita, ideal para demostraciones, testing en navegador
**Desventajas**: Requiere que el servidor esté ejecutándose

---

## 🧪 TESTING RÁPIDO

### Test 1: Verificar API de OpenAI
```powershell
python -c "import openai; print('✅ OpenAI OK')"
```

### Test 2: Verificar FAISS
```powershell
python -c "import faiss; print('✅ FAISS OK')"
```

### Test 3: Verificar FastAPI/WebSocket
```powershell
python vitalix_server.py --help
```

### Test 4: Chat Local (Sin WebSocket)
```powershell
python vitalix_poc.py --test
```

### Test 5: WebSocket Completo
```powershell
# Terminal 1
python vitalix_server.py

# Terminal 2
python vitalix_client.py --test
```

### Test 6: Navegador
```powershell
# Terminal 1
python vitalix_server.py

# Abre en navegador: chat.html
# Escribe una pregunta y presiona Enter
```

---

## 🔧 PERSONALIZACIONES

### Cambiar Puerto del Servidor
```powershell
# Usar puerto 9000 en lugar de 8000
python vitalix_server.py 9000
```

### Conectar Cliente a Puerto Diferente
```python
# En vitalix_client.py, cambiar:
cliente = VitalixClient("ws://localhost:9000/ws")
```

### En JavaScript (chat.html)
```javascript
// Cambiar:
const WS_URL = "ws://localhost:8000/ws";
// A:
const WS_URL = "ws://localhost:9000/ws";
// O para servidor remoto:
const WS_URL = "ws://tuservidor.com:8000/ws";
```

---

## 📊 ESTRUCTURA DE MENSAJES

### Pregunta del Usuario
```json
{
  "tipo": "pregunta",
  "contenido": "Tengo puntos negros en la nariz"
}
```

### Respuesta de VITALIX
```json
{
  "tipo": "respuesta",
  "contenido": "💆 Limpieza Facial Profunda\n...",
  "timestamp": "2026-05-07T10:30:45"
}
```

---

## ✅ CHECKLIST FINAL

- [ ] `pip install -r requirements.txt` ejecutado sin errores
- [ ] `$env:OPENAI_API_KEY` configurada
- [ ] `python vitalix_server.py` muestra "✅ VITALIX inicializado"
- [ ] `python vitalix_client.py --test` pasa todos los tests
- [ ] `chat.html` se abre en navegador y conecta
- [ ] Respuestas aparecen en menos de 2 segundos
- [ ] La entrada de texto funciona

---

## 🆘 AYUDA RÁPIDA

| Problema | Solución |
|----------|----------|
| "No module named 'fastapi'" | `pip install fastapi uvicorn` |
| "OpenAI API key not found" | `$env:OPENAI_API_KEY="sk-..."` |
| "Connection refused" | Verifica que el servidor esté corriendo |
| "WebSocket connection failed" | Cambia WS_URL en chat.html a tu URL |
| "Respuestas lentas" | Normal la primera vez (FAISS se cachea) |
| "Port 8000 already in use" | `python vitalix_server.py 9000` |

---

## 🎓 PRÓXIMOS APRENDIZAJES

### 1. Integrar con tu Backend Real
```python
# En lugar de VITALIX, conectar a tu DB
# En lugar de LLM, usar tu modelo fine-tuned
# En lugar de FAISS, usar Pinecone/Weaviate
```

### 2. Autenticación
```python
# Agregar JWT tokens en WebSocket
# Validar usuario antes de procesar
```

### 3. Base de Datos
```python
# Guardar conversaciones en PostgreSQL
# Guardar análisis de preguntas frecuentes
```

### 4. Monitoreo
```python
# Logs estructurados
# Métricas con Prometheus
# Dashboard con Grafana
```

---

## 📞 REFERENCIAS RÁPIDAS

- **FastAPI WebSocket**: https://fastapi.tiangolo.com/advanced/websockets/
- **LangChain Docs**: https://python.langchain.com/
- **FAISS**: https://ai.meta.com/tools/faiss/
- **OpenAI API**: https://platform.openai.com/docs/

---

## 🎯 RESUMEN

**Arquitectura de VITALIX**:
```
Cliente (HTML/JS/Python)
        ↓
    WebSocket
        ↓
FastAPI Server
        ↓
LangChain + FAISS
        ↓
OpenAI Embeddings
        ↓
Catálogo de Tratamientos
```

**Flujo de una pregunta**:
1. Usuario escribe: "Tengo puntos negros"
2. Cliente envía por WebSocket
3. Servidor recibe y busca en FAISS
4. FAISS encuentra "Limpieza Facial Profunda"
5. Servidor genera respuesta
6. Cliente recibe y muestra

**Tiempo total**: < 1 segundo

---

**¿Listo?** 

```powershell
# Terminal 1:
python vitalix_server.py

# Terminal 2:
python vitalix_client.py

# Navegador:
# chat.html
```

**¡Disfruta VITALIX! 🚀**

---
**Versión**: 1.1 WebSocket Ready  
**Última actualización**: Mayo 2026
