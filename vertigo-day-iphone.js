// VÉRTIGO DAY · Ámbar local for Scriptable
// Copyright (c) 2026 Purovertigo · MIT
// Shortcuts parameters: "fondo" for the real agenda, "demo" for fictitious data.

const months = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(' ');
const ink = '#fff2df';
const muted = '#c9bfaf';
const gold = '#e7b452';
const panel = '#171a22';

function dateOnly(date) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate());
}

function offsetDay(date, amount) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate() + amount);
}

function dayNumber(date) {
  return Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86400000;
}

function endDay(event) {
  const end = event.endDate;
  if (!end || end <= event.startDate) return dateOnly(event.startDate);
  const midnight = end.getTime() === dateOnly(end).getTime();
  return midnight ? offsetDay(end, -1) : dateOnly(end);
}

function demoAgenda() {
  const day = (number, hour = 0) => new Date(2027, 9, number, hour);
  return {
    today: day(12),
    events: [
      [12, 'Visita a Orión'], [12, 'Prueba de luz'], [13, 'Expo Violeta'],
      [15, 'Proyecto Faro'], [21, 'Ensayo lunar'], [28, 'Cierre piloto'],
    ].map(([date, title]) => ({ title, startDate: day(date, 17), endDate: day(date, 18) }))
      .concat({ title: 'Festival ficticio de Orión', startDate: day(16), endDate: day(19) }),
    reminders: [
      { title: 'Revisar maqueta', dueDate: day(12, 19) },
      { title: 'Probar luces', dueDate: day(14) },
      { title: 'Exportar demo', dueDate: day(18) },
      { title: 'Tarea ficticia sin fecha' },
    ],
  };
}

async function deviceAgenda() {
  const today = dateOnly(new Date());
  const end = offsetDay(today, 30);
  const events = await CalendarEvent.between(today, end);
  const reminders = await Reminder.allIncomplete();
  return { today, events: events.filter(event => event.startDate < end && endDay(event) >= today), reminders };
}

function groupItems(today, events, reminders) {
  const monthStart = new Date(today.getFullYear(), today.getMonth(), 1);
  const monthEnd = new Date(today.getFullYear(), today.getMonth() + 1, 0);
  const start = offsetDay(monthStart, -((monthStart.getDay() + 6) % 7));
  const weeks = Math.ceil((dayNumber(monthEnd) - dayNumber(start) + 1) / 7);
  const gridLast = offsetDay(start, weeks * 7 - 1);
  const items = new Map();
  const upcoming = events.slice().sort((a, b) => a.startDate - b.startDate);
  let undated = 0;

  function add(date, title, type) {
    if (date < start || date > gridLast) return;
    const key = dayNumber(date);
    if (!items.has(key)) items.set(key, []);
    items.get(key).push({ title, type });
  }
  for (const event of upcoming) {
    const first = dateOnly(event.startDate);
    const last = endDay(event);
    for (let date = first < start ? start : first; date <= last && date <= gridLast; date = offsetDay(date, 1)) {
      add(date, event.title, dayNumber(last) > dayNumber(first) ? 'span' : 'event');
    }
  }
  for (const reminder of reminders) {
    if (reminder.dueDate) add(dateOnly(reminder.dueDate), reminder.title, 'reminder');
    else undated++;
  }
  return { start, weeks, items, upcoming, undated };
}

