#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Agenda VITALIX
Integración con Google Calendar para gestión de citas
"""

import os
import json
import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

# ============================================================================
# MODELOS DE DATOS
# ============================================================================

@dataclass
class Especialidad:
    """Especialidad de un empleado"""
    id: str
    nombre: str
    descripcion: str

@dataclass
class HorarioDisponible:
    """Horario disponible de un empleado"""
    dia_semana: int  # 0=lunes, 6=domingo
    hora_inicio: str  # formato HH:MM
    hora_fin: str    # formato HH:MM
    activo: bool = True

@dataclass
class Empleado:
    """Empleado con especialidades y horarios"""
    id: str
    nombre: str
    apellido: str
    especialidades: List[str]  # IDs de especialidades
    horarios: List[HorarioDisponible]
    email: str
    telefono: Optional[str] = None
    activo: bool = True

@dataclass
class Cita:
    """Cita agendada"""
    id: str
    cliente_nombre: str
    cliente_email: str
    cliente_telefono: Optional[str]
    empleado_id: str
    especialidad_id: str
    fecha_hora: datetime.datetime
    duracion_minutos: int
    notas: Optional[str] = None
    estado: str = "confirmada"  # confirmada, cancelada, completada
    google_event_id: Optional[str] = None

# ============================================================================
# GESTOR DE AGENDA
# ============================================================================

class GestorAgenda:
    """Gestiona la agenda integrada con Google Calendar"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        # Archivos de datos
        self.empleados_file = self.data_dir / "empleados.json"
        self.especialidades_file = self.data_dir / "especialidades.json"
        self.citas_file = self.data_dir / "citas.json"

        # Cargar datos
        self.empleados: Dict[str, Empleado] = self._cargar_empleados()
        self.especialidades: Dict[str, Especialidad] = self._cargar_especialidades()
        self.citas: Dict[str, Cita] = self._cargar_citas()

    def _cargar_empleados(self) -> Dict[str, Empleado]:
        """Carga empleados desde archivo"""
        if not self.empleados_file.exists():
            return {}
        try:
            with open(self.empleados_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return {k: Empleado(**v) for k, v in data.items()}
        except Exception as e:
            print(f"Error cargando empleados: {e}")
            return {}

    def _cargar_especialidades(self) -> Dict[str, Especialidad]:
        """Carga especialidades desde archivo"""
        if not self.especialidades_file.exists():
            return {}
        try:
            with open(self.especialidades_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return {k: Especialidad(**v) for k, v in data.items()}
        except Exception as e:
            print(f"Error cargando especialidades: {e}")
            return {}

    def _cargar_citas(self) -> Dict[str, Cita]:
        """Carga citas desde archivo"""
        if not self.citas_file.exists():
            return {}
        try:
            with open(self.citas_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convertir fecha_hora string a datetime
                for k, v in data.items():
                    if 'fecha_hora' in v:
                        v['fecha_hora'] = datetime.datetime.fromisoformat(v['fecha_hora'])
                return {k: Cita(**v) for k, v in data.items()}
        except Exception as e:
            print(f"Error cargando citas: {e}")
            return {}

    def _guardar_empleados(self):
        """Guarda empleados en archivo"""
        data = {k: asdict(v) for k, v in self.empleados.items()}
        with open(self.empleados_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _guardar_especialidades(self):
        """Guarda especialidades en archivo"""
        data = {k: asdict(v) for k, v in self.especialidades.items()}
        with open(self.especialidades_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _guardar_citas(self):
        """Guarda citas en archivo"""
        data = {}
        for k, v in self.citas.items():
            cita_dict = asdict(v)
            # Convertir datetime a string
            if 'fecha_hora' in cita_dict and isinstance(cita_dict['fecha_hora'], datetime.datetime):
                cita_dict['fecha_hora'] = cita_dict['fecha_hora'].isoformat()
            data[k] = cita_dict
        with open(self.citas_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    # ============================================================================
    # GESTIÓN DE ESPECIALIDADES
    # ============================================================================

    def agregar_especialidad(self, nombre: str, descripcion: str) -> str:
        """Agrega una nueva especialidad"""
        import uuid
        esp_id = str(uuid.uuid4())[:8]
        especialidad = Especialidad(
            id=esp_id,
            nombre=nombre,
            descripcion=descripcion
        )
        self.especialidades[esp_id] = especialidad
        self._guardar_especialidades()
        return esp_id

    def obtener_especialidades(self) -> List[Especialidad]:
        """Obtiene todas las especialidades"""
        return list(self.especialidades.values())

    # ============================================================================
    # GESTIÓN DE EMPLEADOS
    # ============================================================================

    def agregar_empleado(self, nombre: str, apellido: str, email: str,
                        especialidades: List[str], telefono: Optional[str] = None) -> str:
        """Agrega un nuevo empleado"""
        import uuid
        emp_id = str(uuid.uuid4())[:8]
        empleado = Empleado(
            id=emp_id,
            nombre=nombre,
            apellido=apellido,
            especialidades=especialidades,
            horarios=[],
            email=email,
            telefono=telefono
        )
        self.empleados[emp_id] = empleado
        self._guardar_empleados()
        return emp_id

    def configurar_horarios_empleado(self, empleado_id: str, horarios: List[HorarioDisponible]):
        """Configura los horarios disponibles de un empleado"""
        if empleado_id not in self.empleados:
            raise ValueError(f"Empleado {empleado_id} no encontrado")

        self.empleados[empleado_id].horarios = horarios
        self._guardar_empleados()

    def obtener_empleados_por_especialidad(self, especialidad_id: str) -> List[Empleado]:
        """Obtiene empleados que tienen una especialidad específica"""
        return [emp for emp in self.empleados.values()
                if especialidad_id in emp.especialidades and emp.activo]

    def obtener_empleados(self) -> List[Empleado]:
        """Obtiene todos los empleados activos"""
        return [emp for emp in self.empleados.values() if emp.activo]

    # ============================================================================
    # GESTIÓN DE CITAS
    # ============================================================================

    def verificar_disponibilidad(self, empleado_id: str, fecha_hora: datetime.datetime,
                               duracion_minutos: int) -> bool:
        """Verifica si un empleado está disponible en una fecha y hora"""
        if empleado_id not in self.empleados:
            return False

        empleado = self.empleados[empleado_id]
        dia_semana = fecha_hora.weekday()  # 0=lunes, 6=domingo
        hora_str = fecha_hora.strftime("%H:%M")

        # Verificar si el día y hora están en los horarios disponibles
        disponible = False
        for horario in empleado.horarios:
            if (horario.dia_semana == dia_semana and horario.activo and
                horario.hora_inicio <= hora_str <= horario.hora_fin):
                disponible = True
                break

        if not disponible:
            return False

        # Verificar que no haya citas superpuestas
        fin_cita = fecha_hora + datetime.timedelta(minutes=duracion_minutos)

        for cita in self.citas.values():
            if (cita.empleado_id == empleado_id and
                cita.estado in ['confirmada', 'completada']):
                cita_fin = cita.fecha_hora + datetime.timedelta(minutes=cita.duracion_minutos)
                # Verificar superposición
                if not (fin_cita <= cita.fecha_hora or fecha_hora >= cita_fin):
                    return False

        return True

    def agendar_cita(self, cliente_nombre: str, cliente_email: str,
                    empleado_id: str, especialidad_id: str,
                    fecha_hora: datetime.datetime, duracion_minutos: int = 60,
                    cliente_telefono: Optional[str] = None,
                    notas: Optional[str] = None) -> Optional[str]:
        """Agenda una nueva cita"""
        import uuid

        # Verificar disponibilidad
        if not self.verificar_disponibilidad(empleado_id, fecha_hora, duracion_minutos):
            return None

        # Verificar que el empleado tenga la especialidad
        if empleado_id not in self.empleados:
            return None
        empleado = self.empleados[empleado_id]
        if especialidad_id not in empleado.especialidades:
            return None

        # Crear cita
        cita_id = str(uuid.uuid4())[:8]
        cita = Cita(
            id=cita_id,
            cliente_nombre=cliente_nombre,
            cliente_email=cliente_email,
            cliente_telefono=cliente_telefono,
            empleado_id=empleado_id,
            especialidad_id=especialidad_id,
            fecha_hora=fecha_hora,
            duracion_minutos=duracion_minutos,
            notas=notas
        )

        self.citas[cita_id] = cita
        self._guardar_citas()

        # TODO: Integrar con Google Calendar
        # self._crear_evento_google_calendar(cita)

        return cita_id

    def obtener_citas_empleado(self, empleado_id: str, fecha_desde: Optional[datetime.date] = None,
                             fecha_hasta: Optional[datetime.date] = None) -> List[Cita]:
        """Obtiene las citas de un empleado en un rango de fechas"""
        citas = [cita for cita in self.citas.values()
                if cita.empleado_id == empleado_id and cita.estado != 'cancelada']

        if fecha_desde:
            citas = [c for c in citas if c.fecha_hora.date() >= fecha_desde]
        if fecha_hasta:
            citas = [c for c in citas if c.fecha_hora.date() <= fecha_hasta]

        return sorted(citas, key=lambda x: x.fecha_hora)

    def obtener_horarios_disponibles(self, empleado_id: str, fecha: datetime.date) -> List[datetime.datetime]:
        """Obtiene los horarios disponibles de un empleado para una fecha específica"""
        if empleado_id not in self.empleados:
            return []

        empleado = self.empleados[empleado_id]
        dia_semana = fecha.weekday()

        # Obtener horarios base del empleado
        horarios_base = [h for h in empleado.horarios
                        if h.dia_semana == dia_semana and h.activo]

        if not horarios_base:
            return []

        # Generar slots de 30 minutos
        slots_disponibles = []
        for horario in horarios_base:
            hora_actual = datetime.datetime.strptime(horario.hora_inicio, "%H:%M").time()
            hora_fin = datetime.datetime.strptime(horario.hora_fin, "%H:%M").time()

            while hora_actual < hora_fin:
                slot_datetime = datetime.datetime.combine(fecha, hora_actual)
                if self.verificar_disponibilidad(empleado_id, slot_datetime, 30):
                    slots_disponibles.append(slot_datetime)
                hora_actual = (datetime.datetime.combine(fecha, hora_actual) +
                             datetime.timedelta(minutes=30)).time()

        return slots_disponibles

# ============================================================================
# FUNCIONES DE INICIALIZACIÓN
# ============================================================================

def inicializar_datos_ejemplo():
    """Inicializa datos de ejemplo para testing"""
    gestor = GestorAgenda()

    # Agregar especialidades
    print("🔄 Inicializando especialidades...")
    esp1 = gestor.agregar_especialidad("Limpieza Facial", "Tratamientos de limpieza profunda")
    esp2 = gestor.agregar_especialidad("Depilación Láser", "Eliminación definitiva del vello")
    esp3 = gestor.agregar_especialidad("Peeling Químico", "Renovación celular y eliminación de manchas")
    esp4 = gestor.agregar_especialidad("Criolipólisis", "Reducción de grasa localizada")
    esp5 = gestor.agregar_especialidad("Masajes Relajantes", "Masajes terapéuticos y relajantes")

    # Agregar empleados
    print("🔄 Inicializando empleados...")
    emp1 = gestor.agregar_empleado("María", "González", "maria@mdestetica.com",
                                  [esp1, esp3], "+54 11 1234-5678")
    emp2 = gestor.agregar_empleado("Carlos", "Rodríguez", "carlos@mdestetica.com",
                                  [esp2, esp4], "+54 11 2345-6789")
    emp3 = gestor.agregar_empleado("Ana", "López", "ana@mdestetica.com",
                                  [esp1, esp2, esp5], "+54 11 3456-7890")

    # Configurar horarios
    print("🔄 Configurando horarios...")

    # María: Lunes, Miércoles, Viernes 9:00-17:00
    horarios_maria = [
        HorarioDisponible(0, "09:00", "17:00"),  # Lunes
        HorarioDisponible(2, "09:00", "17:00"),  # Miércoles
        HorarioDisponible(4, "09:00", "17:00"),  # Viernes
    ]
    gestor.configurar_horarios_empleado(emp1, horarios_maria)

    # Carlos: Martes, Jueves 10:00-18:00
    horarios_carlos = [
        HorarioDisponible(1, "10:00", "18:00"),  # Martes
        HorarioDisponible(3, "10:00", "18:00"),  # Jueves
    ]
    gestor.configurar_horarios_empleado(emp2, horarios_carlos)

    # Ana: Lunes a Viernes 8:00-16:00
    horarios_ana = [
        HorarioDisponible(0, "08:00", "16:00"),  # Lunes
        HorarioDisponible(1, "08:00", "16:00"),  # Martes
        HorarioDisponible(2, "08:00", "16:00"),  # Miércoles
        HorarioDisponible(3, "08:00", "16:00"),  # Jueves
        HorarioDisponible(4, "08:00", "16:00"),  # Viernes
    ]
    gestor.configurar_horarios_empleado(emp3, horarios_ana)

    print("✅ Datos de ejemplo inicializados")
    return gestor

# ============================================================================
# FUNCIONES DE TESTING
# ============================================================================

def probar_agenda():
    """Función de prueba del sistema de agenda"""
    print("\n" + "="*60)
    print("🧪 PROBANDO SISTEMA DE AGENDA VITALIX")
    print("="*60)

    # Inicializar con datos de ejemplo
    gestor = inicializar_datos_ejemplo()

    # Mostrar especialidades
    print("\n📋 ESPECIALIDADES DISPONIBLES:")
    for esp in gestor.obtener_especialidades():
        print(f"  • {esp.nombre}: {esp.descripcion}")

    # Mostrar empleados
    print("\n👥 EMPLEADOS:")
    for emp in gestor.obtener_empleados():
        especialidades_nombres = [gestor.especialidades[eid].nombre
                                for eid in emp.especialidades if eid in gestor.especialidades]
        print(f"  • {emp.nombre} {emp.apellido}")
        print(f"    Especialidades: {', '.join(especialidades_nombres)}")
        print(f"    Email: {emp.email}")

    # Probar agendamiento
    print("\n📅 PROBANDO AGENDAMIENTO:")

    # Buscar empleados para limpieza facial
    empleados_limpieza = gestor.obtener_empleados_por_especialidad(
        next(k for k, v in gestor.especialidades.items() if v.nombre == "Limpieza Facial")
    )
    print(f"Empleados para Limpieza Facial: {len(empleados_limpieza)}")

    # Verificar disponibilidad para mañana
    mañana = datetime.date.today() + datetime.timedelta(days=1)
    empleado_id = empleados_limpieza[0].id if empleados_limpieza else None

    if empleado_id:
        horarios_disp = gestor.obtener_horarios_disponibles(empleado_id, mañana)
        print(f"Horarios disponibles mañana para {empleados_limpieza[0].nombre}: {len(horarios_disp)} slots")

        # Intentar agendar una cita
        if horarios_disp:
            cita_id = gestor.agendar_cita(
                cliente_nombre="Juan Pérez",
                cliente_email="juan@email.com",
                empleado_id=empleado_id,
                especialidad_id=next(k for k, v in gestor.especialidades.items() if v.nombre == "Limpieza Facial"),
                fecha_hora=horarios_disp[0],
                duracion_minutos=60,
                notas="Primera visita"
            )

            if cita_id:
                print(f"✅ Cita agendada exitosamente (ID: {cita_id})")
            else:
                print("❌ No se pudo agendar la cita")

    print("\n✅ Pruebas completadas")
    return gestor

if __name__ == "__main__":
    probar_agenda()