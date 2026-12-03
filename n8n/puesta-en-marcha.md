# Conectar n8n al prototipo SEFEL

El piloto usa un correo y un número de WhatsApp tuyos. Prueba primero con Django y n8n en este equipo. Así podrás comprobar los avisos sin depender de un túnel ni de la base publicada.

## 1. Abre n8n e importa el flujo

1. Abre [el editor local de n8n](http://localhost:5678). Si está detenido, abre PowerShell en la carpeta `proyecto-sefel` y ejecuta `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-n8n.ps1`. Mantén el proceso abierto durante la demostración.
2. Si aparece **Set up owner account**, crea tu cuenta local. Los datos de esta instalación se guardan en `%LOCALAPPDATA%\SEFEL\n8n`. Si aparece la página de ingreso, usa la cuenta de esa instalación.
3. Crea un workflow vacío y elige **… → Import from File**. Importa [SEFEL_Notificaciones_Correo_WhatsApp.json](SEFEL_Notificaciones_Correo_WhatsApp.json). Si conservas una versión anterior, comprueba que solo un workflow quede publicado con la ruta `sefel`. [Guía de importación de n8n](https://docs.n8n.io/workflows/export-import/).
4. En **Preparar avisos habilitados**, completa `demoWhatsApp` con tu número de prueba y código de país cuando habilites ese canal. Django envía los correos del cliente a la dirección de cada solicitud y usa `SEFEL_NOTIFY_EMAIL` para los avisos internos. El nodo valida que el evento incluya una URL de respuesta de la aplicación.

## 2. Configura los dos tipos de credenciales de acceso

1. Genera un secreto aleatorio largo para la prueba entre Django y n8n. En n8n crea una credencial **Header Auth** con nombre de encabezado `Authorization` y valor `Bearer TU_TOKEN` (hay un espacio después de `Bearer`). Selecciónala en **Webhook SEFEL**, **Confirmar entrega correo**, **Registrar fallo correo**, **Confirmar entrega WhatsApp** y **Registrar fallo WhatsApp**.
2. Para Gmail, activa la verificación en dos pasos y crea una contraseña de aplicación. En **Enviar correo SMTP**, crea una credencial SMTP con tu Gmail como usuario, la contraseña de aplicación, host `smtp.gmail.com`, puerto `465` y **SSL/TLS** activado. Usa tu Gmail también en **From Email**. Si tu cuenta no admite contraseñas de aplicación, utiliza un proveedor SMTP que sí puedas autorizar. [Configuración Gmail en n8n](https://docs.n8n.io/integrations/builtin/credentials/send-email/gmail) y [contraseñas de aplicación de Google](https://support.google.com/accounts/answer/185833?hl=es).

## 3. Prepara WhatsApp de prueba

1. Ingresa a Meta for Developers con tu propia cuenta, crea una app para WhatsApp y abre **WhatsApp → API Setup**. Selecciona el número de prueba que proporciona Meta como remitente y añade y verifica tu WhatsApp personal como destinatario. El número de prueba de Meta permite probar con destinatarios verificados sin ingresar un medio de pago. [Inicio de WhatsApp Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started) y [recursos de prueba](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform#test-resources).
2. En el nodo **Enviar plantilla WhatsApp**, pega la URL de envío que muestra Meta, con la versión de Graph API y el **Phone Number ID** del remitente de prueba. Genera un token temporal limitado a la cuenta de prueba y guárdalo en una credencial **Bearer Auth** de n8n. Pega solo el token en **Bearer Token**. En **Allowed HTTP Request Domains**, selecciona **Specific Domains** e indica `graph.facebook.com`. Asígnala a ese nodo y renueva el token en Meta cuando caduque. [Configurar Bearer Auth en n8n](https://docs.n8n.io/integrations/builtin/credentials/httprequest#using-bearer-auth).
3. Deja `whatsappMode = 'hello_world'` para probar el envío con el saludo de Meta. Para usar los ocho avisos de SEFEL, las [plantillas](plantillas_whatsapp.md) deben figurar como **Activas** para la misma cuenta de WhatsApp que usa el remitente. Se crearon en la categoría **Utilidad**, con idioma **Spanish** (`es`) y ejemplos ficticios. Mientras sigan **En revisión**, conserva `hello_world`. Cuando las ocho estén activas, cambia `whatsappMode` a `'sefel'` en **Preparar avisos habilitados**, publica el flujo y repite una solicitud ficticia con el destinatario verificado. [Revisión de plantillas de Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-review).

Guarda contraseñas y tokens directamente en las credenciales de n8n o en el entorno correspondiente. El archivo que se importa viene sin secretos.

## 4. Prueba el sitio local

Para probar solo correo, deja `demoWhatsApp` vacío y deshabilita el envío de WhatsApp y sus dos nodos de respuesta. Habilita esa rama cuando Meta apruebe las plantillas y el número de prueba esté configurado. Guarda y pulsa **Publish** para registrar `/webhook/sefel`. [Webhooks de n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook).

Abre otra ventana de PowerShell en `proyecto-sefel` y configura Django para esta sesión. Usa el token compartido de Django y n8n sin el prefijo `Bearer`.

```powershell
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
$env:DJANGO_DEBUG = 'true'
$env:SEFEL_N8N_WEBHOOK_URL = 'http://127.0.0.1:5678/webhook/sefel'
$env:SEFEL_N8N_WEBHOOK_TOKEN = [System.Net.NetworkCredential]::new('', (Read-Host 'Token compartido Django y n8n' -AsSecureString)).Password
$env:SEFEL_NOTIFY_EMAIL = Read-Host 'Buzón para los avisos internos (Enter para omitir)'
$env:SEFEL_NOTIFY_WHATSAPP = Read-Host 'Tu WhatsApp de prueba con código de país (Enter para omitir)'
.\run.bat
```

1. Abre el [sitio local](http://127.0.0.1:8000), entra a **Contáctanos**, llena una solicitud ficticia sin adjuntos y usa el mismo contacto que autorizaste. Elige correo para probar primero el enlace de confirmación. Usa el consentimiento del formulario para la prueba por WhatsApp. En modo `hello_world`, confirma desde el botón de la página para avanzar al resto del flujo.
2. Confirma y acepta la solicitud. Comprueba el código de seguimiento, registra un avance, termina el proyecto y vuelve a abrirlo. Crea otra solicitud para probar el rechazo y un proyecto manual para probar el código de un proyecto creado fuera del formulario.
3. Revisa la recepción en tu bandeja o tu teléfono y los estados en **Gestión interna → Comunicaciones**. `Enviado` indica que el proveedor aceptó la petición. Si ves `Fallido`, revisa el detalle del nodo en **Executions**. El flujo evita guardar ejecuciones exitosas con datos de la solicitud. Usa la bitácora de Django y tu bandeja o teléfono como comprobación.

### Reanudar el piloto de correo en este equipo

La credencial **SEFEL · Django local** del editor usa el token protegido por Windows en `%LOCALAPPDATA%\SEFEL\pilot\django-webhook.dpapi`. Si utilizas la misma cuenta de Windows, puedes cargar ese token sin copiarlo ni imprimirlo. En vez de la línea `Read-Host` de arriba, usa estas líneas en la misma terminal de Django.

```powershell
$archivo = Join-Path $env:LOCALAPPDATA 'SEFEL\pilot\django-webhook.dpapi'
$secreto = ConvertTo-SecureString -String (Get-Content -Raw -LiteralPath $archivo).Trim()
$env:SEFEL_N8N_WEBHOOK_TOKEN = [System.Net.NetworkCredential]::new('', $secreto).Password
```

Para repetir la prueba con la base SQLite aislada que ya se creó, reemplaza también `.\run.bat` por estos comandos. Si esa copia del entorno virtual no existe, instálalo con el `requirements.txt` del repositorio y apunta `$python` a su `Scripts\python.exe`.

```powershell
$env:DJANGO_SETTINGS_MODULE = 'sefel.settings'
$env:SEFEL_PILOT_DB = Join-Path $env:LOCALAPPDATA 'SEFEL\pilot\sefel-correo.sqlite3'
$python = Join-Path (Split-Path -Parent (Get-Location).Path) 'outputs\SEFEL_Django_Prototype\.venv\Scripts\python.exe'
$manage = 'import os, sys; from django.conf import settings; settings.DATABASES["default"]["NAME"] = os.environ["SEFEL_PILOT_DB"]; from django.core.management import execute_from_command_line; execute_from_command_line(sys.argv)'
& $python -B -c $manage migrate --noinput
& $python -B -c $manage runserver 127.0.0.1:8000 --noreload
```

## 5. Conecta el correo de Vercel sin abrir un túnel

En Vercel, configura `SEFEL_N8N_PULL=true`, `SEFEL_NOTIFY_EMAIL` con el buzón de los avisos internos y `SEFEL_N8N_WEBHOOK_TOKEN` con el token compartido que ya usa n8n. Deja vacío `SEFEL_NOTIFY_WHATSAPP` para que el formulario abra la confirmación de inmediato cuando se elija ese canal. Publica una versión nueva con esas variables.

Con n8n abierto, carga el token protegido por Windows con los comandos de la sección anterior y ejecuta `python .\scripts\n8n-email-bridge.py` desde el repositorio. El puente consulta la cola de Vercel cada 30 segundos y entrega los avisos al flujo local. El editor de n8n permanece accesible solo desde este equipo.

## Alternativa con túnel temporal

1. Publica esta revisión de Django en Vercel. Para la demostración, crea solicitudes ficticias con un correo que puedas revisar.
2. Deja abierto n8n en el puerto `5678`. En otra ventana de PowerShell, inicia el puente con `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-n8n-webhook-proxy.ps1`. El puente escucha en `127.0.0.1:5679` y expone solo `POST /webhook/sefel`. El editor queda en su puerto local.
3. Desde PowerShell, ejecuta `& "$env:USERPROFILE\Documents\Codex\SEFEL-tools\cloudflared.exe" tunnel --url http://127.0.0.1:5679`. Copia la URL `https://…trycloudflare.com` que indica Cloudflare. [Túneles de prueba de Cloudflare](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/).
4. En **Vercel → proyecto-sefel → Settings → Environment Variables → Production**, configura `SEFEL_N8N_PULL=false` y `SEFEL_N8N_WEBHOOK_URL` con la URL del túnel y `/webhook/sefel`. Usa el token compartido del workflow en `SEFEL_N8N_WEBHOOK_TOKEN`. Configura `SEFEL_NOTIFY_EMAIL` para los avisos internos y `SEFEL_NOTIFY_WHATSAPP` para el número de prueba. Guarda el token como secreto y vuelve a desplegar. [Variables de entorno en Vercel](https://vercel.com/docs/environment-variables).
5. Envía una solicitud con un nombre reconocible desde [el sitio publicado](https://proyecto-sefel.vercel.app) y comprueba la bandeja de entrada que indicaste en el formulario y el estado en la bitácora. Si al reiniciar el túnel cambia su dirección, actualiza `SEFEL_N8N_WEBHOOK_URL` y vuelve a desplegar. Si apagas el equipo, el túnel y n8n dejan de recibir eventos.
