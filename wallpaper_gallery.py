"""Private style settings and demonstration data for VÉRTIGO DAY."""
import datetime as dt
import io
from functools import lru_cache

from PIL import Image, ImageDraw

from wallpaper_design import THEMES, font, render_wallpaper

DEMO_DATE = dt.date(2027, 10, 12)
DEMO_EVENTS = [
    (
        dt.datetime(2027, 10, day, 18),
        dt.datetime(2027, 10, day, 19),
        title,
    )
    for day, title in (
        (2, "Taller lunar"), (4, "Mapa estelar"), (6, "Ensayo polar"),
        (8, "Rodaje piloto"), (9, "Luz violeta"), (12, "Visita a Orión"),
        (12, "Mesa piloto"), (12, "Prueba de luz"), (13, "Expo Violeta"),
        (15, "Proyecto Faro"), (20, "Ruta de Atlas"), (21, "Revisión lunar"),
        (25, "Toma de voz"), (28, "Cierre piloto"), (31, "Muestra Nube"),
    )
] + [(dt.datetime(2027, 10, 16), dt.datetime(2027, 10, 19), "Festival ficticio de Orión")]
DEMO_REMINDERS = [
    (title, 0, f"2027-10-{day:02d}")
    for day, title in (
        (4, "Crear boceto"), (7, "Enviar plano"), (10, "Revisar maqueta"),
        (14, "Probar luces"), (18, "Exportar demo"), (22, "Anotar color"),
        (25, "Ordenar fotos"), (28, "Cerrar guion"),
    )
] + [("Tarea ficticia sin fecha", 0, "")]


def render_demo(theme):
    image = render_wallpaper(DEMO_DATE, DEMO_EVENTS, DEMO_REMINDERS,
                             lambda due: dt.datetime.fromisoformat(due) if due else None, theme)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((380, 660, 826, 722), radius=28, fill="#24201d", outline="#aa9281", width=2)
    draw.text((603, 691), "AGENDA DE EJEMPLO", font=font(24, "bold"), anchor="mm", fill="#f3e7d8")
    return image


@lru_cache(maxsize=len(THEMES))
def demo_jpeg(theme):
    image = render_demo(theme).resize((402, 874), Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=89, optimize=True)
    return buffer.getvalue()


PAGE = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Elegir fondo · VÉRTIGO DAY</title>
  <style>
    :root{color-scheme:dark;font:16px/1.5 system-ui,sans-serif;background:#191614;color:#f5eee4}
    *{box-sizing:border-box}
    body{margin:0 auto;max-width:72rem;padding:1.75rem clamp(1rem,4vw,3rem) 3rem}
    a{color:#e4c4a0;text-underline-offset:.2em}
    h1{font:400 clamp(2.4rem,6vw,4.2rem)/1 Georgia,serif;margin:1.1rem 0 .65rem}
    p{margin:.5rem 0}
    .intro,.description{color:#d4c6b7}
    fieldset{border:0;margin:1.5rem 0;padding:0;min-width:0}
    legend{padding:0 0 .65rem;font-weight:650}
    .choices{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1rem}
    .choice{display:block;cursor:pointer;background:#26211e;border:1px solid #554940;border-radius:1rem;
      padding:.5rem;overflow:hidden}
    .choice:has(input:checked){outline:2px solid #e4c4a0;outline-offset:2px}
    .choice img{display:block;width:100%;aspect-ratio:402/874;background:#191614;border-radius:.65rem}
    .choice input{margin:.65rem .3rem .1rem .25rem;accent-color:#e4c4a0}
    .choice strong,.description{font-size:.92rem}
    .description{display:block;padding:0 .25rem .4rem}
    .active{display:block;margin:0 .25rem .35rem;font-size:.78rem;color:#f2d3ab}
    .settings{display:flex;flex-wrap:wrap;align-items:end;gap:.8rem;margin-top:1.35rem}
    .settings label{display:grid;gap:.35rem;flex:0 1 19rem}
    input[type=password],button{font:inherit;border:1px solid #796959;border-radius:.5rem;padding:.65rem .8rem}
    input[type=password]{background:#231f1c;color:inherit;width:100%}
    button{background:#e4c4a0;color:#231913;font-weight:700;cursor:pointer}
    :focus-visible{outline:2px solid #f6d5aa;outline-offset:3px}
    .notice{border-left:3px solid #e4c4a0;padding:.6rem .8rem;background:#302720}
    @media(max-width:950px){.choices{grid-template-columns:repeat(3,minmax(0,1fr))}}
    @media(max-width:700px){.choices{grid-template-columns:repeat(2,minmax(0,1fr))}}
  </style>
</head>
<body>
  <a href="{{ url_for('home') }}">Volver al panel</a>
  <h1>Estilos de fondo</h1>
  <p class="intro">Compara los diseños con citas y recordatorios ficticios.</p>
  {% if error %}<p role="alert" class="notice">{{ error }}</p>{% endif %}
  {% if saved %}<p role="status" class="notice">Fondo guardado. Ejecuta el atajo para aplicarlo en tu iPhone.</p>{% endif %}
  <form method="post" action="{{ url_for('styles') }}">
    <fieldset>
      <legend>Elige un diseño</legend>
      <div class="choices">
        {% for key, (title, description) in themes.items() %}
        <label class="choice">
          <img src="{{ url_for('style_sample', theme=key) }}" width="402" height="874" alt="">
          <input type="radio" name="theme" value="{{ key }}" {% if selected == key %}checked{% endif %}>
          <strong>{{ title }}</strong>
          <span class="description">{{ description }}</span>
          {% if active == key %}<span class="active">En uso</span>{% endif %}
        </label>
        {% endfor %}
      </div>
    </fieldset>
    <div class="settings">
      <label>Clave de sincronización
        <input type="password" name="token" autocomplete="off" required>
      </label>
      <button type="submit">Guardar estilo</button>
    </div>
  </form>
  <p><a href="{{ url_for('wallpaper') }}">Ver el fondo actual con mi agenda</a></p>
</body>
</html>
"""
