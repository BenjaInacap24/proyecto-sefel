# Textos de plantillas WhatsApp para SEFEL

Crear estas plantillas en WhatsApp Manager con idioma **Español** y categoría **Utility**. Mantener exactamente los nombres en minúsculas. Cada `{{n}}` debe tener un ejemplo al enviar la plantilla a revisión. Los parámetros se envían en el mismo orden que aparecen.

La integración usa mensajes de plantilla de Meta Cloud API. No reemplazar estos avisos por mensajes libres para iniciar una conversación.

## `sefel_confirmacion_solicitud`

Hola {{1}}. Recibimos tu solicitud «{{2}}». Confirma tus datos y el envío aquí: {{3}}. Si no hiciste esta solicitud, puedes ignorar este mensaje.

Parámetros: nombre del contacto, nombre del proyecto, URL de confirmación.

## `sefel_aviso_solicitud_confirmada`

Nueva solicitud confirmada: {{1}}. Servicio: {{2}}. Contacto: {{3}}. Correo: {{4}}. WhatsApp: {{5}}. Descripción: {{6}}. Revisa la solicitud en Gestión interna.

Parámetros: proyecto, servicio, contacto, correo, teléfono, descripción. Destinatario: número interno de SEFEL.

## `sefel_solicitud_aceptada`

Hola {{1}}. SEFEL aceptó tu solicitud «{{2}}». Código de seguimiento: {{3}}. Consulta el estado aquí: {{4}}. Guarda el código para futuras consultas.

Parámetros: contacto, proyecto, código, URL de seguimiento.

## `sefel_solicitud_rechazada`

Hola {{1}}. SEFEL revisó tu solicitud «{{2}}» y no podrá aceptarla en esta ocasión. Si tienes consultas, contáctanos por los canales oficiales.

Parámetros: contacto, proyecto.

## `sefel_avance_proyecto`

Hola {{1}}. Se registró un nuevo avance para «{{2}}» (código {{3}}): {{4}}. Puedes revisar el historial en Mi proyecto.

Parámetros: contacto, proyecto, código, descripción del avance.

## `sefel_proyecto_terminado`

Hola {{1}}. SEFEL marcó como terminado el proyecto «{{2}}» (código {{3}}). Consulta el seguimiento aquí: {{4}}. El historial queda disponible en Mi proyecto.

Parámetros: contacto, proyecto, código, URL de seguimiento.

## `sefel_proyecto_reabierto`

Hola {{1}}. El proyecto «{{2}}» volvió al estado En progreso. Código de seguimiento: {{3}}. Puedes usarlo en Mi proyecto.

Parámetros: contacto, proyecto, código.

## `sefel_codigo_seguimiento`

Hola {{1}}. El equipo de SEFEL registró el proyecto «{{2}}» con la referencia {{3}}. Puedes consultar su avance en {{4}}. Allí también encontrarás el historial de actualizaciones.

Parámetros: contacto, proyecto, código, URL de seguimiento. Se usa para proyectos ingresados manualmente por el administrador.
