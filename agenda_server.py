#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor Web para Sistema de Agenda VITALIX
Interfaz web para empleados y clientes
"""

import os
import json
import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path
from fastapi import FastAPI, HTTPException, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

# Importar módulos de agenda
from agenda_vitalix import GestorAgenda, inicializar_datos_ejemplo
from google_calendar_integration import AgendaConGoogleCalendar, GoogleCalendarManager

# ============================================================================
# MODELOS DE API
# ============================================================================

class CitaRequest(BaseModel):
    cliente_nombre: str
    cliente_email: str
    empleado_id: str
    especialidad_id: str
    fecha_hora: datetime.datetime
    duracion_minutos: int = 60
    cliente_telefono: Optional[str] = None
    notas: Optional[str] = None

class HorarioRequest(BaseModel):
    dia_semana: int
    hora_inicio: str
    hora_fin: str
    activo: bool = True

class EmpleadoRequest(BaseModel):
    nombre: str
    apellido: str
    email: str
    especialidades: List[str]
    telefono: Optional[str] = None

# ============================================================================
# CONFIGURACIÓN DEL SERVIDOR
# ============================================================================

app = FastAPI(
    title="VITALIX Agenda API",
    description="Sistema de agendamiento integrado con Google Calendar",
    version="1.0.0"
)

# Crear directorios necesarios
static_dir = Path("static")
templates_dir = Path("templates")
static_dir.mkdir(exist_ok=True)
templates_dir.mkdir(exist_ok=True)

# Configurar archivos estáticos y templates
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
templates = Jinja2Templates(directory=str(templates_dir), context_processors=None)
templates.env.cache = None  # Deshabilitar cache para evitar problemas

# ============================================================================
# VARIABLES GLOBALES
# ============================================================================

gestor_agenda = None
gestor_google = None

# ============================================================================
# FUNCIONES DE INICIALIZACIÓN
# ============================================================================

def inicializar_sistema():
    """Inicializa el sistema de agenda"""
    global gestor_agenda, gestor_google

    print("🚀 Inicializando sistema de agenda VITALIX...")

    # Inicializar gestor base
    gestor_agenda = inicializar_datos_ejemplo()

    # Intentar inicializar Google Calendar
    try:
        if Path('credentials.json').exists():
            gestor_google = AgendaConGoogleCalendar(gestor_agenda)
            print("✅ Google Calendar integrado")
        else:
            print("⚠️  Google Calendar no configurado (credentials.json no encontrado)")
    except Exception as e:
        print(f"⚠️  Error inicializando Google Calendar: {e}")

    print("✅ Sistema inicializado")

# ============================================================================
# ENDPOINTS DE LA API
# ============================================================================

@app.get("/api/especialidades")
async def obtener_especialidades():
    """Obtiene todas las especialidades disponibles"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    especialidades = gestor_agenda.obtener_especialidades()
    return {"especialidades": [especialidad.__dict__ for especialidad in especialidades]}

@app.get("/api/empleados")
async def obtener_empleados():
    """Obtiene todos los empleados activos"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    empleados = gestor_agenda.obtener_empleados()
    empleados_data = []

    for emp in empleados:
        # Obtener nombres de especialidades
        especialidades_nombres = []
        for esp_id in emp.especialidades:
            if esp_id in gestor_agenda.especialidades:
                especialidades_nombres.append(gestor_agenda.especialidades[esp_id].nombre)

        emp_dict = emp.__dict__.copy()
        emp_dict['especialidades_nombres'] = especialidades_nombres
        empleados_data.append(emp_dict)

    return {"empleados": empleados_data}

@app.get("/api/empleados/{especialidad_id}")
async def obtener_empleados_por_especialidad(especialidad_id: str):
    """Obtiene empleados que tienen una especialidad específica"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    empleados = gestor_agenda.obtener_empleados_por_especialidad(especialidad_id)
    empleados_data = []

    for emp in empleados:
        especialidades_nombres = []
        for esp_id in emp.especialidades:
            if esp_id in gestor_agenda.especialidades:
                especialidades_nombres.append(gestor_agenda.especialidades[esp_id].nombre)

        emp_dict = emp.__dict__.copy()
        emp_dict['especialidades_nombres'] = especialidades_nombres
        empleados_data.append(emp_dict)

    return {"empleados": empleados_data}

