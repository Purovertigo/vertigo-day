from flask import Flask, abort, redirect, request, send_file, render_template_string, url_for
from wallpaper_design import DEFAULT_THEME, THEMES, render_wallpaper
from wallpaper_gallery import PAGE as STYLES_PAGE, demo_jpeg
from hmac import compare_digest
from pathlib import Path
import datetime as dt, calendar, sqlite3, io, os, json, hashlib
app = Flask(__name__)
BASE = os.path.dirname(__file__)
DB = os.path.join(BASE, 'day.db')
TOKEN_FILE = os.path.join(BASE, 'token.txt')
names = ['Importante y urgente', 'Importante', 'Urgente', 'Algún día']
colors = ['#ff8279', '#75afff', '#ffd16b', '#aab4c5']

def token_ok():
    try: tok = open(TOKEN_FILE).read().strip()
    except Exception: return False
    if not tok: return False
    return request.headers.get('X-Vertigo-Token') == tok or request.args.get('t') == tok

def db():
    c = sqlite3.connect(DB)
    c.execute('CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, title TEXT, start TEXT, end TEXT, cal TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS reminders(id INTEGER PRIMARY KEY, title TEXT, quad INTEGER, due TEXT, lista TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)')
    return c

def parse_dt(s):
    if not s: return None
    s = str(s).strip()
    for f in ('%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S', '%d/%m/%Y %H:%M', '%Y-%m-%d'):
        try: return dt.datetime.strptime(s, f)
        except Exception: pass
    try: return dt.datetime.fromisoformat(s.replace('Z', ''))
    except Exception: return None

def quad_of(p):
    s = str(p).strip().lower()
    if s in ('3', 'alta', 'high', '¡¡¡'): return 0
    if s in ('2', '5', 'media', 'medium', '¡¡'): return 1
    if s in ('1', '9', 'baja', 'low', '¡'): return 2
    return 3

@app.route('/sync', methods=['POST'])
def sync():
    if not token_ok(): return ('No autorizado', 401)
    raw = request.get_data(as_text=True) or ''
    events, rems = [], []
    if raw.strip().startswith('{'):
        try:
            data = json.loads(raw)
            for e in data.get('events', []):
                events.append((str(e.get('title', ''))[:200], str(e.get('start', '')), str(e.get('end', '')), str(e.get('calendar', ''))))
            for r in data.get('reminders', []):
                rems.append((str(r.get('title', ''))[:200], quad_of(r.get('priority', '')), str(r.get('due', '')), str(r.get('list', ''))))
        except Exception as ex:
            return ('JSON no valido: %s' % ex, 400)
    else:
        for line in raw.splitlines():
            line = line.strip()
            if line.startswith('E|'):
                p = line.rsplit('|', 3)
                if len(p) == 4: events.append((p[0][2:][:200], p[1], p[2], p[3]))
            elif line.startswith('R|'):
                p = line.rsplit('|', 3)
                if len(p) == 4: rems.append((p[0][2:][:200], quad_of(p[1]), p[2], p[3]))
    with db() as c:
        c.execute('DELETE FROM events'); c.execute('DELETE FROM reminders')
        c.executemany('INSERT INTO events(title,start,end,cal) VALUES(?,?,?,?)', events)
        c.executemany('INSERT INTO reminders(title,quad,due,lista) VALUES(?,?,?,?)', rems)
        c.execute("INSERT OR REPLACE INTO meta(k,v) VALUES('last_sync',?)", (dt.datetime.now().isoformat(timespec='seconds'),))
    return 'OK eventos=%d recordatorios=%d' % (len(events), len(rems))

def load(*, for_wallpaper=False):
    today = dt.date.today()
    with db() as c:
        ev = c.execute('SELECT title,start,end FROM events').fetchall()
        rm = c.execute('SELECT title,quad,due FROM reminders').fetchall()
        ls = c.execute("SELECT v FROM meta WHERE k='last_sync'").fetchone()
    # Ajustes opcionales de la agenda (ocultar duplicados,
    # fechas y niveles). Si el fichero no existe, todo se ve como siempre.
    try: ov = json.load(open(os.path.join(BASE, 'organizer-overlay.json')))
    except Exception: ov = {}
    ov_hidden = set(ov.get('hidden_events', []))
    ov_dates = ov.get('event_dates', {})
    ov_quads = ov.get('reminder_quads', {})
    def ev_fp(t, s):
        return hashlib.sha1((str(t).strip() + '|' + str(s).strip()).encode()).hexdigest()[:16]
    hoy, fechas, por_dia = [], [], {}
    wallpaper_events = []
    for t, s, end in ev:
        fp = ev_fp(t, s)
        if fp in ov_hidden: continue
        d = parse_dt(ov_dates.get(fp, s))
        if d:
            if for_wallpaper:
                finish = parse_dt(end) if fp not in ov_dates else None
                wallpaper_events.append((d, finish, t))
            f = d.date()
            fechas.append(f)
            por_dia.setdefault(f, []).append((d, t))
            if f == today: hoy.append((d, t))
    hoy.sort()
    for v in por_dia.values(): v.sort()
    def clave(r):
        d = parse_dt(r[2])
        return (d is None, d or dt.datetime.max, r[0].lower())
    rm.sort(key=clave)
    if ov_quads:
        rm = [(t, ov_quads.get(t, ov_quads.get(str(t).strip(), q)), due) for t, q, due in rm]
        rm.sort(key=clave)
    if for_wallpaper:
        return wallpaper_events, rm
    rango = (min(fechas), max(fechas)) if fechas else None
    return hoy, rm, (ls[0] if ls else None), len(ev), rango, por_dia

