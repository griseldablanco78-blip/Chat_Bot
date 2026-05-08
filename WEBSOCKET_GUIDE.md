# 🔌 VITALIX WebSocket - Guía de Integración

## ¿Qué es WebSocket?

WebSocket es un protocolo que permite **comunicación bidireccional en tiempo real** entre cliente y servidor. Perfecto para chat, notificaciones y aplicaciones interactivas.

```
Cliente (Frontend)  ←→  WebSocket  ←→  Servidor (VITALIX)
   HTML/JS                 (TCP)         Python/FastAPI
```

---

## 🚀 INICIO RÁPIDO

### 1. Instalar dependencias
```powershell
pip install -r requirements.txt
```

### 2. Iniciar el servidor WebSocket
```powershell
python vitalix_server.py

# O en puerto específico:
python vitalix_server.py 8000
```

**Output esperado**:
```
============================================================
🚀 INICIANDO VITALIX WEBSOCKET SERVER
============================================================
✅ VITALIX inicializado con 5 tratamientos
🌐 Servidor escuchando en: ws://localhost:8000/ws
============================================================
```

### 3. En OTRA terminal, conectar cliente
```powershell
python vitalix_client.py

# O ejecutar tests automáticos:
python vitalix_client.py --test
```

---

## 📨 PROTOCOLO DE MENSAJES

### Formato de mensaje (Client → Server)
```json
{
  "tipo": "pregunta",
  "contenido": "tu mensaje aquí"
}
```

### Tipos válidos de solicitud

#### 1. **Pregunta** (tipo: "pregunta")
```json
{
  "tipo": "pregunta",
  "contenido": "Tengo puntos negros en la nariz"
}
```

**Respuesta del servidor**:
```json
{
  "tipo": "respuesta",
  "contenido": "💆 Limpieza Facial Profunda\n...",
  "timestamp": "2026-05-07T10:30:45.123456"
}
```

---

#### 2. **Catálogo** (tipo: "catalogo")
```json
{
  "tipo": "catalogo",
  "contenido": ""
}
```

**Respuesta**:
```json
{
  "tipo": "catalogo",
  "contenido": "=== CATÁLOGO VITALIX ===\n\n• Depilación Láser...",
  "timestamp": "2026-05-07T10:30:45.123456"
}
```

---

#### 3. **Información** (tipo: "info")
```json
{
  "tipo": "info",
  "contenido": ""
}
```

**Respuesta**:
```json
{
  "tipo": "info",
  "contenido": "VITALIX WebSocket Server v1.0\nTratamientos: 5...",
  "timestamp": "2026-05-07T10:30:45.123456"
}
```

---

#### 4. **Health Check** (tipo: "ping")
```json
{
  "tipo": "ping",
  "contenido": ""
}
```

**Respuesta**:
```json
{
  "tipo": "pong",
  "contenido": "pong",
  "timestamp": "2026-05-07T10:30:45.123456"
}
```

---

## 💻 CLIENTE JAVASCRIPT (Para tu Frontend)

### Ejemplo básico en HTML/JS

```html
<!DOCTYPE html>
<html>
<head>
    <title>VITALIX Chat</title>
</head>
<body>
    <h1>Chat VITALIX</h1>
    
    <div id="mensajes" style="border: 1px solid #ccc; height: 300px; overflow-y: auto; padding: 10px;">
        <!-- Aquí aparecen los mensajes -->
    </div>
    
    <input type="text" id="pregunta" placeholder="Tu pregunta...">
    <button onclick="enviarPregunta()">Enviar</button>

    <script>
        let ws = new WebSocket("ws://localhost:8000/ws");
        
        ws.onopen = () => {
            console.log("✅ Conectado a VITALIX");
            agregarMensaje("Sistema", "Conectado a VITALIX");
        };
        
        ws.onmessage = (evento) => {
            const datos = JSON.parse(evento.data);
            agregarMensaje("VITALIX", datos.contenido);
        };
        
        ws.onerror = (error) => {
            console.error("❌ Error:", error);
            agregarMensaje("Error", "No se pudo conectar al servidor");
        };
        
        function enviarPregunta() {
            const pregunta = document.getElementById("pregunta").value;
            if (!pregunta) return;
            
            agregarMensaje("Vos", pregunta);
            
            // Enviar mensaje al servidor
            ws.send(JSON.stringify({
                "tipo": "pregunta",
                "contenido": pregunta
            }));
            
            document.getElementById("pregunta").value = "";
        }
        
        function agregarMensaje(autor, contenido) {
            const div = document.getElementById("mensajes");
            const p = document.createElement("p");
            p.innerHTML = `<b>${autor}:</b> ${contenido}`;
            div.appendChild(p);
            div.scrollTop = div.scrollHeight;
        }
    </script>
</body>
</html>
```