@app.get("/api/horarios-disponibles/{empleado_id}/{fecha}")
async def obtener_horarios_disponibles(empleado_id: str, fecha: str):
    """Obtiene horarios disponibles de un empleado para una fecha específica"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    try:
        fecha_obj = datetime.datetime.fromisoformat(fecha).date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de fecha inválido. Use YYYY-MM-DD")

    horarios = gestor_agenda.obtener_horarios_disponibles(empleado_id, fecha_obj)
    horarios_str = [h.isoformat() for h in horarios]

    return {"horarios": horarios_str}

@app.post("/api/citas")
async def agendar_cita(cita: CitaRequest):
    """Agenda una nueva cita"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    # Usar Google Calendar si está disponible
    if gestor_google:
        cita_id = gestor_google.agendar_cita_con_google(
            cliente_nombre=cita.cliente_nombre,
            cliente_email=cita.cliente_email,
            empleado_id=cita.empleado_id,
            especialidad_id=cita.especialidad_id,
            fecha_hora=cita.fecha_hora,
            duracion_minutos=cita.duracion_minutos,
            cliente_telefono=cita.cliente_telefono,
            notas=cita.notas
        )
    else:
        cita_id = gestor_agenda.agendar_cita(
            cliente_nombre=cita.cliente_nombre,
            cliente_email=cita.cliente_email,
            empleado_id=cita.empleado_id,
            especialidad_id=cita.especialidad_id,
            fecha_hora=cita.fecha_hora,
            duracion_minutos=cita.duracion_minutos,
            cliente_telefono=cita.cliente_telefono,
            notas=cita.notas
        )

    if not cita_id:
        raise HTTPException(status_code=400, detail="No se pudo agendar la cita. Verifique disponibilidad.")

    return {"cita_id": cita_id, "mensaje": "Cita agendada exitosamente"}

@app.get("/api/citas/empleado/{empleado_id}")
async def obtener_citas_empleado(empleado_id: str, fecha_desde: Optional[str] = None, fecha_hasta: Optional[str] = None):
    """Obtiene las citas de un empleado"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    fecha_desde_obj = None
    fecha_hasta_obj = None

    if fecha_desde:
        try:
            fecha_desde_obj = datetime.datetime.fromisoformat(fecha_desde).date()
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de fecha_desde inválido")

    if fecha_hasta:
        try:
            fecha_hasta_obj = datetime.datetime.fromisoformat(fecha_hasta).date()
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de fecha_hasta inválido")

    citas = gestor_agenda.obtener_citas_empleado(empleado_id, fecha_desde_obj, fecha_hasta_obj)
    citas_data = []

    for cita in citas:
        cita_dict = cita.__dict__.copy()
        cita_dict['fecha_hora'] = cita.fecha_hora.isoformat()

        # Agregar información del empleado y especialidad
        if cita.empleado_id in gestor_agenda.empleados:
            emp = gestor_agenda.empleados[cita.empleado_id]
            cita_dict['empleado_nombre'] = f"{emp.nombre} {emp.apellido}"

        if cita.especialidad_id in gestor_agenda.especialidades:
            esp = gestor_agenda.especialidades[cita.especialidad_id]
            cita_dict['especialidad_nombre'] = esp.nombre

        citas_data.append(cita_dict)

    return {"citas": citas_data}

@app.delete("/api/citas/{cita_id}")
async def cancelar_cita(cita_id: str):
    """Cancela una cita"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    if cita_id not in gestor_agenda.citas:
        raise HTTPException(status_code=404, detail="Cita no encontrada")

    # Usar Google Calendar si está disponible
    if gestor_google:
        exito = gestor_google.cancelar_cita_con_google(cita_id)
    else:
        gestor_agenda.citas[cita_id].estado = 'cancelada'
        gestor_agenda._guardar_citas()
        exito = True

    if exito:
        return {"mensaje": "Cita cancelada exitosamente"}
    else:
        raise HTTPException(status_code=500, detail="Error cancelando la cita")

