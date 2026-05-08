#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integración con Google Calendar para VITALIX
Sincroniza citas con calendario real de Buenos Aires, Argentina
"""

import os
import datetime
import pytz
from typing import Optional, Dict, Any
from pathlib import Path
from dataclasses import asdict

# Google Calendar API
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ============================================================================
# CONFIGURACIÓN GOOGLE CALENDAR
# ============================================================================

SCOPES = ['https://www.googleapis.com/auth/calendar']
CALENDAR_TIMEZONE = 'America/Argentina/Buenos_Aires'

class GoogleCalendarManager:
    """Gestiona la integración con Google Calendar"""

    def __init__(self, credentials_file: str = 'credentials.json',
                 token_file: str = 'token.json', calendar_id: Optional[str] = None):
        """
        Inicializa el gestor de Google Calendar

        Args:
            credentials_file: Archivo de credenciales de Google Cloud Console
            token_file: Archivo donde se guarda el token de acceso
            calendar_id: ID del calendario (None usa el calendario principal)
        """
        self.credentials_file = Path(credentials_file)
        self.token_file = Path(token_file)
        self.calendar_id = calendar_id or 'primary'
        self.service = None
        self.timezone = pytz.timezone(CALENDAR_TIMEZONE)

    def _autenticar(self) -> bool:
        """Autentica con Google Calendar API"""
        creds = None

        # Cargar token guardado
        if self.token_file.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(self.token_file), SCOPES)
            except Exception as e:
                print(f"Error cargando token: {e}")

        # Si no hay credenciales válidas, autenticar
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"Error refrescando token: {e}")
                    creds = None

            if not creds:
                if not self.credentials_file.exists():
                    print("❌ Archivo credentials.json no encontrado")
                    print("   Descarga las credenciales desde Google Cloud Console")
                    print("   y guárdalas como 'credentials.json'")
                    return False

                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_file), SCOPES)
                creds = flow.run_local_server(port=0)

            # Guardar token
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())

        try:
            self.service = build('calendar', 'v3', credentials=creds)
            return True
        except Exception as e:
            print(f"Error creando servicio de Calendar: {e}")
            return False

    def _convertir_a_datetime_google(self, dt: datetime.datetime) -> str:
        """Convierte datetime a formato RFC3339 para Google Calendar"""
        if dt.tzinfo is None:
            # Asumir timezone de Buenos Aires si no tiene timezone
            dt = self.timezone.localize(dt)
        return dt.isoformat()

    def crear_evento_cita(self, cita_dict: Dict[str, Any],
                         empleado_email: str, especialidad_nombre: str) -> Optional[str]:
        """
        Crea un evento en Google Calendar para una cita

        Args:
            cita_dict: Diccionario con datos de la cita
            empleado_email: Email del empleado
            especialidad_nombre: Nombre de la especialidad

        Returns:
            ID del evento creado o None si falla
        """
        if not self.service and not self._autenticar():
            return None

        try:
            # Calcular hora de fin
            fecha_inicio = datetime.datetime.fromisoformat(cita_dict['fecha_hora'])
            fecha_fin = fecha_inicio + datetime.timedelta(minutes=cita_dict['duracion_minutos'])

            # Crear descripción del evento
            descripcion = f"""
Cita agendada en MD Estética

Cliente: {cita_dict['cliente_nombre']}
Email: {cita_dict['cliente_email']}
Teléfono: {cita_dict.get('cliente_telefono', 'No especificado')}

Especialidad: {especialidad_nombre}
Empleado: {empleado_email}

Notas: {cita_dict.get('notas', 'Sin notas adicionales')}

