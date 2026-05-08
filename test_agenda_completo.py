#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba completo del Sistema de Agenda VITALIX
Prueba todas las funcionalidades incluyendo Google Calendar
"""

import os
import datetime
import subprocess
import sys
from pathlib import Path

def instalar_dependencias():
    """Instala las dependencias necesarias"""
    print("📦 Instalando dependencias...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install",
            "google-api-python-client", "google-auth-httplib2",
            "google-auth-oauthlib", "pytz", "jinja2"
        ])
        print("✅ Dependencias instaladas")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando dependencias: {e}")
        return False

def probar_sistema_base():
    """Prueba el sistema base de agenda"""
    print("\n" + "="*60)
    print("🧪 PRUEBA SISTEMA BASE DE AGENDA")
    print("="*60)

    try:
        from agenda_vitalix import probar_agenda
        probar_agenda()
        return True
    except Exception as e:
        print(f"❌ Error en sistema base: {e}")
        return False

def probar_google_calendar():
    """Prueba la integración con Google Calendar"""
    print("\n" + "="*60)
    print("🧪 PRUEBA GOOGLE CALENDAR INTEGRATION")
    print("="*60)

    try:
        from google_calendar_integration import probar_google_calendar
        probar_google_calendar()
        return True
    except Exception as e:
        print(f"❌ Error en Google Calendar: {e}")
        return False

def probar_servidor_web():
    """Prueba el servidor web (inicia y detiene rápidamente)"""
    print("\n" + "="*60)
    print("🧪 PRUEBA SERVIDOR WEB")
    print("="*60)

    try:
        # Importar y probar inicialización
        from agenda_server import inicializar_sistema
        inicializar_sistema()
        print("✅ Servidor web inicializado correctamente")
        return True
    except Exception as e:
        print(f"❌ Error en servidor web: {e}")
        return False

def crear_archivo_readme():
    """Crea un README con instrucciones completas"""
    readme_content = """# Sistema de Agenda VITALIX

Sistema completo de agendamiento para MD Estética con integración a Google Calendar.

## 🚀 Características

- ✅ Gestión completa de empleados y especialidades
- ✅ Configuración flexible de horarios por empleado
- ✅ Verificación automática de disponibilidad
- ✅ Integración con Google Calendar de Buenos Aires, Argentina
- ✅ API REST completa
- ✅ Interfaz web para clientes, empleados y administradores
- ✅ Sincronización automática de eventos

## 📋 Requisitos

- Python 3.8+
- Credenciales de Google Cloud Console (opcional, para Google Calendar)

