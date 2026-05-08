# 🚀 VITALIX PoC - GUÍA DE INICIO RÁPIDO

## 1️⃣ SETUP INICIAL (5 minutos)

### Paso 1: Instalar dependencias
```powershell
cd "c:\Users\grise\Proyectos\Procesamiento del Habla"
pip install -r requirements.txt
```

### Paso 2: Obtener API Key de OpenAI
1. Ve a: https://platform.openai.com/api-keys
2. Crea una nueva API key
3. Cópiala

### Paso 3: Configurar API Key en PowerShell
```powershell
# Opción A: Temporal (solo esta sesión)
$env:OPENAI_API_KEY="sk-tu-api-key-aqui"

# Opción B: Permanente (agregar a tu perfil)
Add-Content -Path $PROFILE -Value '$env:OPENAI_API_KEY="sk-tu-api-key-aqui"'
. $PROFILE  # Recargar el perfil
```

---

## 2️⃣ PRIMERAS PRUEBAS

### Test Automático (Recomendado)
```powershell
python vitalix_poc.py --test
```

**Qué hace**: Prueba 5 preguntas predefinidas y muestra respuestas de VITALIX.

### Chat Interactivo
```powershell
python vitalix_poc.py
```

**Qué hace**: Abre un chat interactivo donde podés escribir preguntas libremente.

Ejemplos de preguntas para probar:
- "Tengo muchos puntos negros en la nariz, ¿qué me recomendás?"
- "¿Qué tengo que hacer antes del láser?"
- "Quiero relajarme después del trabajo"
- "¿Cómo elimino manchas de mi cara?"

**Para salir del chat**: Escribe `salir` o presiona Ctrl+C

---

## 3️⃣ TRABAJAR CON EXCEL

### Generar archivo Excel con el catálogo
```powershell
python catalogo_utils.py --generar catalogo_vitalix.xlsx
```

**Qué genera**: Un Excel con estructura lista para copiar/pegar en tu sistema.

### Cargar datos desde Excel
```powershell
python catalogo_utils.py --cargar catalogo_vitalix.xlsx
```

### Ver el catálogo actual
```powershell
python catalogo_utils.py --mostrar
```

---

## 4️⃣ FLUJO DE TRABAJO RECOMENDADO

```
┌─────────────────────────────────────┐
│ 1. Ejecutar test automático         │
│    python vitalix_poc.py --test     │
└──────────────┬──────────────────────┘
               │
               ✅ Si funciona...
               │
┌──────────────▼──────────────────────┐
│ 2. Probar chat interactivo          │
│    python vitalix_poc.py            │
└──────────────┬──────────────────────┘
               │
               ✅ Si todo OK...
               │
┌──────────────▼──────────────────────┐
│ 3. Generar catálogo Excel           │
│    python catalogo_utils.py         │
│    --generar                        │
└──────────────┬──────────────────────┘
               │
               ✅ Listo para producción
               │
┌──────────────▼──────────────────────┐
│ 4. Integrar con tu frontend         │
│    (Socket, API, etc.)              │
└─────────────────────────────────────┘
```

---

## 5️⃣ ARCHIVOS DEL PROYECTO

```
📁 Procesamiento del Habla/
├── 📄 vitalix_poc.py          ← Script PRINCIPAL (LangChain + FAISS)
├── 📄 catalogo_utils.py       ← Utilidades para Excel
├── 📄 requirements.txt        ← Dependencias Python
├── 📄 README.md              ← Documentación completa
├── 📄 QUICKSTART.md          ← Este archivo
└── 📄 catalogo_vitalix.xlsx  ← Excel generado (después de --generar)
```

---

## 6️⃣ TROUBLESHOOTING

### ❌ Error: "ModuleNotFoundError: No module named 'langchain'"
```powershell
pip install langchain langchain-openai langchain-community faiss-cpu openai
```

### ❌ Error: "OpenAI API key not found"
```powershell
# Verifica que la variable esté configurada:
$env:OPENAI_API_KEY

# Si está vacía, asigna tu key:
$env:OPENAI_API_KEY="sk-xxx..."
```

### ❌ Error: "No module named 'openpyxl'"
```powershell
pip install openpyxl pandas
```

### ❌ Respuestas inconsistentes de VITALIX
- Aumenta el número de embeddings con mejor información en `keywords`
- Revisa que cada tratamiento tenga keywords relevantes
- Prueba con frases más descriptivas

---

## 7️⃣ PRÓXIMOS PASOS (DESPUÉS DEL PoC)

### Integración con WebSocket
```python
# Tu frontend se conectará así:
ws = WebSocket("ws://localhost:8000/chat")
ws.send("Tengo puntos negros en la nariz")
# Recibe: Respuesta de VITALIX
```

### Base de datos
```python
# Guardar conversaciones:
INSERT INTO chats (usuario, pregunta, respuesta_vitalix) VALUES (...)
```

### API REST
```python
# Endpoint para frontend:
POST /api/vitalix/ask
{"pregunta": "¿Qué me recomendás?"}
→ {"tratamiento": "...", "respuesta": "..."}
```

---

## 📞 RECORDATORIOS

- ✅ La API key de OpenAI **cuesta dinero** por uso (aunque es muy barato)
- ✅ FAISS es **LOCAL**, no requiere conexión externa después de inicializar
- ✅ El catálogo se puede **ampliar fácilmente** editando `CATALOGO_TRATAMIENTOS`
- ✅ Los embeddings se **cachean automáticamente** en memoria

---

**¿Dudas?** Revisar el `README.md` para documentación completa.

**¿Listo?** 🎯 Ejecuta: `python vitalix_poc.py --test`
