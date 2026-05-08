# Configuración de Google Calendar para VITALIX Agenda

## 📋 Pasos para configurar Google Calendar

### 1. Crear Proyecto en Google Cloud Console

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Si no tienes una cuenta, crea una gratuita
3. Crea un nuevo proyecto:
   - Click en "Seleccionar un proyecto" (arriba a la izquierda)
   - Click en "Nuevo proyecto"
   - Nombre: "VITALIX Agenda"
   - Ubicación: "No organization" o tu organización
   - Click "Crear"

### 2. Habilitar Google Calendar API

1. En el menú lateral izquierdo, ve a "APIs y servicios" > "Biblioteca"
2. Busca "Google Calendar API"
3. Click en "Google Calendar API"
4. Click en "Habilitar"

### 3. Crear Credenciales OAuth 2.0

1. Ve a "APIs y servicios" > "Credenciales"
2. Click en "+ Crear credenciales" > "ID de cliente OAuth"
3. Tipo de aplicación: "Aplicación de escritorio"
4. Nombre: "VITALIX Agenda Desktop"
5. Click en "Crear"
6. En la ventana emergente, click en "Descargar JSON"
7. Guarda el archivo como `credentials.json` en la carpeta del proyecto

### 4. Configurar Pantalla de Consentimiento OAuth

1. Ve a "APIs y servicios" > "Pantalla de consentimiento OAuth"
2. Tipo de usuario: "Externo"
3. Click en "Crear"
4. Información de la app:
   - Nombre de la app: "VITALIX Agenda"
   - Correo electrónico: Tu email
   - Fotos: Opcional
5. Click en "Guardar y continuar"
6. Ámbito: Ya está configurado para Calendar
7. Click en "Guardar y continuar"
8. Usuarios de prueba: Agrega tu email de Google
9. Click en "Guardar y continuar"

### 5. Probar la Configuración

1. Ejecuta el sistema:
   ```bash
   python iniciar_vitalix_agenda.py
   ```

2. La primera vez, se abrirá una ventana del navegador para autorizar
3. Selecciona tu cuenta de Google
4. Click en "Permitir" para dar acceso a Google Calendar
5. Se creará automáticamente un archivo `token.json`

### 6. Verificar Funcionamiento

1. Agenda una cita de prueba desde la interfaz web
2. Verifica que aparezca en tu Google Calendar
3. Confirma que se envíen las invitaciones por email

## 🔧 Solución de Problemas

### Error: "credentials.json no encontrado"
- Asegúrate de descargar el archivo JSON de Google Cloud Console
- Guárdalo como `credentials.json` en la raíz del proyecto

### Error: "Access blocked: This app's request is invalid"
- Verifica que tu email esté agregado como "Usuario de prueba" en la pantalla de consentimiento
- Espera 5-10 minutos para que los cambios surtan efecto

### Error: "The OAuth client was not found"
- Verifica que estés usando el proyecto correcto en Google Cloud Console
- Asegúrate de que las credenciales OAuth sean del tipo "Aplicación de escritorio"

### Error: "Insufficient Permission"
- Verifica que la Google Calendar API esté habilitada
- Asegúrate de que el token OAuth tenga permisos para Calendar

### El navegador no se abre para autorización
- Ejecuta manualmente: `python google_calendar_integration.py`
- Copia la URL que aparezca y pégala en tu navegador

## 🌍 Configuración Regional

El sistema está configurado para:
- **Zona horaria**: `America/Argentina/Buenos_Aires`
- **Idioma**: Español
- **País**: Argentina

Si necesitas cambiar la zona horaria, modifica la constante `CALENDAR_TIMEZONE` en `google_calendar_integration.py`.

## 🔒 Seguridad

- Las credenciales OAuth son específicas por usuario
- El `token.json` contiene tokens de acceso renovables
- Nunca compartas tus archivos `credentials.json` o `token.json`
- Los tokens expiran automáticamente y se renuevan

## 📧 Notificaciones

Cuando configuras Google Calendar, las citas incluyen:
- Invitaciones automáticas por email
- Recordatorios: 1 día y 1 hora antes
- Sincronización con todos los dispositivos conectados a tu Google Calendar

## 🎯 Próximos Pasos

Una vez configurado Google Calendar:

1. **Prueba el sistema**: Agenda algunas citas de prueba
2. **Configura empleados**: Agrega empleados reales desde el panel de admin
3. **Personaliza horarios**: Configura horarios reales de atención
4. **Integra con tu sitio web**: Usa la API REST para integrar con otros sistemas

## 📞 Soporte

Si tienes problemas con la configuración:

1. Verifica todos los pasos de esta guía
2. Revisa la consola de Google Cloud Console por errores
3. Ejecuta las pruebas: `python test_agenda_completo.py`
4. Consulta los logs del servidor para más detalles

---

**¡Listo! Tu sistema VITALIX Agenda ahora está completamente integrado con Google Calendar.**