Agendado automáticamente por VITALIX
            """.strip()

            # Crear evento
            evento = {
                'summary': f'Cita MD Estética - {especialidad_nombre}',
                'description': descripcion,
                'start': {
                    'dateTime': self._convertir_a_datetime_google(fecha_inicio),
                    'timeZone': CALENDAR_TIMEZONE,
                },
                'end': {
                    'dateTime': self._convertir_a_datetime_google(fecha_fin),
                    'timeZone': CALENDAR_TIMEZONE,
                },
                'attendees': [
                    {'email': cita_dict['cliente_email']},
                    {'email': empleado_email},
                ],
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},  # 1 día antes
                        {'method': 'popup', 'minutes': 60},      # 1 hora antes
                    ],
                },
                'metadata': {
                    'cita_id': cita_dict['id'],
                    'source': 'vitalix'
                }
            }

            # Crear evento en el calendario
            evento_creado = self.service.events().insert(
                calendarId=self.calendar_id,
                body=evento,
                sendNotifications=True
            ).execute()

            print(f"✅ Evento creado en Google Calendar: {evento_creado.get('htmlLink')}")
            return evento_creado['id']

        except HttpError as e:
            print(f"❌ Error de Google Calendar API: {e}")
            return None
        except Exception as e:
            print(f"❌ Error creando evento: {e}")
            return None

    def actualizar_evento_cita(self, event_id: str, cita_dict: Dict[str, Any],
                              empleado_email: str, especialidad_nombre: str) -> bool:
        """
        Actualiza un evento existente en Google Calendar

        Args:
            event_id: ID del evento en Google Calendar
            cita_dict: Datos actualizados de la cita
            empleado_email: Email del empleado
            especialidad_nombre: Nombre de la especialidad

        Returns:
            True si se actualizó correctamente
        """
        if not self.service and not self._autenticar():
            return False

        try:
            # Obtener evento actual
            evento = self.service.events().get(
                calendarId=self.calendar_id,
                eventId=event_id
            ).execute()

            # Calcular nuevas horas
            fecha_inicio = datetime.datetime.fromisoformat(cita_dict['fecha_hora'])
            fecha_fin = fecha_inicio + datetime.timedelta(minutes=cita_dict['duracion_minutos'])

            # Actualizar evento
            evento['summary'] = f'Cita MD Estética - {especialidad_nombre}'
            evento['start']['dateTime'] = self._convertir_a_datetime_google(fecha_inicio)
            evento['end']['dateTime'] = self._convertir_a_datetime_google(fecha_fin)

            # Actualizar descripción
            descripcion = f"""
Cita actualizada en MD Estética

Cliente: {cita_dict['cliente_nombre']}
Email: {cita_dict['cliente_email']}
Teléfono: {cita_dict.get('cliente_telefono', 'No especificado')}

Especialidad: {especialidad_nombre}
Empleado: {empleado_email}

Notas: {cita_dict.get('notas', 'Sin notas adicionales')}