# ============================================================================
# ENDPOINTS DE LA INTERFAZ WEB
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Página principal - Agendamiento para clientes"""
    try:
        with open(templates_dir / "cliente_agendar.html", "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content)
    except FileNotFoundError:
        return HTMLResponse("<h1>Error: Template no encontrado</h1>", status_code=500)

@app.get("/empleados", response_class=HTMLResponse)
async def empleados_panel(request: Request):
    """Panel de empleados para configurar horarios"""
    if not gestor_agenda:
        return HTMLResponse("<h1>Sistema no inicializado</h1>", status_code=500)

    try:
        with open(templates_dir / "empleados_panel.html", "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content)
    except FileNotFoundError:
        return HTMLResponse("<h1>Error: Template no encontrado</h1>", status_code=500)

@app.get("/admin", response_class=HTMLResponse)
async def admin_panel(request: Request):
    """Panel de administración"""
    if not gestor_agenda:
        return HTMLResponse("<h1>Sistema no inicializado</h1>", status_code=500)

    try:
        with open(templates_dir / "admin_panel.html", "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content)
    except FileNotFoundError:
        return HTMLResponse("<h1>Error: Template no encontrado</h1>", status_code=500)

# ============================================================================
# ENDPOINTS PARA CONFIGURACIÓN
# ============================================================================

@app.post("/api/empleados")
async def crear_empleado(empleado: EmpleadoRequest):
    """Crea un nuevo empleado"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    empleado_id = gestor_agenda.agregar_empleado(
        nombre=empleado.nombre,
        apellido=empleado.apellido,
        email=empleado.email,
        especialidades=empleado.especialidades,
        telefono=empleado.telefono
    )

    return {"empleado_id": empleado_id, "mensaje": "Empleado creado exitosamente"}

@app.put("/api/empleados/{empleado_id}/horarios")
async def actualizar_horarios_empleado(empleado_id: str, horarios: List[HorarioRequest]):
    """Actualiza los horarios de un empleado"""
    if not gestor_agenda:
        raise HTTPException(status_code=500, detail="Sistema no inicializado")

    if empleado_id not in gestor_agenda.empleados:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    # Convertir a objetos HorarioDisponible
    from agenda_vitalix import HorarioDisponible
    horarios_obj = [HorarioDisponible(**h.__dict__) for h in horarios]

    gestor_agenda.configurar_horarios_empleado(empleado_id, horarios_obj)

    return {"mensaje": "Horarios actualizados exitosamente"}

# ============================================================================
# ARCHIVOS ESTÁTICOS Y TEMPLATES
# ============================================================================