@app.route('/')
def home():
    hoy, rm, last, nev, rango, por_dia = load()
    try: org = json.load(open(os.path.join(BASE, 'organizer-status.json')))
    except Exception: org = None
    today = dt.date.today()
    months = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
    def abrev(x):
        x = ' '.join(str(x).split())
        return x if len(x) <= 16 else x[:15] + '…'
    semanas = []
    for week in calendar.monthcalendar(today.year, today.month):
        fila = []
        for n in week:
            if n:
                f = dt.date(today.year, today.month, n)
                evs = por_dia.get(f, [])
                fila.append({'n': n, 'hoy': n == today.day, 'eventos': len(evs), 'titulo': abrev(evs[0][1]) if evs else ''})
            else:
                fila.append({'n': 0, 'hoy': False, 'eventos': 0, 'titulo': ''})
        semanas.append(fila)
    return render_template_string('''<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#10151e;color:white;font:17px system-ui;max-width:800px;margin:30px auto;padding:16px}section{background:#202938;padding:18px;border-radius:20px;margin:10px 0}a{color:#75afff}li{margin:4px 0}.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}.dia{background:#171e2a;border-radius:12px;min-height:58px;padding:7px}.num{font-weight:700}.hoy .num{background:#536a87;border-radius:999px;padding:2px 8px}.con .num{border-bottom:4px solid #e8bd75}.tit{display:block;color:#e8bd75;font-size:11px;line-height:1.15;margin-top:5px}.cab{color:#aab4c5;text-align:center}small{color:#aab4c5}</style><h1>VÉRTIGO DAY</h1><p>Última sincronización: <b>{{last or 'aún ninguna'}}</b></p><p>Eventos almacenados: <b>{{nev}}</b>{% if rango %} (del {{rango[0].strftime('%d/%m')}} al {{rango[1].strftime('%d/%m')}}){% endif %}</p><p><a href="/wallpaper.png">Ver fondo dinámico</a> · <a href="{{ url_for('styles') }}">Elegir estilo</a></p>{% if org %}<section><b>🧠 VÉRTIGO ORGANIZER</b>{% if org.pendientes %} · <b style="color:#ffd16b">{{org.pendientes}} propuesta(s) pendiente(s) de tu aprobación</b>{% endif %}<p>{{org.resumen}}</p><p><a href="{{org.panel_url}}">Abrir el panel del Organizer</a></p></section>{% endif %}<section><b>Calendario · {{mes}} {{anio}}</b><div class="cal">{% for s in cab %}<div class="cab">{{s}}</div>{% endfor %}{% for sem in semanas %}{% for d in sem %}<div class="dia{% if d.hoy %} hoy{% endif %}{% if d.eventos %} con{% endif %}">{% if d.n %}<span class="num">{{d.n}}</span>{% if d.titulo %}<span class="tit">{{d.titulo}}</span>{% endif %}{% endif %}</div>{% endfor %}{% endfor %}</div></section><section><b>Eventos de hoy ({{hoy|length}})</b><ul>{% for d,t in hoy %}<li>{{d.strftime('%H:%M')}} — {{t}}</li>{% endfor %}</ul></section>{% for n in names %}{% set p=loop.index0 %}<section><b style="color:{{colors[p]}}">{{n}}</b><ul>{% for t,q,due in rm if q==p %}<li>{{t}}{% if due %} <small>· vence {{due}}</small>{% endif %}</li>{% endfor %}</ul></section>{% endfor %}<p style="color:#aab4c5">Panel de consulta: los datos vienen de Calendario y Recordatorios de Apple vía el atajo. Aquí no se gestionan tareas.</p>''', names=names, colors=colors, hoy=hoy, rm=rm, last=last, nev=nev, rango=rango, semanas=semanas, mes=months[today.month - 1].capitalize(), anio=today.year, cab='L M X J V S D'.split(), org=org)

def current_theme():
    with db() as c:
        row = c.execute("SELECT v FROM meta WHERE k='wallpaper_theme'").fetchone()
    return row[0] if row and row[0] in THEMES else DEFAULT_THEME


@app.route('/estilos', methods=['GET', 'POST'])
def styles():
    active = current_theme()
    selected, error, status = active, None, 200
    if request.method == 'POST':
        selected = request.form.get('theme', '')
        try:
            expected = Path(TOKEN_FILE).read_bytes().strip()
        except OSError:
            expected = b''
        provided = request.form.get('token', '').encode('utf-8')
        if not expected or not compare_digest(provided, expected):
            error, status = 'La clave de sincronización no coincide.', 403
        elif selected not in THEMES:
            error, status = 'Selecciona uno de los estilos disponibles.', 400
        else:
            with db() as c:
                c.execute("INSERT OR REPLACE INTO meta(k,v) VALUES('wallpaper_theme',?)", (selected,))
            return redirect(url_for('styles', guardado=1), code=303)
    return render_template_string(
        STYLES_PAGE, themes=THEMES, active=active,
        selected=selected if selected in THEMES else active, error=error,
        saved=request.method == 'GET' and request.args.get('guardado') == '1',
    ), status


@app.route('/estilos/muestra/<theme>.jpg')
def style_sample(theme):
    if theme not in THEMES:
        abort(404)
    return send_file(io.BytesIO(demo_jpeg(theme)), mimetype='image/jpeg', max_age=3600)


@app.route('/wallpaper.png')
def wallpaper():
    selected = request.args.get('theme')
    theme = selected if selected in THEMES else current_theme()
    events, reminders = load(for_wallpaper=True)
    image = render_wallpaper(dt.date.today(), events, reminders, parse_dt, theme)
    buffer = io.BytesIO()
    image.save(buffer, 'PNG')
    buffer.seek(0)
    return send_file(buffer, mimetype='image/png', max_age=0)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8765)