Actualizado por VITALIX
            """.strip()
            evento['description'] = descripcion

            # Actualizar asistentes si cambió el empleado
            evento['attendees'] = [
                {'email': cita_dict['cliente_email']},
                {'email': empleado_email},
            ]

            # Actualizar evento
            self.service.events().update(
                calendarId=self.calendar_id,
                eventId=event_id,
                body=evento,
                sendNotifications=True
            ).execute()

            print(f"✅ Evento actualizado en Google Calendar")
            return True

        except HttpError as e:
            print(f"❌ Error actualizando evento: {e}")
            return False
        except Exception as e:
            print(f"❌ Error actualizando evento: {e}")
            return False

    def cancelar_evento_cita(self, event_id: str) -> bool:
        """
        Cancela (elimina) un evento de Google Calendar

        Args:
            event_id: ID del evento a cancelar

        Returns:
            True si se canceló correctamente
        """
        if not self.service and not self._autenticar():
            return False

        try:
            self.service.events().delete(
                calendarId=self.calendar_id,
                eventId=event_id,
                sendNotifications=True
            ).execute()

            print(f"✅ Evento cancelado en Google Calendar")
            return True

        except HttpError as e:
            print(f"❌ Error cancelando evento: {e}")
            return False
        except Exception as e:
            print(f"❌ Error cancelando evento: {e}")
            return False

    def obtener_eventos_dia(self, fecha: datetime.date) -> list:
        """
        Obtiene todos los eventos de un día específico

        Args:
            fecha: Fecha para obtener eventos

        Returns:
            Lista de eventos del día
        """
        if not self.service and not self._autenticar():
            return []

        try:
            # Crear rango de tiempo para el día completo
            inicio_dia = self.timezone.localize(
                datetime.datetime.combine(fecha, datetime.time.min)
            )
            fin_dia = self.timezone.localize(
                datetime.datetime.combine(fecha, datetime.time.max)
            )

            eventos_result = self.service.events().list(
                calendarId=self.calendar_id,
                timeMin=self._convertir_a_datetime_google(inicio_dia),
                timeMax=self._convertir_a_datetime_google(fin_dia),
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            return eventos_result.get('items', [])

        except Exception as e:
            print(f"❌ Error obteniendo eventos del día: {e}")
            return []

    def verificar_disponibilidad_google(self, fecha_hora: datetime.datetime,
                                      duracion_minutos: int) -> bool:
        """
        Verifica disponibilidad en Google Calendar (eventos existentes)

        Args:
            fecha_hora: Fecha y hora de inicio
            duracion_minutos: Duración en minutos

        Returns:
            True si está disponible (no hay conflictos)
        """
        if not self.service and not self._autenticar():
            return True  # Asumir disponible si no hay conexión

        try:
            # Calcular rango de tiempo
            fin_cita = fecha_hora + datetime.timedelta(minutes=duracion_minutos)

            # Buscar eventos superpuestos
            eventos = self.service.events().list(
                calendarId=self.calendar_id,
                timeMin=self._convertir_a_datetime_google(fecha_hora),
                timeMax=self._convertir_a_datetime_google(fin_cita),
                singleEvents=True
            ).execute()

            # Verificar si hay eventos superpuestos
            eventos_superpuestos = eventos.get('items', [])
            return len(eventos_superpuestos) == 0

        except Exception as e:
            print(f"❌ Error verificando disponibilidad: {e}")
            return True  # Asumir disponible en caso de error

# ============================================================================
# INTEGRACIÓN CON GESTOR DE AGENDA
# ============================================================================

class AgendaConGoogleCalendar:
    """Extensión del gestor de agenda con integración Google Calendar"""

    def __init__(self, gestor_agenda, google_credentials: str = 'credentials.json'):
        self.gestor = gestor_agenda
        self.google_manager = GoogleCalendarManager(credentials_file=google_credentials)

    def agendar_cita_con_google(self, cliente_nombre: str, cliente_email: str,
                               empleado_id: str, especialidad_id: str,
                               fecha_hora: datetime.datetime, duracion_minutos: int = 60,
                               cliente_telefono: Optional[str] = None,
                               notas: Optional[str] = None) -> Optional[str]:
        """
        Agenda una cita y la sincroniza con Google Calendar
        """
        # Verificar que el empleado existe
        if empleado_id not in self.gestor.empleados:
            return None

        empleado = self.gestor.empleados[empleado_id]

        # Verificar que la especialidad existe
        if especialidad_id not in self.gestor.especialidades:
            return None

        especialidad = self.gestor.especialidades[especialidad_id]

        # Agendar cita localmente
        cita_id = self.gestor.agendar_cita(
            cliente_nombre=cliente_nombre,
            cliente_email=cliente_email,
            empleado_id=empleado_id,
            especialidad_id=especialidad_id,
            fecha_hora=fecha_hora,
            duracion_minutos=duracion_minutos,
            cliente_telefono=cliente_telefono,
            notas=notas
        )

        if not cita_id:
            return None

        # Crear evento en Google Calendar
        cita = self.gestor.citas[cita_id]
        cita_dict = asdict(cita)

        event_id = self.google_manager.crear_evento_cita(
            cita_dict=cita_dict,
            empleado_email=empleado.email,
            especialidad_nombre=especialidad.nombre
        )

        # Actualizar cita con ID del evento
        if event_id:
            cita.google_event_id = event_id
            self.gestor._guardar_citas()

        return cita_id

    def cancelar_cita_con_google(self, cita_id: str) -> bool:
        """
        Cancela una cita y elimina el evento de Google Calendar
        """
        if cita_id not in self.gestor.citas:
            return False

        cita = self.gestor.citas[cita_id]

        # Cancelar evento en Google Calendar si existe
        if cita.google_event_id:
            self.google_manager.cancelar_evento_cita(cita.google_event_id)

        # Cancelar cita localmente
        cita.estado = 'cancelada'
        self.gestor._guardar_citas()

        return True

    def verificar_disponibilidad_completa(self, empleado_id: str,
                                        fecha_hora: datetime.datetime,
                                        duracion_minutos: int) -> bool:
        """
        Verifica disponibilidad tanto en agenda local como en Google Calendar
        """
        # Verificar disponibilidad local
        if not self.gestor.verificar_disponibilidad(empleado_id, fecha_hora, duracion_minutos):
            return False

        # Verificar disponibilidad en Google Calendar
        return self.google_manager.verificar_disponibilidad_google(fecha_hora, duracion_minutos)

# ============================================================================
# FUNCIONES DE CONFIGURACIÓN
# ============================================================================

def configurar_google_calendar():
    """
    Configura la integración con Google Calendar
    Devuelve instrucciones para el usuario
    """
    instrucciones = """