---

## 🐍 CLIENTE PYTHON (Para testing)

Ya incluido en `vitalix_client.py`:

```python
import asyncio
from vitalix_client import VitalixClient

async def main():
    cliente = VitalixClient("ws://localhost:8000/ws")
    
    if await cliente.conectar():
        await cliente.hacer_pregunta("¿Qué me recomendás?")
        await cliente.desconectar()

asyncio.run(main())
```

---

## 📊 ENDPOINTS HTTP (REST API)

El servidor WebSocket también expone endpoints HTTP:

### GET `/`
Información del servidor
```json
{
  "titulo": "VITALIX WebSocket Server",
  "version": "1.0",
  "websocket": "ws://localhost:8000/ws",
  "tratamientos": 5
}
```

### GET `/salud`
Health check
```json
{
  "estado": "ok",
  "vector_store_inicializado": true,
  "tratamientos_cargados": 5,
  "conexiones_activas": 2
}
```

### GET `/catalogo`
Lista completa de tratamientos
```json
{
  "total": 5,
  "tratamientos": [
    {
      "id": 1,
      "nombre": "Depilación Láser Soprano",
      "categoria": "Corporal",
      "precio": "$15.000"
    },
    ...
  ]
}
```

---

## 🔧 CONFIGURACIÓN AVANZADA

### Puerto personalizado
```powershell
python vitalix_server.py 9000  # Usar puerto 9000
```

### Logs más detallados
```powershell
# En vitalix_server.py, cambiar:
# log_level="info" → log_level="debug"
python vitalix_server.py
```

### Permitir conexiones remotas
```python
# En vitalix_server.py, cambiar:
# host="0.0.0.0"  ← Permite cualquier IP
# host="127.0.0.1" ← Solo localhost
```

---

## ✅ CHECKLIST DE DEPLOYMENT

- [ ] Servidor WebSocket corriendo en producción
- [ ] Frontend conectando a `ws://tuservidor.com/ws`
- [ ] Validar API key de OpenAI configurada
- [ ] FAISS cargando catálogo correctamente
- [ ] Logs monitoreados
- [ ] Rate limiting configurado (opcional)
- [ ] SSL/TLS para WebSocket seguro: `wss://`
- [ ] Base de datos para persistencia (opcional)

---

## 🆘 TROUBLESHOOTING

### Error: "Connection refused"
```
❌ El servidor no está corriendo
✅ Ejecuta: python vitalix_server.py
```

### Error: "OPENAI_API_KEY not found"
```powershell
$env:OPENAI_API_KEY="sk-tu-clave"
```

### Servidor recibe conexión pero no responde
```
✅ Verificar logs del servidor
✅ Revisar que VITALIX se inicializó correctamente
✅ Hacer ping: ws.send({"tipo": "ping", "contenido": ""})
```

### Cliente JavaScript recibe datos pero no son JSON
```javascript
// Validar respuesta:
try {
    const datos = JSON.parse(evento.data);
} catch(e) {
    console.error("Respuesta no es JSON:", evento.data);
}
```

---

## 📈 PRÓXIMOS PASOS

1. **Base de datos**: Guardar conversaciones en PostgreSQL
2. **Autenticación**: Implementar JWT para usuarios
3. **Rate limiting**: Evitar abuso con límites de solicitudes
4. **Caché**: Guardar embeddings para optimizar
5. **Escalabilidad**: Usar Redis para múltiples workers
6. **Monitoreo**: Integrar Prometheus/Grafana

---

## 📞 REFERENCIAS

- FastAPI: https://fastapi.tiangolo.com/
- WebSockets: https://developer.mozilla.org/es/docs/Web/API/WebSocket
- Uvicorn: https://www.uvicorn.org/
- Python websockets: https://websockets.readthedocs.io/

---

**Versión**: 1.0 PoC  
**Última actualización**: Mayo 2026
