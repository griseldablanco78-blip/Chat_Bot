# 🎯 VITALIX - PoC Completo para MD Estética

> Chatbot IA con LangChain + FAISS + WebSocket para responder sobre tratamientos estéticos

---

## 📦 Qué Incluye Este Proyecto

**Todo lo que necesitás para un PoC profesional:**

- ✅ **LLM Integration** (OpenAI Embeddings)
- ✅ **Vector Search** (FAISS)
- ✅ **WebSocket Server** (FastAPI)
- ✅ **Web UI** (HTML5 Chat)
- ✅ **Python Client** (Testing)
- ✅ **CLI Chat** (Local)
- ✅ **Excel Integration** (Catálogo)

---

## 🚀 Inicio en 30 segundos

### 1. Instalar
```powershell
pip install -r requirements.txt
```

### 2. Configurar OpenAI
```powershell
$env:OPENAI_API_KEY="sk-tu-clave-aqui"
```

### 3. Ejecutar (elige una)

**Opción A: Chat Local**
```powershell
python vitalix_poc.py
```

**Opción B: WebSocket (Recomendado)**
```powershell
# Terminal 1
python vitalix_server.py

# Terminal 2
python vitalix_client.py

# Navegador
# Abre chat.html
```

**Opción C: Setup Asistido**
```powershell
python setup.py
```

---

## 📂 Archivos del Proyecto

| Archivo | Función | Usar Cuando |
|---------|---------|------------|
| `vitalix_poc.py` | Core (LangChain + FAISS) | Testing local rápido |
| `vitalix_server.py` | Servidor WebSocket | Producción/Demostración |
| `vitalix_client.py` | Cliente Python | Testing automático |
| `chat.html` | Web UI | Demostración bonita |
| `setup.py` | Setup interactivo | Primera vez |
| `demo.py` | Menú de opciones | Elegir qué probar |
| `catalogo_utils.py` | Excel integration | Importar/exportar catálogo |

---

## 📚 Documentación

| Archivo | Contenido |
|---------|----------|
| `README.md` | Documentación técnica completa |
| `QUICKSTART.md` | Guía de 5 minutos |
| `WEBSOCKET_GUIDE.md` | Protocolo y ejemplos WebSocket |
| `WEBSOCKET_QUICKSTART.md` | Setup WebSocket paso a paso |
| `INDEX.md` | Este archivo (guía visual) |

---

## 🎯 Flujos de Trabajo

### Flujo 1: Testing Local (Sin Servidor)
```
Usuario Pregunta
    ↓
[vitalix_poc.py]
    ↓
FAISS Busca Similar
    ↓
Respuesta VITALIX
```
⏱️ Rápido, sin dependencias

---

### Flujo 2: WebSocket en Tiempo Real
```
Cliente (HTML/Python)
    ↓
WebSocket Connection
    ↓
[vitalix_server.py] FastAPI
    ↓
FAISS + OpenAI
    ↓
Respuesta en Tiempo Real
```
⏱️ Ideal para producción

---

### Flujo 3: Excel → VITALIX
```
catalogo_vitalix.xlsx
    ↓
[catalogo_utils.py]
    ↓
[vitalix_server.py]
    ↓
Chat
```
⏱️ Para integración con tu sistema

---

## 🧪 Testing

### Test Local (Sin WebSocket)
```powershell
python vitalix_poc.py --test
```

### Test WebSocket
```powershell
# Terminal 1
python vitalix_server.py

# Terminal 2
python vitalix_client.py --test
```

### Demo Interactiva
```powershell
python demo.py
```

---

## 🔌 Integraciones Posibles

### Con Frente (Ya Soportado)
- ✅ HTML/JavaScript (chat.html)
- ✅ Python (vitalix_client.py)
- ✅ Cualquier WebSocket Client

### Con Backend
- 🔄 API REST (Fácil de agregar)
- 🔄 Base de datos (PostgreSQL)
- 🔄 Autenticación (JWT)
- 🔄 Rate limiting

### Con Infraestructura
- 🔄 Docker
- 🔄 Kubernetes
- 🔄 CI/CD
- 🔄 Monitoreo (Prometheus)

---

## ⚙️ Configuración

