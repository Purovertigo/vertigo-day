"""Generate the VÉRTIGO DAY lock screen from the server's agenda."""
import calendar
import datetime as dt
from collections import defaultdict
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont, ImageOps

SIZE = (1206, 2622)
MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
WEEKDAYS = ("L", "M", "X", "J", "V", "S", "D")
INK, MUTED, ACCENT = "#f4eee3", "#c4bcb0", "#dec09b"
EVENT = ("#29443e", "#c2e3d3")
SPAN = ("#4b3441", "#f3ccdb")
REMINDER = ("#4a3e2e", "#f0d7ae")
BOARD = "#252220"
LEFT, RIGHT = 58, 1148
GRID_X, CELL_W = 85, 148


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


def chip(draw, bounds, label, palette, reminder=False):
    x, y, right, bottom = bounds
    fill, text = palette
    draw.rounded_rectangle(bounds, radius=8, fill=fill)
    if reminder:
        draw.ellipse((x + 8, y + 9, x + 17, y + 18), outline=text, width=2)
    else:
        draw.rounded_rectangle((x + 7, y + 6, x + 11, bottom - 6), radius=2, fill=text)
    typeface = font(21, "normal")
    draw.text((x + 24, (y + bottom) / 2), fit(draw, label, typeface, right - x - 30),
              font=typeface, fill=text, anchor="lm")


def render_wallpaper(today, events, reminders, parse_date):
    image = ImageOps.colorize(Image.linear_gradient("L"), "#322925", "#100f11").resize(SIZE)
    draw = ImageDraw.Draw(image)

    def label(x, y, value, size, color=INK, face="normal", anchor="lt"):
        draw.text((x, y), str(value), font=font(size, face), fill=color, anchor=anchor)

    def card(top, bottom):
        draw.rounded_rectangle((LEFT, top, RIGHT, bottom), radius=42,
                               fill=BOARD, outline="#48413a", width=2)

    # Keep the clock and native widgets above the design, and the system buttons below it.
    card(805, 1084)
    label(97, 841, today.year, 46, face="serif")
    total_days = dt.date(today.year, 12, 31).timetuple().tm_yday
    elapsed = today.timetuple().tm_yday
    label(1109, 843, f"{100 * elapsed / total_days:.0f}%", 43, color=ACCENT, face="bold", anchor="rt")
    for month, month_name in enumerate(MONTHS, 1):
        x = 97 + (month - 1) * 85
        draw.rounded_rectangle((x, 908, x + 68, 968), radius=22, fill="#45403b")
        if month < today.month:
            draw.rounded_rectangle((x, 908, x + 68, 968), radius=22, fill="#aa9a89")
        elif month == today.month:
            draw.rounded_rectangle((x, 908, x + 68, 968), radius=22, outline=ACCENT, width=2)
            extent = round(60 * today.day / calendar.monthrange(today.year, month)[1])
            mask = Image.new("L", (69, 61))
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, 68, 60), radius=22, fill=255)
            image.paste(ACCENT, (x, 969 - extent, x + 69, 969), mask.crop((0, 61 - extent, 69, 61)))
        label(x + 34, 990, month_name[0].upper(), 20, color=ACCENT if month == today.month else MUTED, anchor="mt")
    label(97, 1037, "Progreso del año", 24, color=MUTED)
    remaining = total_days - elapsed
    label(1109, 1037, f"Queda {remaining} día" if remaining == 1 else f"Quedan {remaining} días",
          24, color=MUTED, anchor="rt")

    weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(today.year, today.month)
    start, end = weeks[0][0], weeks[-1][-1]
    items = defaultdict(list)
    spans = []
    for begin, finish, title in sorted(events, key=lambda event: event[0].isoformat()):
        first = begin.date()
        last = first
        if finish:
            # Calendar uses an exclusive midnight for all-day end dates.
            exclusive_day = finish - dt.timedelta(days=1) if finish.time() == dt.time.min else finish
            last = max(first, exclusive_day.date())
        if last == first:
            items[first].append((title, EVENT, False))
        elif first <= end and last >= start:
            spans.append((first, last, title))

    undated = 0
    for title, _, due in reminders:
        parsed = parse_date(due)
        if parsed:
            items[parsed.date()].append((title, REMINDER, True))
        else:
            undated += 1

    top = 1110
    grid_top = 1242
    week_height = 143
    last_row = grid_top + week_height * len(weeks)
    card(top, last_row + 88)
    label(97, 1147, MONTHS[today.month - 1].capitalize(), 54, face="serif")
    label(1109, 1158, "VÉRTIGO DAY", 24, color=ACCENT, face="bold", anchor="rt")
    for col, weekday in enumerate(WEEKDAYS):
        label(GRID_X + col * CELL_W + CELL_W // 2, 1220, weekday, 20, color=MUTED, anchor="mt")

    for row, week in enumerate(weeks):
        y = grid_top + row * week_height
        draw.line((86, y + 7, 1120, y + 7), fill="#49403a", width=1)
        occupied = [[False, False] for _ in week]
        hidden = [0] * len(week)
        for col, day in enumerate(week):
            center = GRID_X + col * CELL_W + CELL_W // 2
            if day == today:
                draw.rounded_rectangle((center - 24, y + 16, center + 24, y + 57), radius=19, fill=ACCENT)
            color = BOARD if day == today else INK if day.month == today.month else "#a0998e"
            label(center, y + 37, day.day, 28, color=color, face="bold" if day == today else "normal", anchor="mm")
        for first, last, title in spans:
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
            ypos = y + 64 + lane * 31
            chip(draw, (GRID_X + first_col * CELL_W + 3, ypos,
                        GRID_X + (last_col + 1) * CELL_W - 3, ypos + 27), title, SPAN)

        for col, day in enumerate(week):
            x = GRID_X + col * CELL_W
            queue = items[day]
            free = [lane for lane in range(2) if not occupied[col][lane]]
            for lane, (title, palette, is_reminder) in zip(free, queue):
                ypos = y + 64 + lane * 31
                chip(draw, (x + 3, ypos, x + CELL_W - 3, ypos + 27), title, palette, is_reminder)
            extra = max(0, len(queue) - len(free)) + hidden[col]
            if extra:
                label(x + CELL_W - 8, y + 128, f"+{extra}", 16, color=MUTED, anchor="rt")

    footer = last_row + 40
    draw.rounded_rectangle((99, footer + 2, 111, footer + 18), radius=3, fill=EVENT[1])
    label(123, footer, "Eventos", 23, color=MUTED)
    draw.ellipse((271, footer + 3, 286, footer + 18), outline=REMINDER[1], width=2)
    label(298, footer, "Recordatorios", 23, color=MUTED)
    if undated:
        label(1106, footer, f"{undated} sin fecha", 23, color=MUTED, anchor="rt")
    return image