🔧 CONFIGURACIÓN DE GOOGLE CALENDAR PARA VITALIX

Para integrar VITALIX con Google Calendar, sigue estos pasos:

1. Ve a Google Cloud Console: https://console.cloud.google.com/
2. Crea un nuevo proyecto o selecciona uno existente
3. Habilita la Google Calendar API
4. Crea credenciales OAuth 2.0:
   - Tipo: Desktop application
   - Descarga el archivo JSON
5. Guarda el archivo como 'credentials.json' en la carpeta del proyecto

La primera vez que ejecutes el sistema, se abrirá una ventana del navegador
para autorizar el acceso a tu calendario.

¿Quieres configurar Google Calendar ahora? (s/n): """

    print(instrucciones)

    respuesta = input().strip().lower()
    if respuesta == 's':
        # Verificar si existe credentials.json
        if Path('credentials.json').exists():
            print("✅ Archivo credentials.json encontrado")
            print("🔄 Probando autenticación...")

            manager = GoogleCalendarManager()
            if manager._autenticar():
                print("✅ Autenticación exitosa con Google Calendar")
                return True
            else:
                print("❌ Error en la autenticación")
                return False
        else:
            print("❌ Archivo credentials.json no encontrado")
            print("   Sigue las instrucciones arriba para obtenerlo")
            return False
    else:
        print("ℹ️  Configuración de Google Calendar omitida")
        return False

# ============================================================================
# TESTING
# ============================================================================

def probar_google_calendar():
    """Prueba la integración con Google Calendar"""
    print("\n" + "="*60)
    print("🧪 PROBANDO INTEGRACIÓN GOOGLE CALENDAR")
    print("="*60)

    # Configurar Google Calendar
    if not configurar_google_calendar():
        print("⚠️  Saltando pruebas de Google Calendar")
        return

    # Crear gestor con Google Calendar
    from agenda_vitalix import inicializar_datos_ejemplo
    gestor_base = inicializar_datos_ejemplo()
    gestor_google = AgendaConGoogleCalendar(gestor_base)

    print("\n📅 PROBANDO AGENDAMIENTO CON GOOGLE CALENDAR:")

    # Obtener datos para prueba
    empleados = gestor_google.gestor.obtener_empleados()
    especialidades = gestor_google.gestor.obtener_especialidades()

    if empleados and especialidades:
        empleado = empleados[0]
        especialidad = especialidades[0]

        # Fecha para mañana a las 10:00
        mañana = datetime.date.today() + datetime.timedelta(days=1)
        fecha_hora = datetime.datetime.combine(mañana, datetime.time(10, 0))

        print(f"Intentando agendar cita para {empleado.nombre} en {especialidad.nombre}")
        print(f"Fecha y hora: {fecha_hora}")

        # Agendar cita con Google Calendar
        cita_id = gestor_google.agendar_cita_con_google(
            cliente_nombre="Test Cliente",
            cliente_email="test@cliente.com",
            empleado_id=empleado.id,
            especialidad_id=especialidad.id,
            fecha_hora=fecha_hora,
            duracion_minutos=60,
            notas="Cita de prueba con Google Calendar"
        )

        if cita_id:
            print(f"✅ Cita agendada exitosamente (ID: {cita_id})")
            print("   Revisa tu Google Calendar para ver el evento")

            # Probar cancelación
            print("\n🗑️  Probando cancelación...")
            if gestor_google.cancelar_cita_con_google(cita_id):
                print("✅ Cita cancelada exitosamente")
            else:
                print("❌ Error cancelando cita")
        else:
            print("❌ No se pudo agendar la cita")

    print("\n✅ Pruebas completadas")

if __name__ == "__main__":
    probar_google_calendar()