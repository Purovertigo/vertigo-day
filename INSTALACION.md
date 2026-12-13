# Instalar VÉRTIGO DAY, paso a paso

| Si tienes… | Empieza aquí | Qué vas a ver |
| --- | --- | --- |
| Solo un iPhone | [1. Solo iPhone](#solo-iphone) | Ámbar, Noche cálida o Tinta azul con tu agenda. |
| Un ordenador que puedes dejar encendido | [2. Ordenador en casa](#ordenador-en-casa) | El panel y los siete fondos. |
| Quieres el panel sin dejar un ordenador encendido | [3. Máquina virtual](#maquina-virtual) | El mismo panel, alojado en la nube. |

**Si solo quieres que el calendario aparezca en la pantalla de bloqueo, empieza por el iPhone.** Puedes probar el diseño con una agenda ficticia antes de dar acceso a tus citas.

<a id="1-solo-iphone"></a>
<a id="solo-iphone"></a>
## 1. Solo iPhone

Necesitas dos apps: **Atajos** de Apple y [**Scriptable** de la App Store](https://apps.apple.com/es/app/scriptable/id1405459188). El teléfono prepara la imagen con tus datos. La configuración de este modo no usa servidor, URL ni clave.

### A. Importa el archivo en Scriptable

1. Abre en **Safari** la [descarga de VÉRTIGO DAY para iPhone (.zip)](https://raw.githubusercontent.com/Purovertigo/vertigo-day/main/VERTIGO-DAY-iPhone.zip). Si Safari te pregunta, toca **Descargar**.
2. En **Archivos → Descargas**, toca **VERTIGO-DAY-iPhone.zip**. Se creará una carpeta. Si no encuentras el ZIP, toca la flecha de descargas en Safari para localizarlo.
3. Abre la carpeta, mantén pulsado **VERTIGO-DAY-iPhone.scriptable** y toca **Compartir → Scriptable**. Si no ves Scriptable, toca **Más** en la fila de apps.
4. En **Scriptable**, abre **VÉRTIGO DAY · iPhone**, pulsa ▶︎ y elige un fondo. Verás una imagen marcada **Agenda de ejemplo**.

**Si ya lo tienes instalado**, abre [el código para copiar](https://raw.githubusercontent.com/Purovertigo/vertigo-day/main/vertigo-day-iphone.js), mantén pulsado el texto y toca **Seleccionar todo → Copiar**. Abre tu script en Scriptable y sustituye el código. Así el atajo que ya tienes sigue apuntando al mismo script.

Si la importación desde Archivos falla, puedes usar ese mismo código. En Scriptable toca **+**, pega el texto y nombra el script **VÉRTIGO DAY · iPhone**.

### B. Crea el atajo que pone el fondo

1. Abre **Atajos**, toca **+** y ponle **VÉRTIGO DAY · Actualizar fondo**.
2. Añade las acciones en este orden. Cada acción recibe el resultado de la anterior, salvo donde se indica.

| Orden | Busca en Atajos | Configúralo así |
| --- | --- | --- |
| 1 | **Texto** | Escribe `demo`. Más adelante cambiarás esa palabra por `fondo`. |
| 2 | **Ejecutar script** de Scriptable (*Run Script*) | Selecciona **VÉRTIGO DAY · iPhone** y pon el resultado de **Texto** como parámetro del script. |
| 3 | **Base64** | Selecciona **Decodificar** y usa el resultado de **Ejecutar script**. |
| 4 | **Obtener imágenes de la entrada** | Usa los datos de **Base64**. |
| 5 | **Establecer fondo de pantalla** | Usa la imagen de la acción anterior. Selecciona tu fondo o la **pantalla de bloqueo**, según lo que muestre tu versión de iOS. |

3. Pulsa ▶︎ en Atajos con el iPhone desbloqueado. Acepta los avisos que correspondan y confirma la vista previa si aparece. Bloquea el iPhone y comprueba que ves **Agenda de ejemplo**.
4. Si todo se ve bien, cambia `demo` por `fondo` en la acción **Texto** y vuelve a ejecutar. Concede a Scriptable acceso a **Calendarios** y **Recordatorios** cuando iOS lo pida. Al bloquear el iPhone, el fondo debe reflejar tus citas y recordatorios.

### Elige el diseño del atajo

La primera acción **Texto** indica qué fondo quieres usar. Escribe una de estas opciones y ejecuta el atajo para aplicarla.

| Diseño | Con agenda de ejemplo | Con tu agenda |
| --- | --- | --- |
| Ámbar | `demo` | `fondo` |
| Noche cálida | `demo noche` | `fondo noche` |
| Tinta azul | `demo tinta` | `fondo tinta` |

Los dos fondos nuevos muestran las citas de hoy, el mes, los recordatorios pendientes y los próximos días. Puedes abrir Scriptable y previsualizar cada diseño con citas inventadas. La selección de la vista previa es independiente del texto guardado en el atajo.

### C. Si quieres que se actualice solo

Primero comprueba que la ejecución manual termina bien. Después puedes hacer esta prueba:

1. En **Atajos → Automatización**, toca **+** y elige **Hora del día**. Para probar, programa una hora unos minutos más tarde.
2. Selecciona **Ejecutar inmediatamente** si aparece. En versiones donde la opción se llama **Solicitar confirmación**, desactívala.
3. Selecciona **VÉRTIGO DAY · Actualizar fondo**. Si iOS te muestra un editor vacío, añade **Ejecutar atajo** y elige ese nombre.
4. Añade un recordatorio de prueba con fecha de hoy y bloquea el iPhone antes de la hora elegida. Después, comprueba si el recordatorio aparece en el fondo y si iOS pidió autorización.

**Estado de la prueba:** el script está comprobado con datos simulados. Aún falta verificar en un iPhone real que toda la cadena funciona, tanto manualmente como con la pantalla bloqueada.

### Si te atascas en el iPhone

- **Sale «Agenda de ejemplo» cuando esperabas tus citas.** Revisa que la primera acción tenga `fondo`, `fondo noche` o `fondo tinta` y que su resultado llegue al parámetro de Scriptable.
- **No aparecen tus citas o recordatorios.** Revisa **Ajustes → Privacidad y seguridad → Calendarios / Recordatorios → Scriptable**. Para la prueba, crea una cita próxima y un recordatorio sin completar con fecha.
- **Atajos dice que no hay imagen.** Comprueba que Base64 esté en **Decodificar**. Para saber en qué punto falla, añade temporalmente **Vista rápida** justo después de **Obtener imágenes de la entrada**.
- **La imagen se corta o cubre el reloj.** Abre la vista previa del fondo, ajusta el zoom y confirma solo cuando se vea la cuadrícula completa. El encuadre puede variar según el modelo y los widgets.

[Ayuda de Apple para crear automatizaciones](https://support.apple.com/es-es/guide/shortcuts/-apdfbdbd7123/ios) · [Ejecutar una automatización sin preguntar](https://support.apple.com/es-es/guide/shortcuts/-apd602971e63/ios) · [Documentación de Scriptable para Atajos](https://scriptable.app/docs/reference/script/)

<a id="2-ordenador-en-casa"></a>
<a id="ordenador-en-casa"></a>
## 2. Un ordenador en casa

Puedes usar un equipo con Windows, macOS, Debian o Ubuntu. El ordenador hace de servidor. Si lo apagas o entra en suspensión, el iPhone conservará el último fondo y podrá actualizarlo cuando el equipo vuelva a estar disponible.

### A. Descarga y arranca el panel

Si el servidor ya funciona, sigue [la actualización del README](README.md#actualizar-una-instalación-existente) y conserva el puerto que ya uses. Los comandos de esta sección son para una instalación nueva.

1. Instala **Python 3.11 o posterior**. En [Python.org](https://www.python.org/downloads/) encontrarás los instaladores para Windows y macOS. En Debian o Ubuntu, si el gestor de paquetes ofrece una versión compatible, puedes instalar los paquetes con `sudo apt install python3 python3-venv fonts-dejavu-core`.
2. En la [portada de VÉRTIGO DAY](https://github.com/Purovertigo/vertigo-day), pulsa **Code → Download ZIP**. Descomprime el ZIP en una carpeta donde lo puedas dejar guardado. Dentro deben verse `app.py` y `requirements.txt`.
3. Abre la terminal en esa carpeta. En Windows puedes navegar a la carpeta en el Explorador, escribir `powershell` en la barra de direcciones y pulsar Intro. En macOS o Linux, escribe `cd ` en la terminal, arrastra la carpeta a esa ventana y pulsa Intro.
4. Pega **solo** el bloque de tu sistema. El último comando deja el servidor en marcha. Mantén esa ventana abierta durante la prueba.

**macOS, Debian o Ubuntu**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
if [ ! -f token.txt ]; then
  (umask 077; .venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))' > token.txt)
fi
.venv/bin/waitress-serve --listen=127.0.0.1:8765 app:app
```

**Windows · PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path token.txt)) {
    .\.venv\Scripts\python.exe -c "from pathlib import Path; import secrets; Path('token.txt').write_text(secrets.token_urlsafe(32), encoding='utf-8')"
}
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8765 app:app
```

5. En el navegador **del ordenador**, abre [127.0.0.1:8765/estilos](http://127.0.0.1:8765/estilos). Debes ver las siete muestras. La clave personal está dentro de `token.txt`. Consérvala y úsala solo en tu panel o tu atajo.

<a id="conectar-iphone"></a>
### B. Conecta el iPhone por Tailscale

1. Instala [Tailscale](https://tailscale.com/download) en el ordenador y en el iPhone. Inicia sesión en ambos con la misma red personal. Si iOS pide añadir una configuración VPN, acéptala para conectar ese dispositivo. En Linux, tras instalar Tailscale puedes iniciar sesión con `sudo tailscale up` y el enlace que aparece en la terminal.
2. Con el servidor aún funcionando, abre **otra** terminal en el ordenador y ejecuta:

   ```sh
   tailscale serve --bg 8765
   tailscale serve status
   ```

3. Si aparece un enlace para activar HTTPS, ábrelo y completa ese paso. En Windows abre la terminal como administrador si el comando lo solicita. En Linux prueba `sudo tailscale serve --bg 8765` si tu instalación indica que faltan permisos.
4. Copia la URL HTTPS que muestra `tailscale serve status`. Abre esa dirección en Safari del iPhone con Tailscale conectado. Si cargas el panel, ya puedes tocar **Elegir estilo**. Para guardar uno, el panel pide la clave de `token.txt`.

**Usa Tailscale Serve, que comparte el panel dentro de tu red privada.** El panel y el fondo pueden mostrar títulos de la agenda. Para esta instalación no necesitas abrir puertos del router. [Plan personal de Tailscale](https://tailscale.com/pricing) · [Instalar Tailscale](https://tailscale.com/docs/install) · [Documentación de Serve](https://tailscale.com/docs/reference/tailscale-cli/serve)

### C. Configura el atajo que sincroniza con el ordenador

[Guía de Apple para configurar una solicitud en Atajos](https://support.apple.com/es-es/guide/shortcuts-mac/apd58d46713f/mac)

Si ya tienes un atajo de VÉRTIGO DAY que sincroniza con un servidor, ábrelo en el editor. Cambia la URL base tanto en el envío como en la descarga, y actualiza la clave de la cabecera **X-Vertigo-Token**. Ejecuta el atajo desbloqueado y comprueba en el panel que cambia **Última sincronización**.

Si empiezas desde cero, crea otro atajo en **Atajos → +** y sigue esta secuencia. El parámetro `fondo` de la primera opción es para el modo iPhone local. Aquí vas a enviar tu agenda al ordenador y descargar el fondo ya generado.

| Paso | Acciones de Atajos | Qué guardar o conectar |
| --- | --- | --- |
| 1. Configuración | **Texto** y **Establecer variable**, dos veces | Guarda la dirección de Tailscale como `URLBase`, sin barra final. Guarda el texto de `token.txt` como `Clave`. |
| 2. Eventos | **Buscar eventos de calendario**, **Repetir con cada ítem**, **Obtener detalles de eventos de calendario**, **Formatear fecha**, **Diccionario**, **Añadir a variable** | Busca los eventos de los próximos 30 días. Por cada uno, guarda un diccionario con `title`, `start`, `end` y `calendar`. Usa fecha personalizada `yyyy-MM-dd'T'HH:mm:ss` para inicio y fin. Añade cada diccionario a `Eventos`. |
| 3. Recordatorios | **Buscar recordatorios**, **Repetir con cada ítem**, **Obtener detalles de recordatorios**, **Diccionario**, **Añadir a variable** | Filtra los que siguen sin completar. Guarda un diccionario por recordatorio con `title`, `priority`, `due` y `list`. Si no tiene vencimiento, `due` debe ir vacío. Con fecha, usa el mismo formato del paso 2. Añade cada diccionario a `Recordatorios`. |
| 4. Enviar | **URL**, **Obtener contenido de URL** | Usa `URLBase/sync`, método **POST**, cabecera `X-Vertigo-Token` con `Clave` y cuerpo **JSON**. Envía `Eventos` en `events` y `Recordatorios` en `reminders`, ambas como listas. |
| 5. Aplicar | **URL**, **Obtener contenido de URL**, **Obtener imágenes de la entrada**, **Establecer fondo de pantalla** | Usa `URLBase/wallpaper.png`, con método **GET**. Usa la imagen descargada como fondo de bloqueo. |

Antes de los bucles del paso 2 y 3, inicializa `Eventos` y `Recordatorios` con dos acciones **Lista** vacías. De esa forma el envío sigue teniendo el formato correcto aunque ese día no haya resultados. Si una búsqueda da error, corrígela antes de ejecutar el POST. Puedes comparar el cuerpo con el [ejemplo JSON del README](README.md#configuración-en-atajos).

**Comprobación:** ejecuta el atajo desbloqueado. El POST normalmente responde `OK eventos=… recordatorios=…`. Si ves **401**, revisa el contenido de `token.txt` y que la clave esté en la cabecera **X-Vertigo-Token**. Si cargas el panel en el ordenador pero Safari en el iPhone no abre la URL privada, comprueba que ambos dispositivos están conectados a Tailscale y que Serve muestra el destino `127.0.0.1:8765`.

### D. Que arranque al encender el equipo

Para probar en casa basta con mantener abierta la terminal. Si quieres dejarlo funcionando tras reiniciar un **Debian o Ubuntu**, consulta el [arranque automático de Linux](#arranque-linux). Si mantienes Windows o macOS, deja la ventana abierta durante el primer uso y configura el equipo para que no entre en suspensión cuando esperes sincronizar.

<a id="3-maquina-virtual"></a>
<a id="maquina-virtual"></a>
## 3. Máquina virtual

Una máquina virtual es un ordenador en Internet. Instalas el mismo servidor y lo conectas al iPhone por Tailscale. Cada persona debe tener su propia instalación. El servidor actual guarda una agenda por base de datos.

### Oracle Cloud Always Free

1. Crea una cuenta **Oracle Cloud Free Tier** y elige tu región principal. Oracle suele pedir teléfono y tarjeta para verificar el alta. Revisa las condiciones actuales y conserva el plan gratuito si ese es tu objetivo.
2. En la consola de Oracle entra en **Compute → Instances → Create instance**. Ponle un nombre como `vertigo-day`. Selecciona una imagen de **Ubuntu 24.04** si se ofrece en la configuración elegida. Busca una máquina y un volumen de arranque marcados **Always Free eligible** y revisa la estimación antes de crearla. La disponibilidad depende de la región.
3. En **Add SSH keys**, sube tu clave **pública** si ya tienes una. Si eliges generar un par, descarga la clave privada y guárdala en tu ordenador. Si es tu primera VM y vas a entrar por SSH desde casa, usa el asistente de red de Oracle para crear o seleccionar una subred pública y asignar una IPv4 pública. En las reglas de entrada, limita el puerto TCP 22 a tu IP pública, con el formato `TU-IP/32`. Tailscale no necesita que publiques el panel en los puertos 80, 443 o 8765.
4. Espera a que la máquina figure como **Running**. Copia la dirección IP o usa las instrucciones de conexión de la consola. Con una imagen Ubuntu, en Terminal o PowerShell la conexión suele hacerse así, sustituyendo la ruta de la clave y la dirección:

   ```sh
   ssh -i ruta-a-tu-clave-privada ubuntu@IP-DE-LA-VM
   ```

5. Ya dentro de Ubuntu, ejecuta:

   ```sh
   sudo apt update
   sudo apt install -y git curl python3 python3-venv fonts-dejavu-core
   cd ~
   git clone https://github.com/Purovertigo/vertigo-day.git
   cd vertigo-day
   ```

6. Ejecuta el bloque **macOS, Debian o Ubuntu** de la [opción 2](#ordenador-en-casa). Comprueba el servidor dentro de la VM, desde otra sesión SSH, con `curl --fail http://127.0.0.1:8765/estilos -o /dev/null`.
7. Instala [Tailscale para Linux](https://tailscale.com/docs/install/linux), conecta la VM a la misma red privada que el iPhone y sigue [los pasos B y C](#conectar-iphone) de la opción 2. Cuando funcione, configura el [arranque automático de Linux](#arranque-linux) para que el servidor continúe al cerrar SSH.
8. Guarda una copia privada de `day.db` y `token.txt` si quieres poder trasladar la instalación sin volver a configurarla.

Oracle puede quedarse sin capacidad en tu región principal o retirar máquinas gratuitas inactivas. Si no encuentras una configuración elegible, puedes continuar con otro proveedor o usar la opción solo iPhone. [Crear y conectar una VM en Oracle](https://docs.oracle.com/en-us/iaas/Content/Compute/tutorials/first-linux-instance/overview.htm) · [Límites de Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)

### Google Cloud y Render

- **Google Cloud.** En **Compute Engine → VM instances → Create instance**, selecciona una región elegible en EE. UU., una `e2-micro` y un disco persistente estándar dentro de la cuota gratuita. Revisa el resumen de costes, incluida la red, antes de confirmar. Usa **SSH** desde la consola y continúa desde el paso 5 de Oracle. [Cuotas gratuitas oficiales](https://docs.cloud.google.com/free/docs/free-cloud-features?hl=es)
- **Render gratuito.** Se duerme con la inactividad y su almacenamiento local es temporal. La versión actual perdería SQLite al suspenderse o reiniciarse en ese plan. [Límites de Render](https://render.com/docs/free)

<a id="arranque-linux"></a>
## Extra: arranque automático en Debian o Ubuntu

Este paso supone que has instalado VÉRTIGO DAY en `~/vertigo-day` y que ya has probado que arranca manualmente. Si sigue abierto en otra terminal, páralo con **Ctrl+C** antes de crear el servicio.

```sh
cd ~/vertigo-day
ruta=$(pwd)
usuario=$(id -un)
sudo tee /etc/systemd/system/vertigo-day.service >/dev/null <<UNIT
[Unit]
Description=VÉRTIGO DAY
After=network.target

[Service]
User=$usuario
WorkingDirectory=$ruta
ExecStart=$ruta/.venv/bin/waitress-serve --listen=127.0.0.1:8765 app:app
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now vertigo-day.service
systemctl is-active vertigo-day.service
```

Si responde `active`, el servicio está en marcha. Vuelve a abrir el panel desde el iPhone para verificar el recorrido completo. Si da error, mira el registro con `journalctl -u vertigo-day.service -n 40 --no-pager`.

[Volver al README principal](README.md)
