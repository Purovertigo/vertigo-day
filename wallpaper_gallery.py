"""Private style settings and demonstration data for VÉRTIGO DAY."""
import datetime as dt
import io
from functools import lru_cache

from PIL import Image

from wallpaper_design import render_wallpaper

DEMO_DATE = dt.date(2026, 12, 11)
DEMO_EVENTS = [
    (
        dt.datetime(2026, 12, day, 18),
        dt.datetime(2026, 12, day, 19),
        title,
    )
    for day, title in (
        (3, "Entreno"), (5, "Paseo"), (6, "Comida"), (7, "Revisión"),
        (8, "Rodaje"), (10, "Natación"), (11, "Reunión"), (11, "Café"),
        (11, "Recados"), (13, "Club de foto"), (15, "Dentista"), (16, "Taller"),
        (20, "Sendero"), (21, "Recogida"), (23, "Grabación"), (26, "Cine"),
        (28, "Celebración"), (31, "Cena"),
    )
] + [(dt.datetime(2026, 12, 17), dt.datetime(2026, 12, 20), "Escapada a la sierra")]
DEMO_REMINDERS = [
    (title, 0, f"2026-12-{day:02d}")
    for day, title in (
        (4, "Comprar té"), (9, "Llamar"), (10, "Enviar fotos"), (14, "Reservar"),
        (18, "Confirmar"), (22, "Pedir cita"), (23, "Regalos"), (28, "Renovar"),
    )
] + [("Tarea sin fecha", 0, "")]


def render_demo(theme):
    return render_wallpaper(DEMO_DATE, DEMO_EVENTS, DEMO_REMINDERS,
                            lambda due: dt.datetime.fromisoformat(due) if due else None, theme)


@lru_cache(maxsize=4)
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
    .choices{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1rem}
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