function shorten(value, width, size) {
  const text = String(value || '').trim().replace(/\s+/g, ' ');
  const chars = Array.from(text);
  let used = 0;
  for (let index = 0; index < chars.length; index++) {
    const char = chars[index];
    const factor = /[MW@%]/.test(char) || char.codePointAt(0) > 1024 ? 1 :
      /[ilI .,'!:]/.test(char) ? 0.34 : 0.65;
    used += size * factor;
    if (used > width - size) return chars.slice(0, index).join('').trimEnd() + '…';
  }
  return text;
}

function renderAgenda(agenda, demo) {
  const { today, events, reminders } = agenda;
  const { start, weeks, items, upcoming, undated } = groupItems(today, events, reminders);
  const screen = Device.screenResolution();
  const width = Math.min(screen.width, screen.height);
  const height = Math.max(screen.width, screen.height);
  const scale = Math.min(width / 1206, height / 2622);
  const dx = (width - 1206 * scale) / 2;
  const dy = (height - 2622 * scale) / 2;
  const draw = new DrawContext();
  draw.size = new Size(width, height);
  draw.opaque = true;
  draw.respectScreenScale = false;
  const rect = (x, y, w, h) => new Rect(dx + x * scale, dy + y * scale, w * scale, h * scale);

  function pill(x, y, w, h, fill, radius = h / 2) {
    if (w <= 0 || h <= 0) return;
    const path = new Path();
    const corner = Math.min(radius, w / 2, h / 2) * scale;
    path.addRoundedRect(rect(x, y, w, h), corner, corner);
    draw.setFillColor(new Color(fill));
    draw.addPath(path);
    draw.fillPath();
  }

  function text(value, x, y, w, size, tint = ink, bold = false, align = 'left') {
    draw.setFont(bold ? Font.boldSystemFont(size * scale) : Font.regularSystemFont(size * scale));
    draw.setTextColor(new Color(tint));
    if (align === 'center') draw.setTextAlignedCenter();
    else if (align === 'right') draw.setTextAlignedRight();
    else draw.setTextAlignedLeft();
    draw.drawTextInRect(shorten(value, w, size), rect(x, y, w, size * 1.28));
  }

  function ring(cx, cy, radius, tint) {
    draw.setStrokeColor(new Color(tint));
    draw.setLineWidth(2.5 * scale);
    draw.strokeEllipse(rect(cx - radius, cy - radius, radius * 2, radius * 2));
  }

  function card(y, h) {
    pill(58, y, 1090, h, '#544332', 40);
    pill(60, y + 2, 1086, h - 4, panel, 39);
  }

  draw.setFillColor(new Color('#1a1511'));
  draw.fillRect(new Rect(0, 0, width, height));

  if (demo) {
    pill(378, 661, 450, 62, '#302721');
    text('AGENDA DE EJEMPLO', 378, 678, 450, 25, ink, true, 'center');
  }

  const year = today.getFullYear();
  const total = dayNumber(new Date(year + 1, 0, 1)) - dayNumber(new Date(year, 0, 1));
  const elapsed = dayNumber(today) - dayNumber(new Date(year, 0, 1)) + 1;
  const remaining = total - elapsed;
  card(805, 209);
  text(year, 96, 835, 300, 46, ink, true);
  text(Math.round(elapsed / total * 100) + '%', 858, 838, 251, 42, gold, true, 'right');
  pill(96, 910, 1013, 21, '#3c3438');
  pill(96, 910, 1013 * elapsed / total, 21, gold);
  text('Progreso del año', 96, 952, 480, 25, muted);
  text(remaining === 1 ? 'Queda 1 día' : 'Quedan ' + remaining + ' días', 620, 952, 489, 25, muted, false, 'right');

  const gridY = 1174;
  const rowHeight = 114;
  const lastRow = gridY + weeks * rowHeight;
  card(1043, lastRow + 68 - 1043);
  const month = months[today.getMonth()];
  text(month[0].toUpperCase() + month.slice(1), 96, 1076, 650, 54, ink, true);
  text('VÉRTIGO DAY', 790, 1092, 319, 26, gold, true, 'right');

  const gridX = 85;
  const colWidth = 148;
  const tags = { event: ['#413426', '#ffe4b1'], span: ['#413247', '#f1d6f1'], reminder: ['#284052', '#d0e7f8'] };
  for (const [column, weekday] of Array.from('LMXJVSD').entries()) {
    text(weekday, gridX + column * colWidth, 1143, colWidth, 21, muted, false, 'center');
  }
  for (let row = 0; row < weeks; row++) {
    const y = gridY + row * rowHeight;
    pill(gridX, y + 4, colWidth * 7, 1.6, '#51443a', 0);
    for (let column = 0; column < 7; column++) {
      const day = offsetDay(start, row * 7 + column);
      const key = dayNumber(day);
      const active = key === dayNumber(today);
      const x = gridX + column * colWidth;
      if (active) {
        ring(x + colWidth / 2, y + 27, 21, '#7b5c3a');
        ring(x + colWidth / 2, y + 27, 17, gold);
      }
      text(day.getDate(), x, y + 12, colWidth, 27, day.getMonth() === today.getMonth() ? ink : muted, active, 'center');

      const dayItems = items.get(key) || [];
      for (const [index, item] of dayItems.slice(0, 2).entries()) {
        const [fill, tint] = tags[item.type];
        const sy = y + 50 + index * 25;
        pill(x + 3, sy, colWidth - 6, 23, fill, 7);
        text(item.type === 'reminder' ? '○' : '·', x + 7, sy + 1, 15, 17, tint, true, 'center');
        text(item.title, x + 22, sy + 1, colWidth - 31, 17, tint);
      }
      if (dayItems.length > 2) text('+' + (dayItems.length - 2), x + 8, y + 99, colWidth - 16, 13, muted, false, 'right');
    }
  }

  text('● Eventos   ○ Recordatorios', 96, lastRow + 22, 700, 24, muted);
  if (undated) text(undated + ' sin fecha', 817, lastRow + 22, 292, 24, muted, false, 'right');

  const listY = lastRow + 88;
  card(listY, 258);
  text('Próximos eventos', 96, listY + 23, 1000, 34, ink, true);
  for (const [index, event] of upcoming.slice(0, 4).entries()) {
    const day = event.startDate < today ? today : event.startDate;
    const y = listY + 79 + index * 41;
    pill(97, y, 76, 33, gold);
    text(day.getDate(), 97, y + 3, 76, 22, panel, true, 'center');
    text(months[day.getMonth()].slice(0, 3), 191, y + 3, 69, 23, muted);
    text(event.title, 277, y + 1, 825, 28);
  }
  if (!upcoming.length) text('Sin eventos próximos', 96, listY + 85, 1000, 27, muted);
  return draw.getImage();
}

const mode = args.shortcutParameter;
const live = mode === 'fondo';
const image = renderAgenda(live ? await deviceAgenda() : demoAgenda(), !live);
if (live || mode === 'demo') {
  Script.setShortcutOutput(Data.fromPNG(image).toBase64String());
} else if (config.runsInApp) {
  await QuickLook.present(image);
}
