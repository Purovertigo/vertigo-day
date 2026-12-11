# VÉRTIGO DAY · Calendario de bloqueo

Consulta tus citas y recordatorios de Apple de un vistazo en la pantalla de bloqueo del iPhone. El diseño muestra el avance del año, el día actual y las citas de varios días en una sola barra.

El atajo **VÉRTIGO DAY · Calendario de bloqueo** reúne los eventos de los próximos 30 días y los recordatorios pendientes, envía los datos al servidor y aplica el fondo que este genera. iOS muestra el reloj, los widgets y los botones.

Este paquete contiene el servidor y el nuevo diseño del fondo. Cada persona usa su propio servidor y su propia clave. La imagen del calendario contiene los títulos de las citas y de los recordatorios con fecha y queda visible en la pantalla de bloqueo.

![Vista previa con datos de ejemplo](pantalla-de-bloqueo.jpg)

## Servidor

En un servidor con Python 3, instala las dependencias con `python3 -m pip install -r requirements.txt`. Desde la carpeta del proyecto, crea localmente el archivo `token.txt` con una clave nueva:

```sh
umask 077
python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > token.txt
waitress-serve --listen=127.0.0.1:8765 app:app
```

Conecta el iPhone por tu red privada o mediante un proxy privado que dé acceso al puerto local y mantén ese acceso restringido. El endpoint de la imagen y el panel muestran datos de la agenda. Usa una URL base alcanzable desde el iPhone, por ejemplo `https://tu-servidor.example`. `day.db` se crea en el primer uso. En Linux instala `fonts-dejavu-core` si falta la familia DejaVu.

## Actualizar una instalación existente

Haz una copia de tu carpeta actual. Sustituye `app.py` y añade `wallpaper_design.py` junto a él. Conserva `day.db`, `token.txt` y, si usas los ajustes del panel, los archivos `organizer-*.json`. Reinicia el servicio con su configuración habitual. Comprueba en el navegador que `/wallpaper.png` muestra el diseño nuevo y después ejecuta tu atajo existente.

## Configuración en Atajos

1. Crea un atajo llamado **VÉRTIGO DAY · Calendario de bloqueo**. Si ya tienes uno que sincroniza tu agenda, puedes duplicarlo y renombrar la copia. Guarda una variable de texto para la URL base y otra para la clave. Los valores de ejemplo son `https://tu-servidor.example` y `TU_CLAVE`.
2. Busca los eventos de los próximos 30 días y los recordatorios sin completar. Envía un POST a `URL_BASE/sync` con la cabecera `X-Vertigo-Token` y JSON con las listas `events` y `reminders`:

   ```json
   {
     "events": [{"title":"Cita de ejemplo","start":"2026-12-11T18:00:00","end":"2026-12-11T19:00:00","calendar":"Personal"}],
     "reminders": [{"title":"Tarea de ejemplo","priority":"alta","due":"2026-12-11T17:00:00","list":"Personal"}]
   }
   ```

   Usa fechas ISO 8601. Si un recordatorio carece de fecha, envía `due` como texto vacío. Para evitar sustituir la agenda con datos incompletos, ejecuta el POST solo después de que ambas búsquedas hayan terminado correctamente.
3. Tras recibir una respuesta correcta, descarga `URL_BASE/wallpaper.png` y pásala a la acción de definir el fondo de pantalla de bloqueo. Haz una prueba manual para aceptar permisos y comprobar el encuadre. La ejecución automática con el iPhone bloqueado requiere una prueba independiente.

## Compartir una copia

Comparte el enlace de este repositorio o descarga el código desde **Code → Download ZIP**.

Para compartir también el atajo de iPhone:

1. Duplica tu atajo y llama a la copia **VÉRTIGO DAY · Calendario de bloqueo**.
2. Sustituye la URL y la clave por los valores de ejemplo. Revisa las acciones de envío y descarga.
3. Añade dos preguntas de importación para que cada persona introduzca su propia URL y clave.
4. Desde el editor de la copia, pulsa **Compartir → Copiar enlace de iCloud**.

- [Compartir atajos en el iPhone](https://support.apple.com/es-lamr/guide/shortcuts/apdf01f8c054/ios)
- [Añadir preguntas de importación](https://support.apple.com/guide/shortcuts/add-import-questions-to-shared-shortcuts-apdf330fd3a0/10.0/ios/27)
