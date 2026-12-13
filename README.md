# VÉRTIGO DAY · Calendario de bloqueo

Consulta tus citas y recordatorios de Apple de un vistazo en la pantalla de bloqueo del iPhone. El atajo VÉRTIGO DAY sincroniza los próximos 30 días y aplica el fondo que genera el servidor. iOS muestra el reloj, los widgets y los botones.

![Editorial, Agenda, Cristal Costa, Marfil y Ámbar con agenda ficticia](fondos-vista-previa.jpg)

| Estilo | Diseño |
| --- | --- |
| Editorial | Calendario mensual en carbón y arena. |
| Agenda | Calendario compacto de alto contraste con una lista de próximas citas. |
| Cristal Costa | Calendario primero, progreso anual debajo y tarjetas translúcidas sobre una foto costera original. |
| Marfil | Calendario claro con tonos de papel y acentos cobre. |
| Ámbar | Barra dorada, halo alrededor de hoy y próximas citas. Adaptado del prototipo v0.4b. |
| Noche cálida | Citas de hoy, mes y pendientes, con un fondo oscuro y acentos arena. |
| Tinta azul | La misma agenda de un vistazo, con un fondo azul profundo. |

[Ver Ámbar a tamaño completo](ambar-vista-previa.jpg) · [Ver Noche cálida y Tinta azul](noche-y-tinta.jpg).

## Vídeo de ejemplo

https://github.com/user-attachments/assets/a6c678a7-ebfb-4399-ad4e-61f95bbae0f2

Demostración visual del estilo Marfil con una agenda ficticia.

## Elige cómo instalarlo

- **[Solo iPhone](INSTALACION.md#1-solo-iphone)**. Modo local experimental con Scriptable y Atajos. Incluye Ámbar, Noche cálida y Tinta azul. Puedes probar los tres con datos ficticios. [Descargar para iPhone (.zip)](https://raw.githubusercontent.com/Purovertigo/vertigo-day/main/VERTIGO-DAY-iPhone.zip).
- **[PC o Mac en casa](INSTALACION.md#2-ordenador-en-casa)**. Usa el equipo que ya tienes para servir el panel y los siete fondos.
- **[Máquina virtual](INSTALACION.md#3-maquina-virtual)**. Usa el servidor del proyecto en una VM privada, con alternativas gratuitas y sus límites.

## Elegir un fondo

Abre el panel desde Safari y toca **Elegir estilo**. También puedes abrir la ruta `/estilos` en la URL de tu servidor. Las miniaturas están marcadas como **Agenda de ejemplo** y se generan con citas y recordatorios ficticios definidos en el código. Elige un diseño, introduce tu clave de sincronización y toca **Guardar estilo**. Luego ejecuta tu atajo en el iPhone para aplicar el fondo. El servidor recuerda tu elección y la usa en `/wallpaper.png`.

Si quieres fijar un fondo distinto en un atajo concreto, añade `?theme=editorial`, `?theme=agenda`, `?theme=cristal`, `?theme=marfil`, `?theme=ambar`, `?theme=noche` o `?theme=tinta` a la descarga de la imagen. Esa selección solo afecta a esa petición.

El fondo aplicado desde el atajo muestra tu agenda real. El estilo Cristal Costa compone el efecto de vidrio en el PNG sobre la foto incluida; iOS recibe una imagen final.

## Servidor

En un servidor con Python 3, instala las dependencias con `python3 -m pip install -r requirements.txt`. Desde la carpeta del proyecto, crea localmente el archivo `token.txt` con una clave nueva:

```sh
umask 077
python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > token.txt
waitress-serve --listen=127.0.0.1:8765 app:app
```

Conecta el iPhone por tu red privada o mediante un proxy privado que dé acceso al puerto local y mantén ese acceso restringido. El endpoint de la imagen y el panel muestran datos de la agenda. Usa una URL base alcanzable desde el iPhone, por ejemplo `https://tu-servidor.example`. `day.db` se crea en el primer uso. En Linux instala `fonts-dejavu-core` si falta la familia DejaVu.

## Actualizar una instalación existente

Haz una copia de tu carpeta actual. Copia `app.py`, `wallpaper_design.py`, `wallpaper_gallery.py`, `wallpaper_today.py` y `cristal-costa.jpg` juntos en la carpeta donde vive el servicio. Conserva `day.db`, `token.txt` y, si usas los ajustes del panel, los archivos `organizer-*.json`. Reinicia el servicio con su configuración habitual. Abre `/estilos` y comprueba las muestras de los siete estilos. Si el atajo ya descarga `/wallpaper.png`, la elección guardada se aplicará cuando lo vuelvas a ejecutar.

## Configuración en Atajos

1. Crea un atajo llamado **VÉRTIGO DAY · Calendario de bloqueo** o duplica y renombra tu atajo actual. Guarda una variable de texto para la URL base y otra para la clave. Los valores de ejemplo son `https://tu-servidor.example` y `TU_CLAVE`.
2. Busca los eventos de los próximos 30 días y los recordatorios sin completar. Envía un POST a `URL_BASE/sync` con la cabecera `X-Vertigo-Token` y JSON con las listas `events` y `reminders`. Si tu atajo antiguo enviaba la clave por URL, mueve ese valor a la cabecera y borra el parámetro de la URL:

   ```json
   {
     "events": [{"title":"Cita de ejemplo","start":"2026-12-11T18:00:00","end":"2026-12-11T19:00:00","calendar":"Personal"}],
     "reminders": [{"title":"Tarea de ejemplo","priority":"alta","due":"2026-12-11T17:00:00","list":"Personal"}]
   }
   ```

   Usa fechas ISO 8601. Si un recordatorio carece de fecha, envía `due` como texto vacío. Para evitar sustituir la agenda con datos incompletos, ejecuta el POST solo después de que ambas búsquedas hayan terminado correctamente.
3. Tras recibir una respuesta correcta, descarga `URL_BASE/wallpaper.png` y pásala a la acción de definir el fondo de pantalla de bloqueo. Haz una prueba manual para aceptar permisos y comprobar el encuadre. La ejecución automática con el iPhone bloqueado requiere una prueba independiente.

## Compartir una copia

Comparte el enlace de este repositorio o descarga el código con **Code → Download ZIP**.

Si también quieres compartir el atajo, duplica tu copia personal y llama a la nueva **VÉRTIGO DAY · Calendario de bloqueo**. Sustituye la URL y la clave en todas las acciones por los valores de ejemplo. Añade dos preguntas de importación para que cada persona introduzca sus propios valores y usa **Compartir → Copiar enlace de iCloud** en la copia.

- [Compartir atajos en el iPhone](https://support.apple.com/es-lamr/guide/shortcuts/apdf01f8c054/ios)
- [Añadir preguntas de importación](https://support.apple.com/guide/shortcuts/add-import-questions-to-shared-shortcuts-apdf330fd3a0/10.0/ios/27)

## Licencia

El código se distribuye bajo la [licencia MIT](LICENSE).
