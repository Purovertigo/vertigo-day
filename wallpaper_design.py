"""Generate VÉRTIGO DAY lock screens from the server's agenda."""
import calendar
import datetime as dt
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

from wallpaper_today import TODAY_COLORS, render_today

SIZE = (1206, 2622)
MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
WEEKDAYS = ("L", "M", "X", "J", "V", "S", "D")
LEFT, RIGHT = 58, 1148
GRID_X, CELL_W = 85, 148
DEFAULT_THEME = "editorial"

THEMES = {
    "editorial": ("Editorial", "Carbón, arena y calendario mensual."),
    "agenda": ("Agenda", "Alto contraste y un bloque con los próximos eventos."),
    "cristal": ("Cristal Costa", "Fotografía costera y tarjetas translúcidas."),
    "marfil": ("Marfil", "Papel cálido, tipografía editorial y acentos cobre."),
    "ambar": ("Ámbar", "Fondo oscuro, brillo dorado y próximas citas."),
    "noche": ("Noche cálida", "Hoy, calendario y pendientes con acentos cálidos."),
    "tinta": ("Tinta azul", "Hoy, calendario y pendientes en azul profundo."),
}

# Backdrop top and bottom, card, border, ink, muted text, accent and progress track.
COLORS = {
    "editorial": ("#322925", "#100f11", "#252220", "#48413a", "#f4eee3", "#c4bcb0", "#dec09b", "#45403b"),
    "agenda": ("#19202d", "#0a1019", "#141d2a", "#354760", "#f2f6fc", "#bbc8d9", "#eac576", "#303f52"),
    "cristal": ("#1b2b3c", "#22282b", "#181e28", "#78899b", "#f9f5ef", "#dddce0", "#dbe6ef", "#4b5360"),
    "marfil": ("#322a25", "#b9a182", "#f3eadc", "#dbc8af", "#33241d", "#685548", "#925233", "#ded0bd"),
    "ambar": ("#1a1511", "#1a1511", "#141820", "#4d4235", "#faf1e3", "#c5bdaf", "#e7b452", "#373138"),
}
EVENT = ("#29443e", "#c2e3d3")
SPAN = ("#4b3441", "#f3ccdb")
REMINDER = ("#4a3e2e", "#f0d7ae")
DAY_COLORS = {
    "marfil": (("#dce8df", "#264338"), ("#eadce6", "#543746"), ("#eddec9", "#624423")),
    "ambar": (("#413426", "#ffe4b1"), ("#413247", "#f1d6f1"), ("#284052", "#d0e7f8")),
}

PHOTO = Path(__file__).with_name("cristal-costa.jpg")


@lru_cache(maxsize=24)
def font(size, face):
    path = "/usr/share/fonts/truetype/dejavu"
    files = {"normal": "DejaVuSans.ttf", "bold": "DejaVuSans-Bold.ttf", "serif": "DejaVuSerif.ttf"}
    try:
        return ImageFont.truetype(f"{path}/{files[face]}", size)
    except OSError:
        return ImageFont.load_default(size=size)


def fit(draw, label, typeface, width):
    label = " ".join(str(label).split())
    if draw.textlength(label, font=typeface) <= width:
        return label
    while label and draw.textlength(label + "…", font=typeface) > width:
        label = label[:-1]
    return label.rstrip() + "…"


def chip(draw, bounds, label, palette, reminder=False, size=21):
    x, y, right, bottom = bounds
    fill, text = palette
    draw.rounded_rectangle(bounds, radius=8, fill=fill)
    if reminder:
        draw.ellipse((x + 8, y + 8, x + 17, y + 17), outline=text, width=2)
    else:
        draw.rounded_rectangle((x + 7, y + 5, x + 11, bottom - 5), radius=2, fill=text)
    typeface = font(size, "normal")
    draw.text((x + 24, (y + bottom) / 2), fit(draw, label, typeface, right - x - 30),
              font=typeface, fill=text, anchor="lm")


