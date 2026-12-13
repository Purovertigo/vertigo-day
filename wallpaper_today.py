"""Agenda de un vistazo: fondos Noche cálida y Tinta azul."""
import calendar
import datetime as dt
from collections import defaultdict

from PIL import Image, ImageDraw, ImageOps

SIZE = (1206, 2622)
TOP, BOTTOM = 805, 2240
LEFT, RIGHT = 58, 1148
MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
DAYS = "lunes martes miércoles jueves viernes sábado domingo".split()
DAY_SHORT = ("L", "M", "X", "J", "V", "S", "D")
QUAD_NAMES = ("Importante y urgente", "Importante", "Urgente", "Algún día")

TODAY_COLORS = {
    "noche": dict(
        bg_top="#2e2723", bg_bottom="#0d0c0e", card="#1f1c1a", card_line="#3d3631", ink="#f4eee3",
        muted="#b9b0a3", faint="#a1978b", accent="#e7c391", accent_ink="#1f1c1a",
        event="#9fd8c0", span="#f0bfd2", quads=("#ff8a7f", "#82b4ff", "#ffd27a", "#a9b3c3"),
        now_fill="#2c3a33",
    ),
    "tinta": dict(
        bg_top="#16233a", bg_bottom="#070a12", card="#121a2a", card_line="#2a3954", ink="#eef2fa",
        muted="#a9b6cc", faint="#8d9cb3", accent="#9cc3ff", accent_ink="#0c1320",
        event="#8ee0c7", span="#f3b8d4", quads=("#ff8a7f", "#9cc3ff", "#ffd27a", "#b3bdcf"),
        now_fill="#1d2d45",
    ),
}


def _span_end(begin, finish):
    if not finish:
        return begin.date()
    last = finish - dt.timedelta(days=1) if finish.time() == dt.time.min and finish.date() > begin.date() else finish
    return max(begin.date(), last.date())


