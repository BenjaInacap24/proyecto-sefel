# SEFEL Ingeniería & Construcción

Prototipo funcional en Django para presentar los servicios de SEFEL y gestionar solicitudes de principio a fin. Está pensado para demostraciones con datos ficticios.

- [Abrir el prototipo publicado](https://proyecto-sefel.vercel.app/)
- [Leer el manual de usuario ilustrado en PDF](docs/Manual_usuario_SEFEL.pdf)
- [Descargar el manual editable en Word](docs/Manual_usuario_SEFEL.docx)

## Recorrido del prototipo

1. Una persona o empresa entra a **Contáctanos**, describe el trabajo y selecciona su canal de contacto. El formulario permite adjuntar hasta cinco archivos y muestra el nombre y tamaño de cada uno antes del envío.
2. Con **Correo**, la solicitud queda pendiente hasta que se abre el enlace enviado a la dirección ingresada. Con **WhatsApp**, el piloto confirma el contacto en la página. El envío automático por WhatsApp está pausado.
3. El equipo revisa, corrige el nombre o la descripción y acepta o rechaza la solicitud confirmada. También puede eliminar las solicitudes pendientes de confirmación mientras carezcan de proyecto asociado.
4. La aceptación crea un proyecto en progreso con un código de seguimiento para **Mi proyecto**. El equipo también puede crear directamente un proyecto que ya aceptó fuera del sitio.
5. El equipo registra avances, fotos y documentos. Al marcar el trabajo como terminado, conserva el seguimiento y puede reabrirlo mientras no exista una ficha de portafolio ligada.
6. Desde un terminado puede crear la ficha con antecedentes precargados. Puede publicar o retirar la ficha al guardar. El proyecto interno sigue vinculado y queda cerrado a la reapertura. También se pueden crear fichas independientes para trabajos históricos.

### Sitio público

| Vista | Contenido |
| --- | --- |
| Inicio | Presentación y carrusel con hasta dos proyectos por diapositiva. |
| Nosotros | Presentación de la empresa y su enfoque de trabajo. |
| Servicios | Áreas de trabajo, incluida **Otros**. |
| Proyectos realizados | Fichas publicadas y filtros por categoría que conservan la posición de lectura. |
| Mi proyecto | Consulta de estado, avances y archivos mediante un código de seguimiento. |
| Contáctanos | Selección de Empresa o Persona, formulario y confirmación de contacto. |

El enlace **Acceso interno** está en el pie de página. El botón flotante de WhatsApp abre un chat externo, independiente de los avisos automáticos.

### Gestión interna

| Vista | Acciones principales |
| --- | --- |
| Solicitudes | Consultar antecedentes, ordenar por solicitud, cliente, estado o fecha, y gestionar decisiones o eliminaciones según el estado. |
| Proyectos en progreso | Crear un proyecto manualmente, consultar al cliente, registrar avances y gestionar archivos, o marcar como terminado. |
| Proyectos terminados | Consultar y mantener el historial, volver a progreso cuando corresponde, crear la ficha asociada o editarla. |
| Portafolio | Ordenar por nombre, categoría, estado o fecha, y crear, editar, publicar, retirar o eliminar fichas. |
| Comunicaciones | Consultar los últimos 20 avisos registrados y sus resultados. |
| Administrar cuentas | El administrador principal crea, edita y elimina cuentas delegadas y gestiona sus permisos por acción. |

El menú superior del panel muestra las vistas permitidas, el saludo y, si el usuario puede consultar solicitudes, su número de pendientes. El desplegable de permisos reúne las acciones que la cuenta no tiene habilitadas. Para borrar definitivamente una ficha, el panel exige validar la contraseña de la sesión y pasar por una segunda confirmación. Si existe un proyecto vinculado, se elimina también su seguimiento y su solicitud original, si la tiene.

## Ejecutar en desarrollo

La copia local funciona con Python 3.13, Django 5.2 y SQLite. Permite probar las vistas públicas y la gestión interna, incluido el recorrido completo desde una solicitud hasta un proyecto publicado en el portafolio. Puedes probar el flujo con los datos de ejemplo sin configurar Vercel ni Supabase.

### Qué cambia en una copia local

| Función | Comportamiento en local |
| --- | --- |
| Datos y archivos | La primera ejecución crea una base SQLite con cuentas y registros de demostración. Las solicitudes, cuentas y archivos del sitio publicado permanecen en el despliegue. Los archivos que cargues localmente se guardan en `media/`. |
| Correo | Sin configurar el envío, el formulario ofrece **Confirmar solicitud** en la pantalla de recepción. Para enviar correos reales desde tu copia, configura n8n con un proveedor SMTP y tus propias credenciales. [Prueba local de n8n](n8n/puesta-en-marcha.md#4-prueba-el-sitio-local). |
| WhatsApp | Con la configuración predeterminada, elegir WhatsApp confirma el contacto en pantalla. Los avisos automáticos por WhatsApp están pausados en el piloto publicado y requieren configurar ese canal por separado. |

### Iniciar en Windows

1. Clona el repositorio o descárgalo con **Code → Download ZIP** y descomprímelo.
2. Instala Python 3.13 y ejecuta `run.bat` desde la carpeta del proyecto. La primera ejecución requiere internet para instalar las dependencias. El script también aplica migraciones, carga datos de ejemplo y arranca Django.
3. Abre [el sitio local](http://127.0.0.1:8000/). Para entrar al panel, pulsa **Acceso interno** en el pie de página y usa el acceso de demostración que muestra esa pantalla.

También puedes preparar el entorno manualmente en PowerShell.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Para personalizar la cuenta de demostración de una base nueva, fija `SEFEL_DEMO_ADMIN_USERNAME` y `SEFEL_DEMO_ADMIN_PASSWORD` en el entorno antes de ejecutar `seed_demo`. También puedes crear otro administrador local con `manage.py createsuperuser`.

## Despliegue y avisos

- **Django y PostgreSQL.** La aplicación se publica en Vercel desde `main`. En el piloto publicado, `DATABASE_URL` apunta a PostgreSQL en Supabase. El build aplica las migraciones y llama a `seed_demo`, que solo carga datos fuera del modo local si `SEFEL_DEMO_SEED_ENABLED=true`.
- **Configuración.** Ajusta la clave de Django, los orígenes autorizados y la configuración de base de datos en el entorno del despliegue. El archivo [`.env.example`](.env.example) sirve de referencia. Guarda tokens, contraseñas y cadenas reales únicamente en el gestor de secretos correspondiente.
- **Correo por n8n.** Django guarda los avisos en la cola de Vercel cuando `SEFEL_N8N_PULL=true`. El [puente de correo](scripts/n8n-email-bridge.py) recupera avisos y los entrega al flujo local de n8n mediante un token compartido. El correo al solicitante usa la dirección que ingresó. Si el puente o n8n se detiene, la cola puede quedar pendiente hasta que el equipo retome el servicio.
- **Instalación local de n8n.** [La guía de puesta en marcha](n8n/puesta-en-marcha.md) incluye el inicio en Windows, la importación del flujo, SMTP, la cola publicada y las pruebas. [Las plantillas de WhatsApp](n8n/plantillas_whatsapp.md) documentan el trabajo para habilitar ese canal más adelante.
- **Fotos y adjuntos.** En Vercel, los archivos nuevos se escriben en `/tmp/sefel-media`. El contenido puede dejar de estar disponible al reciclarse una instancia. El formulario valida hasta 10 MB por archivo y el despliegue puede aplicar un límite total menor por solicitud.

## Requisitos para operar con clientes reales

1. Validar con SEFEL los textos, fotografías, categorías, notificaciones, responsables, permisos, estados y reglas de aceptación y cierre.
2. Implementar almacenamiento persistente con acceso controlado, copias de seguridad y pruebas de recuperación. Revisar los límites y la validación de archivos.
3. Acordar el tratamiento y la retención de datos personales, el modelo de autenticación interna y de clientes, la auditoría, los controles de abuso y el manejo de incidentes.
4. Operar los avisos en infraestructura estable, con alertas y recuperación de fallos. Si SEFEL activa WhatsApp automático, completar la configuración del proveedor, el consentimiento y las plantillas y validar la entrega.
5. Definir ambientes separados, procedimientos de despliegue y soporte, y ampliar las pruebas de permisos, accesibilidad, carga y transiciones de estado.
6. Acordar el alcance de módulos aún ausentes, como cotizaciones, presupuestos, APU, costos, facturación, pagos e integración con sistemas de negocio.