def bar_sheen(image, x, y, width, height):
    """Keep the reflection inside the completed segment at any progress value."""
    reflection = Image.new("RGBA", (width + 1, height + 1))
    brush = ImageDraw.Draw(reflection)
    center = round(width * 0.70)
    for offset, span, opacity in ((0, 62, 150), (72, 24, 84)):
        edge = center + offset
        brush.polygon(
            ((edge, 0), (edge + span, 0), (edge + span - height, height), (edge - height, height)),
            fill=(255, 242, 195, opacity),
        )
    clip = Image.new("L", reflection.size)
    ImageDraw.Draw(clip).rounded_rectangle((0, 0, width, height), radius=min(width // 2, height // 2), fill=255)
    image.paste(reflection.convert("RGB"), (x, y), ImageChops.multiply(clip, reflection.getchannel("A")))


@lru_cache(maxsize=1)
def coast_photo():
    try:
        with Image.open(PHOTO) as source:
            image = ImageOps.fit(source.convert("RGB"), SIZE, Image.Resampling.LANCZOS)
    except OSError:
        return None
    shade = ImageOps.colorize(Image.linear_gradient("L"), "#465063", "#0b111c").resize(SIZE)
    return Image.blend(image, shade, 0.30)


def group_items(events, reminders, parse_date, grid_start, grid_end, palettes):
    event_palette, span_palette, reminder_palette = palettes
    items = defaultdict(list)
    spans = []
    ordered_events = sorted(events, key=lambda event: event[0].isoformat())
    for begin, finish, title in ordered_events:
        first = begin.date()
        last = first
        if finish:
            # Calendar uses an exclusive midnight for all-day end dates.
            exclusive_day = finish - dt.timedelta(days=1) if finish.time() == dt.time.min else finish
            last = max(first, exclusive_day.date())
        if last == first:
            items[first].append((title, event_palette, False))
        elif first <= grid_end and last >= grid_start:
            spans.append((first, last, title, span_palette))

    undated = 0
    for title, _, due in reminders:
        parsed = parse_date(due)
        if parsed:
            items[parsed.date()].append((title, reminder_palette, True))
        else:
            undated += 1
    return items, spans, undated, ordered_events


def render_wallpaper(today, events, reminders, parse_date, theme=DEFAULT_THEME):
    if theme in TODAY_COLORS:
        return render_today(today, events, reminders, parse_date, theme, font, fit)
    theme = theme if theme in THEMES else DEFAULT_THEME
    top_color, bottom_color, board, border, ink, muted, accent, track = COLORS[theme]
    gold = theme == "ambar"
    photo = coast_photo() if theme == "cristal" else None
    backdrop = ImageOps.colorize(Image.linear_gradient("L"), top_color, bottom_color).resize(SIZE)
    image = photo.copy() if photo is not None else backdrop
    draw = ImageDraw.Draw(image)

    def label(x, y, value, size, color=ink, face="normal", anchor="lt"):
        draw.text((x, y), str(value), font=font(size, face), fill=color, anchor=anchor)

    def card(top, bottom):
        if photo is not None:
            box = (LEFT, top, RIGHT + 1, bottom + 1)
            crop = photo.crop(box)
            frosted = Image.blend(crop, crop.filter(ImageFilter.GaussianBlur(14)), 0.65)
            glass = Image.blend(frosted, Image.new("RGB", crop.size, board), 0.71)
            mask = Image.new("L", crop.size)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, crop.width - 1, crop.height - 1),
                                                   radius=42, fill=255)
            image.paste(glass, box, mask)
            draw.rounded_rectangle((LEFT, top, RIGHT, bottom), radius=42, outline=border, width=2)
        else:
            draw.rounded_rectangle((LEFT, top, RIGHT, bottom), radius=42,
                                   fill=board, outline=border, width=2)

    total = dt.date(today.year, 12, 31).timetuple().tm_yday
    elapsed = today.timetuple().tm_yday
    remaining = total - elapsed
    remaining_label = "Queda 1 día" if remaining == 1 else f"Quedan {remaining} días"

    def progress(top, segmented):
        card(top, top + (279 if segmented else 218))
        label(97, top + 36, today.year, 46, face="serif")
        label(1109, top + 38, f"{100 * elapsed / total:.0f}%", 43, color=accent, face="bold", anchor="rt")
        if segmented:
            for month, month_name in enumerate(MONTHS, 1):
                x = 97 + (month - 1) * 85
                bounds = (x, top + 103, x + 68, top + 163)
                draw.rounded_rectangle(bounds, radius=22, fill=track)
                if month < today.month:
                    draw.rounded_rectangle(bounds, radius=22, fill="#aa9a89" if theme == "editorial" else accent)
                elif month == today.month:
                    draw.rounded_rectangle(bounds, radius=22, outline=accent, width=2)
                    extent = round(60 * today.day / calendar.monthrange(today.year, month)[1])
                    if extent:
                        mask = Image.new("L", (69, 61))
                        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 68, 60), radius=22, fill=255)
                        image.paste(accent, (x, top + 164 - extent, x + 69, top + 164),
                                    mask.crop((0, 61 - extent, 69, 61)))
                label(x + 34, top + 185, month_name[0].upper(), 20,
                      color=accent if month == today.month else muted, anchor="mt")
        else:
            draw.rounded_rectangle((97, top + 105, 1109, top + 127), radius=11, fill=track)
            width = max(1, round(1012 * elapsed / total))
            draw.rounded_rectangle((97, top + 105, 97 + width, top + 127),
                                   radius=min(11, width // 2), fill=accent)
            if gold:
                bar_sheen(image, 97, top + 105, width, 22)
        footer_y = top + (232 if segmented else 157)
        label(97, footer_y, "Progreso del año", 24, color=muted)
        label(1109, footer_y, remaining_label, 24, color=muted, anchor="rt")

    weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(today.year, today.month)
    palettes = DAY_COLORS.get(theme, (EVENT, SPAN, REMINDER))
    items, spans, undated, ordered_events = group_items(
        events, reminders, parse_date, weeks[0][0], weeks[-1][-1], palettes
    )

    # Keep both ends clear for the native iPhone clock, widgets and buttons.
    compact = theme in ("agenda", "ambar")
    if theme == "cristal":
        top, week_height = 805, 136
    else:
        progress(805, segmented=not compact)
        top, week_height = (1045, 116) if compact else (1110, 143)
        if gold:
            week_height = 115
    grid_top = top + 132
    last_row = grid_top + week_height * len(weeks)
    card(top, last_row + 76)
    label(97, top + 37, MONTHS[today.month - 1].capitalize(), 54, face="serif")
    label(1109, top + 48, "VÉRTIGO DAY", 24, color=accent, face="bold", anchor="rt")
    for col, weekday in enumerate(WEEKDAYS):
        label(GRID_X + col * CELL_W + CELL_W // 2, top + 110, weekday, 20, color=muted, anchor="mt")

    chip_start, lane_step, chip_height = (49, 26, 24) if compact else (64, 31, 27)
    if gold:
        chip_start = 52
    for row, week in enumerate(weeks):
        y = grid_top + row * week_height
        draw.line((86, y + 7, 1120, y + 7), fill=border, width=1)
        occupied = [[False, False] for _ in week]
        hidden = [0] * len(week)
        for col, day in enumerate(week):
            center = GRID_X + col * CELL_W + CELL_W // 2
            mid = y + (29 if compact else 37)
            color = ink if day.month == today.month else muted
            if day == today:
                if gold:
                    for radius, tone, stroke in ((21, "#58452d", 3), (19, "#9d743c", 2), (17, accent, 2)):
                        draw.ellipse((center - radius, mid - radius, center + radius, mid + radius),
                                     outline=tone, width=stroke)
                else:
                    draw.rounded_rectangle((center - 24, mid - 18, center + 24, mid + 18),
                                           radius=18, fill=accent)
                    color = "#fff7ed" if theme == "marfil" else board
            label(center, mid, day.day, 28, color=color,
                  face="bold" if day == today else "normal", anchor="mm")
        for first, last, title, palette in spans:
            left, right = max(first, week[0]), min(last, week[-1])
            if left > right:
                continue
            first_col, last_col = (left - week[0]).days, (right - week[0]).days
            columns = range(first_col, last_col + 1)
            lane = next((i for i in range(2) if all(not occupied[c][i] for c in columns)), None)
            if lane is None:
                for c in columns:
                    hidden[c] += 1
                continue
            for c in columns:
                occupied[c][lane] = True
            ypos = y + chip_start + lane * lane_step
            chip(draw, (GRID_X + first_col * CELL_W + 3, ypos,
                        GRID_X + (last_col + 1) * CELL_W - 3, ypos + chip_height), title, palette)

        for col, day in enumerate(week):
            x = GRID_X + col * CELL_W
            queue = items[day]
            free = [lane for lane in range(2) if not occupied[col][lane]]
            for lane, (title, palette, is_reminder) in zip(free, queue):
                ypos = y + chip_start + lane * lane_step
                chip(draw, (x + 3, ypos, x + CELL_W - 3, ypos + chip_height), title, palette, is_reminder)
            extra = max(0, len(queue) - len(free)) + hidden[col]
            if extra:
                label(x + CELL_W - 8, y + week_height - 13, f"+{extra}", 16, color=muted, anchor="rt")

    footer = last_row + 32
    draw.rounded_rectangle((99, footer + 2, 111, footer + 18), radius=3, fill=palettes[0][1])
    label(123, footer, "Eventos", 23, color=muted)
    draw.ellipse((271, footer + 3, 286, footer + 18), outline=palettes[2][1], width=2)
    label(298, footer, "Recordatorios", 23, color=muted)
    if undated:
        label(1106, footer, f"{undated} sin fecha", 23, color=muted, anchor="rt")

    if theme == "cristal":
        progress(last_row + 100, segmented=False)
    if compact:
        list_top = last_row + 100
        card(list_top, list_top + 254)
        label(97, list_top + 28, "Próximos eventos", 33, face="bold")
        limit = 4 if gold else 3
        upcoming = [(date, title) for date, _, title in ordered_events if date.date() >= today][:limit]
        for index, (date, title) in enumerate(upcoming):
            if gold:
                mid = list_top + 98 + index * 44
                draw.ellipse((98, mid - 17, 132, mid + 17), fill=accent)
                label(115, mid, date.day, 22, color=board, face="bold", anchor="mm")
                label(149, mid, MONTHS[date.month - 1][:3], 22, color=muted, anchor="lm")
                label(230, mid, fit(draw, title, font(28, "normal"), 870), 28, anchor="lm")
            else:
                y = list_top + 95 + index * 46
                label(97, y, date.strftime("%d/%m"), 25, color=accent, face="bold")
                label(247, y, fit(draw, title, font(28, "normal"), 854), 28)
        if not upcoming:
            label(97, list_top + 103, "Sin eventos próximos", 27, color=muted)

    return image