def render_today(today, events, reminders, parse_date, theme, font, fit, *, now=None):
    """events: [(inicio datetime, fin datetime|None, título)]; reminders: [(título, cuadrante 0-3, fecha texto)]."""
    T = TODAY_COLORS[theme]
    if now is None:
        now = dt.datetime.now()
        if now.date() != today:
            now = dt.datetime.combine(today, dt.time(12))
    image = ImageOps.colorize(Image.linear_gradient("L"), T["bg_top"], T["bg_bottom"]).resize(SIZE)
    draw = ImageDraw.Draw(image)

    def text(x, y, value, size, color=None, face="normal", anchor="lt"):
        draw.text((x, y), str(value), font=font(size, face), fill=color or T["ink"], anchor=anchor)

    def card(y0, y1):
        draw.rounded_rectangle((LEFT, y0, RIGHT, y1), radius=44, fill=T["card"], outline=T["card_line"], width=2)

    # ---------- datos ----------
    weeks = calendar.Calendar(0).monthdatescalendar(today.year, today.month)
    first_visible = weeks[0][0]
    last_visible = max(weeks[-1][-1], today + dt.timedelta(days=14))
    by_day = defaultdict(list)
    for begin, finish, title in sorted(events, key=lambda e: e[0]):
        last = min(_span_end(begin, finish), last_visible)
        all_day = begin.time() == dt.time.min and (finish is None or finish.time() == dt.time.min)
        d = max(begin.date(), first_visible)
        while d <= last:
            by_day[d].append((begin, finish, title, all_day or d != begin.date()))
            d += dt.timedelta(days=1)
    dated_rem = defaultdict(list)
    undated = []
    for title, quad, due in reminders:
        p = parse_date(due)
        if type(quad) is not int or not 0 <= quad < len(QUAD_NAMES):
            quad = len(QUAD_NAMES) - 1
        (dated_rem[p.date()] if p else undated).append((title, quad, p))

    # ---------- 1 · HOY ----------
    y = TOP
    todays = by_day.get(today, [])
    rows = min(4, len(todays)) if todays else 1
    h = 250 + rows * 60
    card(y, y + h)
    text(LEFT + 40, y + 38, DAYS[today.weekday()].capitalize(), 30, T["accent"], "bold")
    text(LEFT + 40, y + 78, f"{today.day} de {MONTHS[today.month - 1]}", 64, face="serif")
    # progreso del año
    total = 366 if calendar.isleap(today.year) else 365
    done = today.timetuple().tm_yday
    left_days = total - done
    text(RIGHT - 40, y + 44, f"{round(100 * done / total)}%", 40, T["accent"], "bold", "rt")
    text(RIGHT - 40, y + 96, "del año", 22, T["muted"], anchor="rt")
    bar_y = y + 176
    draw.rounded_rectangle((LEFT + 40, bar_y, RIGHT - 40, bar_y + 10), radius=5, fill=T["card_line"])
    draw.rounded_rectangle((LEFT + 40, bar_y, LEFT + 40 + int((RIGHT - LEFT - 80) * done / total), bar_y + 10), radius=5, fill=T["accent"])
    label = "Último día del año" if left_days == 0 else f"Queda {left_days} día" if left_days == 1 else f"Quedan {left_days} días"
    text(RIGHT - 40, bar_y + 24, label, 20, T["faint"], anchor="rt")
    ry = y + 226
    if not todays:
        text(LEFT + 40, ry + 12, "Día libre: no hay citas hoy.", 28, T["muted"])
    else:
        nxt = next((e for e in todays if not e[3] and e[0] > now), None)
        for begin, finish, title, all_day in todays[:4]:
            past = not all_day and (finish or begin + dt.timedelta(hours=1)) <= now
            current = not all_day and begin <= now < (finish or begin + dt.timedelta(hours=1))
            if current or (nxt and (begin, title) == (nxt[0], nxt[2])):
                draw.rounded_rectangle((LEFT + 24, ry - 6, RIGHT - 24, ry + 53), radius=20, fill=T["now_fill"])
            col = T["faint"] if past else T["ink"]
            when = "Todo el día" if all_day else begin.strftime("%H:%M")
            text(LEFT + 44, ry + 28, when, 26, T["faint"] if past else T["accent"], "bold", "lm")
            draw.rounded_rectangle((LEFT + 214, ry + 8, LEFT + 220, ry + 48), radius=3, fill=T["span"] if all_day else T["event"])
            tag = "Ahora" if current else "Siguiente" if nxt and (begin, title) == (nxt[0], nxt[2]) else ""
            tag_w = draw.textlength(tag, font=font(20, "bold")) + 30 if tag else 0
            text(LEFT + 240, ry + 28, fit(draw, title, font(30, "normal"), RIGHT - LEFT - 300 - tag_w), 30, col, anchor="lm")
            if tag:
                text(RIGHT - 44, ry + 28, tag, 20, T["accent"], "bold", "rm")
            ry += 60
        if len(todays) > 4:
            text(RIGHT - 44, ry - 2, f"+{len(todays) - 4} más", 20, T["muted"], anchor="rt")
    y += h + 26

    # ---------- 2 · MES + PENDIENTE ----------
    h2 = 475
    half = (LEFT + RIGHT) // 2
    # mes
    draw.rounded_rectangle((LEFT, y, half - 13, y + h2), radius=40, fill=T["card"], outline=T["card_line"], width=2)
    mx0 = LEFT + 28
    text(mx0, y + 30, MONTHS[today.month - 1].capitalize(), 34, face="serif")
    cw = (half - 13 - LEFT - 56) / 7
    for i, d in enumerate(DAY_SHORT):
        text(mx0 + cw * i + cw / 2, y + 96, d, 18, T["faint"], anchor="mt")
    rh = (h2 - 150) / len(weeks)
    for r, week in enumerate(weeks):
        for c, d in enumerate(week):
            cx, cy = mx0 + cw * c + cw / 2, y + 140 + r * rh + rh / 2 - 8
            busy = len(by_day.get(d, [])) + len(dated_rem.get(d, []))
            if d == today:
                draw.ellipse((cx - 23, cy - 23, cx + 23, cy + 23), fill=T["accent"])
            color = T["accent_ink"] if d == today else T["ink"] if d.month == today.month else T["faint"]
            if d < today and d.month == today.month:
                color = T["muted"]
            text(cx, cy, d.day, 22, color, "bold" if d == today else "normal", "mm")
            if busy and d.month == today.month:
                n = min(3, busy)
                for k in range(n):
                    dx = cx - (n - 1) * 6 + k * 12
                    off = 30 if d == today else 22
                    draw.ellipse((dx - 3.5, cy + off, dx + 3.5, cy + off + 7), fill=T["accent"] if d == today else T["event"] if by_day.get(d) else T["quads"][2])
    # pendiente
    px0, px1 = half + 13, RIGHT
    draw.rounded_rectangle((px0, y, px1, y + h2), radius=40, fill=T["card"], outline=T["card_line"], width=2)
    text(px0 + 28, y + 30, "Pendiente", 34, face="serif")
    pend = sorted(
        [(q, p or dt.datetime.max, t) for d0, lst in dated_rem.items() for t, q, p in lst] + [(q, dt.datetime.max, t) for t, q, p in undated],
        key=lambda x: (x[0], x[1]),
    )
    text(px1 - 28, y + 40, str(len(pend)), 26, T["muted"], "bold", "rt")
    py = y + 104
    if not pend:
        text(px0 + 28, py + 10, "Nada pendiente.", 24, T["muted"])
    for q, due, title in pend[:6]:
        draw.rounded_rectangle((px0 + 28, py + 4, px0 + 36, py + 50), radius=4, fill=T["quads"][q])
        text(px0 + 52, py + 2, fit(draw, title, font(25, "normal"), px1 - px0 - 90), 25)
        if due != dt.datetime.max:
            delta = (due.date() - today).days
            when = "vencido" if delta < 0 else "hoy" if delta == 0 else "mañana" if delta == 1 else f"{DAYS[due.weekday()][:3]} {due.day}"
            colr = T["quads"][0] if delta <= 0 else T["muted"]
        else:
            when, colr = QUAD_NAMES[q].lower(), T["faint"]
        text(px0 + 52, py + 36, when, 19, colr)
        py += 60
    if len(pend) > 6:
        text(px1 - 28, y + h2 - 40, f"+{len(pend) - 6} más", 19, T["muted"], anchor="rt")
    y += h2 + 26

    # ---------- 3 · PRÓXIMOS DÍAS ----------
    h3 = BOTTOM - y
    card(y, y + h3)
    text(LEFT + 40, y + 34, "Próximos días", 34, face="serif")
    text(RIGHT - 40, y + 44, "VÉRTIGO DAY", 20, T["accent"], "bold", "rt")
    ly = y + 104
    row_h = 74
    max_rows = int((h3 - 130) // row_h)
    d = today + dt.timedelta(days=1)
    shown = 0
    while shown < max_rows and (d - today).days <= 14:
        evs = by_day.get(d, [])
        rms = dated_rem.get(d, [])
        if evs or rms:
            rel = "Mañana" if (d - today).days == 1 else DAYS[d.weekday()][:3].capitalize()
            text(LEFT + 40, ly + 8, rel, 22, T["accent"] if (d - today).days == 1 else T["muted"], "bold")
            text(LEFT + 40, ly + 38, f"{d.day} {MONTHS[d.month - 1][:3]}", 20, T["faint"])
            first = evs[0] if evs else None
            if first:
                when = "" if first[3] else first[0].strftime("%H:%M") + "  "
                draw.rounded_rectangle((LEFT + 190, ly + 10, LEFT + 196, ly + 52), radius=3, fill=T["span"] if first[3] else T["event"])
                main = when + first[2]
            else:
                t, q, p = rms[0]
                draw.rounded_rectangle((LEFT + 190, ly + 10, LEFT + 196, ly + 52), radius=3, fill=T["quads"][q])
                main = "Recordar: " + t
            extra = len(evs) + len(rms) - 1
            ex_w = draw.textlength(f"+{extra}", font=font(22, "bold")) + 24 if extra > 0 else 0
            text(LEFT + 214, ly + 31, fit(draw, main, font(28, "normal"), RIGHT - LEFT - 270 - ex_w), 28, anchor="lm")
            if extra > 0:
                text(RIGHT - 40, ly + 31, f"+{extra}", 22, T["muted"], "bold", "rm")
            ly += row_h
            shown += 1
        d += dt.timedelta(days=1)
    if not shown:
        text(LEFT + 40, ly + 10, "Sin citas en las próximas dos semanas.", 26, T["muted"])
    stamp = now.strftime("Actualizado %d/%m %H:%M")
    text(RIGHT - 40, y + h3 - 34, stamp, 18, T["faint"], anchor="rb")
    return image