### OpenAI API Key
```powershell
# Una sola vez:
$env:OPENAI_API_KEY="sk-tu-clave"

# O crear .env file:
# OPENAI_API_KEY=sk-tu-clave
```

### Puerto del Servidor
```powershell
python vitalix_server.py 9000  # Usar puerto 9000
```

### Cambiar URL WebSocket
```javascript
// En chat.html:
const WS_URL = "ws://tuservidor.com:8000/ws";
```

---

## 📊 Catálogo Actual

```
1. Depilación Láser Soprano      (Corporal)     $15.000
2. Limpieza Facial Profunda      (Facial)       $8.500
3. Criolipólisis Plana           (Reductor)     $22.000
4. Peeling Químico               (Facial)       $12.000
5. Combo Full Relax              (Combo)        $18.500
```

**Agregar nuevo tratamiento**: Editar `CATALOGO_TRATAMIENTOS` en `vitalix_poc.py`

---

## 🆘 Solución Rápida de Problemas

| Problema | Comando |
|----------|---------|
| "No module named 'X'" | `pip install -r requirements.txt` |
| API Key error | `$env:OPENAI_API_KEY="sk-..."` |
| Conexión rehusada | `python vitalix_server.py` |
| Puerto en uso | `python vitalix_server.py 9000` |
| Respuestas lentas | Espera 10s (primera cache) |

---

## ✅ Checklist Final

- [ ] Python 3.9+ instalado
- [ ] `pip install -r requirements.txt` sin errores
- [ ] OpenAI API Key configurada
- [ ] `python vitalix_poc.py --test` funciona
- [ ] Puedo hacer preguntas y recibo respuestas
- [ ] Chat HTML se abre en navegador
- [ ] WebSocket conecta correctamente

---

## 🎓 Aprendizaje Progresivo

### Nivel 1: Básico
1. Lee QUICKSTART.md
2. Ejecuta `python vitalix_poc.py --test`
3. Prueba chat local
4. ✅ Entiendes cómo funciona VITALIX

### Nivel 2: Intermedio
1. Lee WEBSOCKET_QUICKSTART.md
2. Inicia servidor WebSocket
3. Conecta cliente Python
4. ✅ Entiendes arquitectura cliente-servidor

### Nivel 3: Avanzado
1. Lee WEBSOCKET_GUIDE.md
2. Modifica chat.html
3. Integra con tu frontend
4. ✅ Listo para producción

---

## 🔗 Enlaces Útiles

- **Documentación Técnica**: [README.md](README.md)
- **Inicio Rápido**: [QUICKSTART.md](QUICKSTART.md)
- **WebSocket Guía**: [WEBSOCKET_GUIDE.md](WEBSOCKET_GUIDE.md)
- **OpenAI API**: https://platform.openai.com/docs/
- **LangChain**: https://python.langchain.com/
- **FAISS**: https://ai.meta.com/tools/faiss/
- **FastAPI**: https://fastapi.tiangolo.com/

---

## 🚀 Próximos Pasos

### Para Demostración
1. Ejecutar `python setup.py`
2. Seleccionar "Abrir Chat"
3. Mostrar a stakeholders

### Para Integración
1. Ver `WEBSOCKET_GUIDE.md`
2. Integrar con tu frontend
3. Agregar base de datos
4. Deployar a producción

### Para Producción
1. Agregar autenticación
2. Implementar logging
3. Agregar monitoreo
4. Configurar rate limiting
5. Setup CI/CD

---

## 📞 Soporte

**¿Qué necesitás?**

- 🔧 Configuración técnica → Ver README.md
- 🚀 Inicio rápido → Ver QUICKSTART.md
- 🔌 WebSocket → Ver WEBSOCKET_GUIDE.md
- 💻 Integración frontend → Ver chat.html
- 🧪 Testing → Ejecutar demo.py

---

## 🎉 ¿Listo?

```powershell
# La forma más rápida:
python setup.py

# O directamente:
python vitalix_poc.py --test
```

**¡Disfruta VITALIX! 🚀**

---

**Versión**: 1.1 WebSocket Ready  
**Última actualización**: Mayo 2026  
**Mantenedor**: Tu Nombre  
**Licencia**: MIT (Cambiar según necesites)