## 🛠️ Instalación

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configurar Google Calendar (Opcional):**
   - Ve a [Google Cloud Console](https://console.cloud.google.com/)
   - Crea un proyecto o selecciona uno existente
   - Habilita la Google Calendar API
   - Crea credenciales OAuth 2.0 (tipo Desktop application)
   - Descarga el archivo JSON y guárdalo como `credentials.json`

## 🎯 Uso

### 1. Probar el Sistema

```bash
# Probar sistema base
python agenda_vitalix.py

# Probar con Google Calendar
python google_calendar_integration.py

# Probar servidor web
python agenda_server.py
```

### 2. Ejecutar Servidor Web

```bash
python agenda_server.py
```

Accede a:
- **Agendamiento para clientes:** http://localhost:8001/
- **Panel de empleados:** http://localhost:8001/empleados
- **Panel de administración:** http://localhost:8001/admin
- **API Documentation:** http://localhost:8001/docs

### 3. Ejecutar Todas las Pruebas

```bash
python test_agenda_completo.py
```

## 📁 Estructura del Proyecto

```
vitalix-agenda/
├── agenda_vitalix.py              # Sistema base de agenda
├── google_calendar_integration.py # Integración Google Calendar
├── agenda_server.py              # Servidor web FastAPI
├── test_agenda_completo.py        # Script de pruebas completo
├── requirements.txt                # Dependencias Python
├── credentials.json               # Credenciales Google (opcional)
├── token.json                    # Token OAuth Google (generado)
├── data/                         # Datos persistentes
│   ├── empleados.json
│   ├── especialidades.json
│   └── citas.json
├── templates/                    # Templates HTML
│   ├── cliente_agendar.html
│   ├── empleados_panel.html
│   └── admin_panel.html
└── static/                       # Archivos estáticos
```

## 👥 Empleados y Especialidades

### Especialidades Disponibles
- **Limpieza Facial Profunda**: Eliminación de impurezas y puntos negros
- **Depilación Láser Soprano**: Eliminación definitiva del vello
- **Peeling Químico**: Renovación celular y eliminación de manchas
- **Criolipólisis**: Reducción de grasa localizada
- **Masajes Relajantes**: Masajes terapéuticos

### Empleados de Ejemplo
- **María González**: Especialista en Limpieza Facial y Peeling Químico
- **Carlos Rodríguez**: Especialista en Depilación Láser y Criolipólisis
- **Ana López**: Especialista general (todas las especialidades)

## 📅 Funcionalidades de Agenda

### Para Clientes
- Buscar tratamientos por especialidad
- Ver empleados disponibles
- Seleccionar fecha y horario disponible
- Agendar cita con confirmación automática
- Recibir recordatorios por email

### Para Empleados
- Configurar horarios de atención por día de la semana
- Ver citas agendadas
- Gestionar disponibilidad

### Para Administradores
- Agregar nuevos empleados
- Asignar especialidades
- Ver estadísticas generales
- Exportar datos del sistema

## 🔗 API REST

### Endpoints Principales

#### Especialidades
- `GET /api/especialidades` - Lista todas las especialidades

#### Empleados
- `GET /api/empleados` - Lista empleados activos
- `GET /api/empleados/{especialidad_id}` - Empleados por especialidad
- `POST /api/empleados` - Crear nuevo empleado
- `PUT /api/empleados/{id}/horarios` - Actualizar horarios

#### Citas
- `GET /api/citas/empleado/{id}` - Citas de un empleado
- `POST /api/citas` - Agendar nueva cita
- `DELETE /api/citas/{id}` - Cancelar cita

#### Horarios
- `GET /api/horarios-disponibles/{empleado_id}/{fecha}` - Horarios disponibles

## 🌐 Google Calendar Integration

Cuando está configurado, el sistema:

1. **Crea eventos automáticamente** en Google Calendar al agendar citas
2. **Envía invitaciones** al cliente y empleado
3. **Configura recordatorios** (1 día y 1 hora antes)
4. **Sincroniza zona horaria** de Buenos Aires, Argentina
5. **Permite cancelación** con eliminación automática del evento

### Configuración de Zona Horaria

El sistema está configurado para la zona horaria `America/Argentina/Buenos_Aires` y maneja automáticamente:
- Horario de verano/invierno
- Conversiones de fecha/hora
- Sincronización con Google Calendar

## 🧪 Testing

### Pruebas Automáticas

```bash
# Ejecutar todas las pruebas
python test_agenda_completo.py
```

### Pruebas Manuales

1. **Sistema Base:**
   ```bash
   python agenda_vitalix.py
   ```

2. **Google Calendar:**
   ```bash
   python google_calendar_integration.py
   ```

3. **Servidor Web:**
   - Iniciar: `python agenda_server.py`
   - Acceder a http://localhost:8001/
   - Probar agendamiento completo

## 📊 Datos de Ejemplo

El sistema incluye datos de ejemplo que se cargan automáticamente:

- 3 empleados con especialidades asignadas
- Horarios de atención configurados
- Especialidades completas con descripciones

## 🔧 Configuración Avanzada

### Variables de Entorno

```bash
# Puerto del servidor (default: 8001)
export VITALIX_PORT=8001

# Directorio de datos (default: ./data)
export VITALIX_DATA_DIR=./data

# Credenciales Google Calendar
export GOOGLE_CREDENTIALS_FILE=credentials.json
```

### Personalización

- **Horarios:** Modificar en `agenda_vitalix.py`
- **Especialidades:** Agregar en datos de ejemplo
- **Templates:** Personalizar en carpeta `templates/`
- **Estilos:** Modificar CSS en templates HTML

## 🆘 Solución de Problemas

### Google Calendar no funciona

1. Verificar que `credentials.json` existe
2. Ejecutar `python google_calendar_integration.py` para autenticar
3. Revisar permisos en Google Cloud Console

### Errores de zona horaria

- El sistema usa `America/Argentina/Buenos_Aires`
- Verificar que `pytz` esté instalado
- Revisar configuración del sistema operativo

### Problemas con templates

- Verificar que Jinja2 esté instalado
- Revisar permisos de escritura en carpeta `templates/`

## 📝 Notas de Desarrollo

- El sistema guarda datos en archivos JSON locales
- Google Calendar es opcional pero recomendado
- La API REST es completamente funcional
- Las interfaces web son responsive y modernas

## 🤝 Contribución

Para contribuir al proyecto:

1. Fork el repositorio
2. Crea una rama para tu feature
3. Realiza tus cambios
4. Ejecuta las pruebas
5. Envía un Pull Request

## 📄 Licencia

Este proyecto es parte de VITALIX - Sistema de gestión para MD Estética.

---

**Desarrollado con ❤️ para MD Estética**
"""

    with open("README_AGENDA.md", "w", encoding="utf-8") as f:
        f.write(readme_content)

    print("✅ README creado: README_AGENDA.md")

def main():
    """Función principal de pruebas"""
    print("🎯 VITALIX AGENDA - PRUEBAS COMPLETAS")
    print("="*60)

    # Cambiar al directorio del proyecto
    os.chdir(Path(__file__).parent)

    # Instalar dependencias
    if not instalar_dependencias():
        return False

    # Probar componentes
    resultados = []

    print("\n🔄 Ejecutando pruebas...")

    # Sistema base
    resultados.append(("Sistema Base", probar_sistema_base()))

    # Google Calendar
    resultados.append(("Google Calendar", probar_google_calendar()))

    # Servidor web
    resultados.append(("Servidor Web", probar_servidor_web()))

    # Crear README
    crear_archivo_readme()

    # Resultados finales
    print("\n" + "="*60)
    print("📊 RESULTADOS DE PRUEBAS")
    print("="*60)

    exitosos = 0
    for nombre, resultado in resultados:
        status = "✅ PASÓ" if resultado else "❌ FALLÓ"
        print(f"{nombre}: {status}")
        if resultado:
            exitosos += 1

    print(f"\n📈 {exitosos}/{len(resultados)} pruebas pasaron")

    if exitosos == len(resultados):
        print("\n🎉 ¡Todas las pruebas pasaron exitosamente!")
        print("\n🚀 Para usar el sistema:")
        print("   1. python agenda_server.py")
        print("   2. Abrir http://localhost:8001/")
        return True
    else:
        print("\n⚠️  Algunas pruebas fallaron. Revisa los errores arriba.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)