# Instalar VÉRTIGO DAY

| Opción | Qué necesitas | Qué obtienes |
| --- | --- | --- |
| [Solo iPhone](#1-solo-iphone) | Scriptable y Atajos | Calendario Ámbar local. Los eventos y recordatorios se procesan en el iPhone. |
| [Un PC o Mac que ya tienes](#2-ordenador-en-casa) | Python y, para acceso remoto privado, Tailscale | Panel, cinco estilos y acceso mientras el equipo está encendido y conectado. |
| [Una máquina virtual](#3-maquina-virtual) | Cuenta de un proveedor y una VM con almacenamiento persistente | El mismo panel, sin depender de un ordenador encendido en casa. |

El fondo aplicado desde Atajos muestra lo que figure en tu agenda. Usa el modo de ejemplo para preparar capturas públicas.

<a id="1-solo-iphone"></a>
## 1. Solo iPhone

Esta edición incluye Ámbar. Usa las APIs de Calendario y Recordatorios de Scriptable para generar la imagen en el dispositivo. El script no realiza peticiones de red ni necesita una URL, una clave o iCloud para procesar la agenda.

1. Instala [Scriptable desde App Store](https://apps.apple.com/es/app/scriptable/id1405459188).
2. Descarga [VERTIGO-DAY-iPhone.scriptable](VERTIGO-DAY-iPhone.scriptable?raw=true). En **Archivos**, comparte el archivo con **Scriptable**. Si la opción de compartir no aparece, abre [el código](vertigo-day-iphone.js), cópialo en un script nuevo de Scriptable y llámalo **VÉRTIGO DAY · iPhone**.
3. Ejecuta el script dentro de Scriptable para abrir una vista previa con agenda ficticia. Esta ejecución no pide permiso para leer tus citas.
4. En **Atajos** crea **VÉRTIGO DAY · Actualizar fondo** y añade las acciones de esta tabla.

| Orden | Acción | Parámetro |
| --- | --- | --- |
| 1 | Scriptable → Ejecutar script (*Run Script*) | **VÉRTIGO DAY · iPhone**. Si el campo de parámetro pide una variable, añade antes una acción **Texto** y pásala como entrada. Texto `demo` para probar o `fondo` para usar tu agenda. |
| 2 | Base64 | Cambia la operación a **Decodificar** y usa el resultado de Scriptable. |
| 3 | Obtener imágenes de la entrada | Usa los datos decodificados para entregar la imagen PNG a la siguiente acción. |
| 4 | Establecer fondo de pantalla | Aplica la imagen a tu pantalla de bloqueo. En la primera prueba conserva la vista previa si aparece esa opción. |

Empieza con `demo` y ejecuta el atajo con el iPhone desbloqueado. Cuando veas el fondo de muestra correctamente, cambia el parámetro a `fondo` y concede permisos de acceso a Calendario y Recordatorios. La imagen se genera con los eventos de los próximos 30 días y los recordatorios pendientes, con un contador para los que no tienen fecha.

La integración completa con Atajos y la ejecución automática con el iPhone bloqueado están pendientes de validación en un dispositivo real. Después de confirmar el primer uso manual, puedes probar una automatización de hora del día que ejecute el atajo mientras el teléfono está bloqueado. Comprueba en esa prueba si iOS pide intervención y si la imagen se aplica.

Fuentes de la aplicación y las automatizaciones: [Scriptable donde documenta Calendario](https://scriptable.app/docs/reference/calendarevent/), [Recordatorios](https://scriptable.app/docs/reference/reminder/), [entrada y salida de Atajos](https://scriptable.app/docs/reference/script/) y [Atajos de Apple](https://support.apple.com/guide/shortcuts/add-automations-apdfbdbd7123/ios).

<a id="2-ordenador-en-casa"></a>
## 2. Ordenador en casa

Puedes usar un equipo con Debian, Ubuntu, Windows o macOS y Python 3.11 o posterior. Descarga el repositorio (**Code → Download ZIP**), descomprímelo y abre una terminal en esa carpeta. Si el equipo entra en suspensión, el iPhone no podrá actualizar el fondo hasta que vuelva a estar disponible.

### Debian, Ubuntu o macOS

En Debian o Ubuntu, si faltan Python, el entorno virtual o las fuentes, instala `python3`, `python3-venv` y `fonts-dejavu-core` desde el gestor de paquetes. En macOS instala un Python compatible si no lo tienes.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
if [ ! -f token.txt ]; then
  (umask 077; .venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))' > token.txt)
fi
.venv/bin/waitress-serve --listen=127.0.0.1:8765 app:app
```

### Windows · PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path token.txt)) {
    .\.venv\Scripts\python.exe -c "from pathlib import Path; import secrets; Path('token.txt').write_text(secrets.token_urlsafe(32), encoding='utf-8')"
}
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8765 app:app
```

Comprueba en el ordenador que abre [el panel local](http://127.0.0.1:8765/estilos). Las muestras del selector son ficticias. La base SQLite y la clave quedan en esa carpeta.

### Abrir el panel desde el iPhone

Instala [Tailscale](https://tailscale.com/download) en ambos dispositivos y conéctalos a tu red privada de Tailscale. En otra terminal del ordenador ejecuta:

```sh
tailscale serve --bg 8765
```

Si tu instalación requiere permisos, usa `sudo` en Linux o la terminal de administrador en Windows. Sigue el paso de activación HTTPS si Tailscale lo pide. Usa **Serve** para el servicio privado, ya que el panel y el fondo pueden mostrar títulos de la agenda. Usa la URL que muestra `tailscale serve status` en Safari y en la [configuración del atajo con servidor](README.md#configuración-en-atajos). La clave del POST se lee de `token.txt` y se envía en la cabecera `X-Vertigo-Token`.

Tailscale ofrece un [plan personal gratuito](https://tailscale.com/pricing). Consulta [la documentación de Serve](https://tailscale.com/docs/reference/tailscale-cli/serve) si la sintaxis o los permisos de tu instalación difieren.

<a id="3-maquina-virtual"></a>
## 3. Máquina virtual

En una VM de Debian o Ubuntu con disco persistente se puede usar el mismo arranque anterior. El código escucha en `127.0.0.1`; Tailscale Serve da acceso al iPhone por la red privada. Conserva con acceso restringido `day.db` y `token.txt` al actualizar o mover el servicio. Cada persona debe tener su propia instancia, porque la sincronización de esta aplicación usa una única agenda por base de datos.

- **Oracle Cloud Always Free.** Comprueba que la VM y el disco figuran como elegibles en tu región principal antes de crearlos. Puede faltar capacidad en esa región y Oracle puede recuperar máquinas inactivas. Oracle indica que habitualmente pide una tarjeta y un teléfono al registrarse. [Recursos y límites de Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) · [Registro y prueba gratuita](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm).
- **Google Cloud.** El nivel gratuito incluye una VM `e2-micro` en determinadas regiones de EE. UU., con cuota de disco estándar y transferencia. Sigue siendo necesario controlar los recursos y la facturación de servicios fuera de cuota. [Detalle del programa gratuito](https://docs.cloud.google.com/free/docs/free-cloud-features?hl=es).
- **Render gratuito.** Se suspende tras 15 minutos sin peticiones y su almacenamiento local es efímero. La aplicación actual perdería su SQLite al suspenderse o reiniciarse en ese plan. [Límites de Render](https://render.com/docs/free).

Vuelve al [README principal](README.md) para elegir un estilo, actualizar una instalación o compartir el proyecto.