# Crear templates básicos si no existen
cliente_agendar_html = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agendar Cita - VITALIX</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select, textarea { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
        button { background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #2980b9; }
        .success { color: #27ae60; background: #d5f4e6; padding: 10px; border-radius: 4px; margin-top: 10px; }
        .error { color: #e74c3c; background: #fadbd8; padding: 10px; border-radius: 4px; margin-top: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>💆 Agendar Cita - VITALIX</h1>

        <form id="citaForm">
            <div class="form-group">
                <label for="cliente_nombre">Nombre completo:</label>
                <input type="text" id="cliente_nombre" required>
            </div>

            <div class="form-group">
                <label for="cliente_email">Email:</label>
                <input type="email" id="cliente_email" required>
            </div>

            <div class="form-group">
                <label for="cliente_telefono">Teléfono:</label>
                <input type="tel" id="cliente_telefono">
            </div>

            <div class="form-group">
                <label for="especialidad">Especialidad:</label>
                <select id="especialidad" required onchange="cargarEmpleados()">
                    <option value="">Seleccione una especialidad</option>
                </select>
            </div>

            <div class="form-group">
                <label for="empleado">Empleado:</label>
                <select id="empleado" required onchange="cargarHorarios()">
                    <option value="">Primero seleccione especialidad</option>
                </select>
            </div>

            <div class="form-group">
                <label for="fecha">Fecha:</label>
                <input type="date" id="fecha" required onchange="cargarHorarios()">
            </div>

            <div class="form-group">
                <label for="hora">Horario disponible:</label>
                <select id="hora" required>
                    <option value="">Primero seleccione empleado y fecha</option>
                </select>
            </div>

            <div class="form-group">
                <label for="notas">Notas adicionales:</label>
                <textarea id="notas" rows="3"></textarea>
            </div>

            <button type="submit">📅 Agendar Cita</button>
        </form>

        <div id="mensaje"></div>
    </div>

    <script>
        let especialidades = [];
        let empleados = [];
        let horarios = [];

        // Cargar especialidades al iniciar
        window.onload = function() {
            cargarEspecialidades();
        };

        async function cargarEspecialidades() {
            try {
                const response = await fetch('/api/especialidades');
                const data = await response.json();

                const select = document.getElementById('especialidad');
                select.innerHTML = '<option value="">Seleccione una especialidad</option>';

                data.especialidades.forEach(esp => {
                    const option = document.createElement('option');
                    option.value = esp.id;
                    option.textContent = esp.nombre;
                    select.appendChild(option);
                });

                especialidades = data.especialidades;
            } catch (error) {
                console.error('Error cargando especialidades:', error);
            }
        }

        async function cargarEmpleados() {
            const especialidadId = document.getElementById('especialidad').value;
            if (!especialidadId) return;

            try {
                const response = await fetch(`/api/empleados/${especialidadId}`);
                const data = await response.json();

                const select = document.getElementById('empleado');
                select.innerHTML = '<option value="">Seleccione un empleado</option>';

                data.empleados.forEach(emp => {
                    const option = document.createElement('option');
                    option.value = emp.id;
                    option.textContent = `${emp.nombre} ${emp.apellido}`;
                    select.appendChild(option);
                });

                empleados = data.empleados;
            } catch (error) {
                console.error('Error cargando empleados:', error);
            }
        }

        async function cargarHorarios() {
            const empleadoId = document.getElementById('empleado').value;
            const fecha = document.getElementById('fecha').value;
            if (!empleadoId || !fecha) return;

            try {
                const response = await fetch(`/api/horarios-disponibles/${empleadoId}/${fecha}`);
                const data = await response.json();

                const select = document.getElementById('hora');
                select.innerHTML = '<option value="">Seleccione un horario</option>';

                data.horarios.forEach(hora => {
                    const dt = new Date(hora);
                    const option = document.createElement('option');
                    option.value = hora;
                    option.textContent = dt.toLocaleString('es-AR', {
                        weekday: 'long',
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                    });
                    select.appendChild(option);
                });

                horarios = data.horarios;
            } catch (error) {
                console.error('Error cargando horarios:', error);
            }
        }

        document.getElementById('citaForm').addEventListener('submit', async function(e) {
            e.preventDefault();

            const formData = {
                cliente_nombre: document.getElementById('cliente_nombre').value,
                cliente_email: document.getElementById('cliente_email').value,
                cliente_telefono: document.getElementById('cliente_telefono').value,
                empleado_id: document.getElementById('empleado').value,
                especialidad_id: document.getElementById('especialidad').value,
                fecha_hora: document.getElementById('hora').value,
                duracion_minutos: 60,
                notas: document.getElementById('notas').value
            };

            try {
                const response = await fetch('/api/citas', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(formData)
                });

                const result = await response.json();
                const mensajeDiv = document.getElementById('mensaje');

                if (response.ok) {
                    mensajeDiv.className = 'success';
                    mensajeDiv.textContent = `✅ ${result.mensaje} (ID: ${result.cita_id})`;
                    // Limpiar formulario
                    document.getElementById('citaForm').reset();
                } else {
                    mensajeDiv.className = 'error';
                    mensajeDiv.textContent = `❌ Error: ${result.detail || 'Error desconocido'}`;
                }
            } catch (error) {
                console.error('Error:', error);
                document.getElementById('mensaje').className = 'error';
                document.getElementById('mensaje').textContent = '❌ Error de conexión';
            }
        });
    </script>
</body>
</html>
"""

empleados_panel_html = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Panel de Empleados - VITALIX</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1000px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; }
        .empleado-card { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 8px; }
        .horarios-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin-top: 10px; }
        .horario-item { background: #f8f9fa; padding: 8px; border-radius: 4px; font-size: 0.9em; }
        .btn { background: #3498db; color: white; padding: 8px 16px; border: none; border-radius: 4px; cursor: pointer; margin: 2px; }
        .btn:hover { background: #2980b9; }
        .btn-danger { background: #e74c3c; }
        .btn-danger:hover { background: #c0392b; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
        .dias-semana { display: flex; gap: 10px; flex-wrap: wrap; }
        .dia-checkbox { display: flex; align-items: center; gap: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>👥 Panel de Empleados - VITALIX</h1>

        <div id="empleados-list">
            <!-- Los empleados se cargarán aquí -->
        </div>
    </div>

    <script>
        let empleados = {{ empleados|tojson }};
        let especialidades = {{ especialidades|tojson }};

        // Crear mapa de especialidades
        const especialidadesMap = {};
        especialidades.forEach(esp => {
            especialidadesMap[esp.id] = esp.nombre;
        });

        const diasSemana = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];

        window.onload = function() {
            renderEmpleados();
        };

        function renderEmpleados() {
            const container = document.getElementById('empleados-list');
            container.innerHTML = '';

            empleados.forEach(emp => {
                const card = document.createElement('div');
                card.className = 'empleado-card';

                const especialidadesNombres = emp.especialidades.map(id => especialidadesMap[id] || id);

                card.innerHTML = `
                    <h3>${emp.nombre} ${emp.apellido}</h3>
                    <p><strong>Email:</strong> ${emp.email}</p>
                    <p><strong>Teléfono:</strong> ${emp.telefono || 'No especificado'}</p>
                    <p><strong>Especialidades:</strong> ${especialidadesNombres.join(', ')}</p>

                    <h4>Horarios Disponibles:</h4>
                    <div class="horarios-grid" id="horarios-${emp.id}">
                        ${renderHorarios(emp.horarios)}
                    </div>

                    <button class="btn" onclick="editarHorarios('${emp.id}')">✏️ Editar Horarios</button>
                    <button class="btn" onclick="verCitas('${emp.id}')">📅 Ver Citas</button>
                `;

                container.appendChild(card);
            });
        }

        function renderHorarios(horarios) {
            if (!horarios || horarios.length === 0) {
                return '<p style="color: #666; font-style: italic;">No hay horarios configurados</p>';
            }

            return horarios.map(h => `
                <div class="horario-item">
                    <strong>${diasSemana[h.dia_semana]}</strong><br>
                    ${h.hora_inicio} - ${h.hora_fin}
                    ${!h.activo ? '<br><em>(Inactivo)</em>' : ''}
                </div>
            `).join('');
        }

        function editarHorarios(empleadoId) {
            const empleado = empleados.find(e => e.id === empleadoId);
            if (!empleado) return;

            const modal = document.createElement('div');
            modal.style.cssText = `
                position: fixed; top: 0; left: 0; width: 100%; height: 100%;
                background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center;
                z-index: 1000;
            `;

            modal.innerHTML = `
                <div style="background: white; padding: 20px; border-radius: 8px; max-width: 500px; width: 90%;">
                    <h3>Editar Horarios - ${empleado.nombre} ${empleado.apellido}</h3>

                    <form id="horariosForm">
                        <div class="dias-semana">
                            ${diasSemana.map((dia, index) => `
                                <div class="dia-checkbox">
                                    <input type="checkbox" id="dia-${index}" ${esDiaActivo(empleado.horarios, index) ? 'checked' : ''}>
                                    <label for="dia-${index}">${dia}</label>
                                </div>
                            `).join('')}
                        </div>

                        <div class="form-group">
                            <label>Hora de inicio:</label>
                            <input type="time" id="hora_inicio" value="${getHoraInicio(empleado.horarios)}" required>
                        </div>

                        <div class="form-group">
                            <label>Hora de fin:</label>
                            <input type="time" id="hora_fin" value="${getHoraFin(empleado.horarios)}" required>
                        </div>

                        <button type="submit" class="btn">💾 Guardar</button>
                        <button type="button" class="btn btn-danger" onclick="cerrarModal()">❌ Cancelar</button>
                    </form>
                </div>
            `;

            document.body.appendChild(modal);

            document.getElementById('horariosForm').addEventListener('submit', async function(e) {
                e.preventDefault();

                const horarios = [];
                for (let i = 0; i < 7; i++) {
                    if (document.getElementById(`dia-${i}`).checked) {
                        horarios.push({
                            dia_semana: i,
                            hora_inicio: document.getElementById('hora_inicio').value,
                            hora_fin: document.getElementById('hora_fin').value,
                            activo: true
                        });
                    }
                }

                try {
                    const response = await fetch(`/api/empleados/${empleadoId}/horarios`, {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(horarios)
                    });

                    if (response.ok) {
                        empleado.horarios = horarios;
                        renderEmpleados();
                        cerrarModal();
                        alert('Horarios actualizados exitosamente');
                    } else {
                        alert('Error actualizando horarios');
                    }
                } catch (error) {
                    console.error('Error:', error);
                    alert('Error de conexión');
                }
            });
        }

        function esDiaActivo(horarios, diaSemana) {
            return horarios.some(h => h.dia_semana === diaSemana && h.activo);
        }

        function getHoraInicio(horarios) {
            const horario = horarios.find(h => h.activo);
            return horario ? horario.hora_inicio : '09:00';
        }

        function getHoraFin(horarios) {
            const horario = horarios.find(h => h.activo);
            return horario ? horario.hora_fin : '17:00';
        }

        function cerrarModal() {
            const modal = document.querySelector('[style*="position: fixed"]');
            if (modal) modal.remove();
        }

        function verCitas(empleadoId) {
            window.open(`/api/citas/empleado/${empleadoId}`, '_blank');
        }
    </script>
</body>
</html>
"""

admin_panel_html = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Panel de Administración - VITALIX</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .stat-card { background: #f8f9fa; padding: 15px; border-radius: 8px; text-align: center; }
        .stat-number { font-size: 2em; font-weight: bold; color: #3498db; }
        .btn { background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin: 5px; }
        .btn:hover { background: #2980b9; }
        .btn-success { background: #27ae60; }
        .btn-success:hover { background: #229954; }
        .section { margin: 30px 0; padding: 20px; border: 1px solid #eee; border-radius: 8px; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
        .checkbox-group { display: flex; flex-wrap: wrap; gap: 10px; }
        .checkbox-item { display: flex; align-items: center; gap: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>⚙️ Panel de Administración - VITALIX</h1>

        <!-- Estadísticas -->
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{{ empleados|length }}</div>
                <div>Empleados Activos</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ especialidades|length }}</div>
                <div>Especialidades</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ total_citas }}</div>
                <div>Total Citas</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ citas_hoy }}</div>
                <div>Citas Hoy</div>
            </div>
        </div>

        <!-- Estado de Google Calendar -->
        <div class="section">
            <h2>🔗 Integración Google Calendar</h2>
            {% if google_integrado %}
                <p style="color: #27ae60;">✅ Google Calendar está integrado y funcionando</p>
            {% else %}
                <p style="color: #e74c3c;">❌ Google Calendar no está configurado</p>
                <p>Para integrar Google Calendar:</p>
                <ol>
                    <li>Ve a <a href="https://console.cloud.google.com/" target="_blank">Google Cloud Console</a></li>
                    <li>Crea un proyecto o selecciona uno existente</li>
                    <li>Habilita la Google Calendar API</li>
                    <li>Crea credenciales OAuth 2.0 (tipo Desktop application)</li>
                    <li>Descarga el archivo JSON y guárdalo como 'credentials.json'</li>
                    <li>Reinicia el servidor</li>
                </ol>
            {% endif %}
        </div>

        <!-- Agregar Empleado -->
        <div class="section">
            <h2>👤 Agregar Nuevo Empleado</h2>
            <form id="nuevoEmpleadoForm">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                    <div class="form-group">
                        <label>Nombre:</label>
                        <input type="text" id="emp_nombre" required>
                    </div>
                    <div class="form-group">
                        <label>Apellido:</label>
                        <input type="text" id="emp_apellido" required>
                    </div>
                </div>

                <div class="form-group">
                    <label>Email:</label>
                    <input type="email" id="emp_email" required>
                </div>

                <div class="form-group">
                    <label>Teléfono:</label>
                    <input type="tel" id="emp_telefono">
                </div>

                <div class="form-group">
                    <label>Especialidades:</label>
                    <div class="checkbox-group">
                        {% for esp in especialidades %}
                            <div class="checkbox-item">
                                <input type="checkbox" id="esp_{{ esp.id }}" value="{{ esp.id }}">
                                <label for="esp_{{ esp.id }}">{{ esp.nombre }}</label>
                            </div>
                        {% endfor %}
                    </div>
                </div>

                <button type="submit" class="btn btn-success">➕ Agregar Empleado</button>
            </form>
        </div>

        <!-- Enlaces rápidos -->
        <div class="section">
            <h2>🔗 Enlaces Rápidos</h2>
            <a href="/" class="btn">📅 Agendar Cita (Cliente)</a>
            <a href="/empleados" class="btn">👥 Panel de Empleados</a>
            <button class="btn" onclick="exportarDatos()">📊 Exportar Datos</button>
        </div>
    </div>

    <script>
        document.getElementById('nuevoEmpleadoForm').addEventListener('submit', async function(e) {
            e.preventDefault();

            // Recopilar especialidades seleccionadas
            const especialidadesSeleccionadas = [];
            {% for esp in especialidades %}
                if (document.getElementById('esp_{{ esp.id }}').checked) {
                    especialidadesSeleccionadas.push('{{ esp.id }}');
                }
            {% endfor %}

            const formData = {
                nombre: document.getElementById('emp_nombre').value,
                apellido: document.getElementById('emp_apellido').value,
                email: document.getElementById('emp_email').value,
                telefono: document.getElementById('emp_telefono').value,
                especialidades: especialidadesSeleccionadas
            };

            try {
                const response = await fetch('/api/empleados', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(formData)
                });

                if (response.ok) {
                    alert('Empleado agregado exitosamente');
                    location.reload();
                } else {
                    const error = await response.json();
                    alert(`Error: ${error.detail || 'Error desconocido'}`);
                }
            } catch (error) {
                console.error('Error:', error);
                alert('Error de conexión');
            }
        });

        function exportarDatos() {
            // Crear un enlace para descargar los datos
            const data = {
                empleados: {{ empleados|tojson }},
                especialidades: {{ especialidades|tojson }},
                exportado_en: new Date().toISOString()
            };

            const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
            const url = URL.createObjectURL(blob);

            const a = document.createElement('a');
            a.href = url;
            a.download = `vitalix_backup_${new Date().toISOString().split('T')[0]}.json`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }
    </script>
</body>
</html>
"""

# Crear los archivos de templates
with open(templates_dir / "cliente_agendar.html", "w", encoding="utf-8") as f:
    f.write(cliente_agendar_html)

with open(templates_dir / "empleados_panel.html", "w", encoding="utf-8") as f:
    f.write(empleados_panel_html)

with open(templates_dir / "admin_panel.html", "w", encoding="utf-8") as f:
    f.write(admin_panel_html)

# ============================================================================
# INICIALIZACIÓN Y EJECUCIÓN
# ============================================================================

if __name__ == "__main__":
    inicializar_sistema()

    import uvicorn
    print("\n" + "="*60)
    print("🌐 VITALIX AGENDA WEB SERVER")
    print("="*60)
    print("📅 Agendamiento para clientes: http://localhost:8001/")
    print("👥 Panel de empleados: http://localhost:8001/empleados")
    print("⚙️ Panel de administración: http://localhost:8001/admin")
    print("🔗 API REST: http://localhost:8001/docs")
    print("="*60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8001)