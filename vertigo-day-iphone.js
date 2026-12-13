// VÉRTIGO DAY · Fondos locales para Scriptable
// Copyright (c) 2026 Purovertigo · MIT
// En Atajos: "fondo" o "demo", con un estilo opcional (ambar, noche, tinta).

const months = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(' ');
const weekdays = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
const themes = {
  ambar: { label: 'Ámbar', ink: '#fff2df', muted: '#c9bfaf', accent: '#e7b452', panel: '#171a22' },
  noche: {
    label: 'Noche cálida', top: '#2e2723', bottom: '#0d0c0e', panel: '#1f1c1a', line: '#3d3631',
    ink: '#f4eee3', muted: '#b9b0a3', accent: '#e7c391', dark: '#1f1c1a',
    event: '#9fd8c0', reminder: '#ffd27a', highlight: '#2c3a33',
  },
  tinta: {
    label: 'Tinta azul', top: '#16233a', bottom: '#070a12', panel: '#121a2a', line: '#2a3954',
    ink: '#eef2fa', muted: '#a9b6cc', accent: '#9cc3ff', dark: '#0c1320',
    event: '#8ee0c7', reminder: '#ffd27a', highlight: '#1d2d45',
  },
};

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
    now: new Date(2027, 9, 12, 16, 30),
    events: [
      [12, 'Visita a Orión', 16], [12, 'Prueba de luz'], [13, 'Expo Violeta'],
      [15, 'Proyecto Faro'], [21, 'Ensayo lunar'], [28, 'Cierre piloto'],
    ].map(([date, title, hour = 17]) => ({ title, startDate: day(date, hour), endDate: day(date, hour + 1) }))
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
  const now = new Date();
  const today = dateOnly(now);
  const end = offsetDay(today, 30);
  const events = await CalendarEvent.between(today, end);
  const reminders = await Reminder.allIncomplete();
  return { today, now, events: events.filter(event => event.startDate < end && endDay(event) >= today), reminders };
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

function renderAgenda(agenda, demo, style) {
  const theme = themes[style];
  const { ink, muted, accent: gold, panel } = theme;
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

  if (style !== 'ambar') {
    drawToday(agenda, { start, weeks, items, upcoming }, theme, demo, { draw, rect, pill, text });
    return draw.getImage();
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

function drawToday(agenda, grouped, theme, demo, { draw, rect, pill, text }) {
  const { today, now, reminders } = agenda;
  const { start, weeks, items, upcoming } = grouped;
  const { ink, muted, accent, panel, line, dark, event, reminder, highlight } = theme;
  const capitalize = value => value[0].toUpperCase() + value.slice(1);
  const isoTime = date => [date.getHours(), date.getMinutes()].map(part => String(part).padStart(2, '0')).join(':');
  const shortDate = date => date.getDate() + ' ' + months[date.getMonth()].slice(0, 3);

  // DrawContext uses pixels; use a vertical gradient across the reference canvas.
  const top = theme.top.slice(1).match(/../g).map(channel => parseInt(channel, 16));
  const bottom = theme.bottom.slice(1).match(/../g).map(channel => parseInt(channel, 16));
  draw.setFillColor(new Color(theme.bottom));
  draw.fillRect(new Rect(0, 0, draw.size.width, draw.size.height));
  for (let band = 0; band < 120; band++) {
    const color = top.map((value, i) => Math.round(value + (bottom[i] - value) * band / 119));
    const fill = '#' + color.map(value => value.toString(16).padStart(2, '0')).join('');
    draw.setFillColor(new Color(fill));
    const y = band * 2622 / 120;
    draw.fillRect(rect(0, y, 1206, Math.min(2622 / 120 + 1, 2622 - y)));
  }

  function card(x, y, width, height) {
    pill(x, y, width, height, line, 42);
    pill(x + 2, y + 2, width - 4, height - 4, panel, 40);
  }

  if (demo) {
    pill(378, 661, 450, 62, panel);
    text('AGENDA DE EJEMPLO', 378, 678, 450, 25, ink, true, 'center');
  }

  const todayKey = dayNumber(today);
  const year = today.getFullYear();
  const firstDay = dayNumber(new Date(year, 0, 1));
  const total = dayNumber(new Date(year + 1, 0, 1)) - firstDay;
  const elapsed = todayKey - firstDay + 1;
  const remaining = total - elapsed;
  const todays = upcoming.filter(item => item.startDate < offsetDay(today, 1) && endDay(item) >= today);
  const isAllDay = item => item.isAllDay || item.startDate < today;
  const isCurrent = item => !isAllDay(item) && item.startDate <= now && now < item.endDate;
  const next = todays.find(item => !isAllDay(item) && item.startDate > now);
  const featured = todays.filter(item => isCurrent(item) || item === next);
  const visible = featured.concat(todays.filter(item => !featured.includes(item)))
    .slice(0, 4).sort((a, b) => a.startDate - b.startDate);

  const topY = 805;
  const todayHeight = 282 + Math.max(1, visible.length) * 55;
  card(58, topY, 1090, todayHeight);
  text(capitalize(weekdays[today.getDay()]), 98, topY + 36, 720, 30, accent, true);
  text(today.getDate() + ' de ' + months[today.getMonth()], 98, topY + 85, 800, 60, ink, true);
  text(Math.round(elapsed / total * 100) + '%', 902, topY + 43, 206, 39, accent, true, 'right');
  text('del año', 902, topY + 99, 206, 23, muted, false, 'right');
  pill(98, topY + 175, 1010, 12, line);
  pill(98, topY + 175, 1010 * elapsed / total, 12, accent);
  const daysLeft = remaining === 1 ? 'Queda 1 día' : 'Quedan ' + remaining + ' días';
  text(daysLeft, 690, topY + 201, 418, 22, muted, false, 'right');

  if (!visible.length) text('Sin citas hoy', 98, topY + 254, 1010, 30, muted);
  for (const [index, item] of visible.entries()) {
    const y = topY + 244 + index * 55;
    const allDay = isAllDay(item);
    const status = isCurrent(item) ? 'Ahora' : item === next ? 'Siguiente' : '';
    if (status) pill(82, y, 1042, 51, highlight, 16);
    const timeLabel = allDay ? 'Todo el día' : isoTime(item.startDate);
    text(timeLabel, 98, y + 11, 177, 24, accent, true);
    pill(285, y + 10, 5, 29, event);
    text(item.title, 309, y + 8, status ? 635 : 794, 29, ink);
    if (status) text(status, 956, y + 12, 152, 22, accent, true, 'right');
  }
  if (todays.length > visible.length) {
    text('+' + (todays.length - visible.length) + ' más', 903, topY + todayHeight - 38, 205, 20, muted, false, 'right');
  }

  const midY = topY + todayHeight + 24;
  card(58, midY, 533, 440);
  card(615, midY, 533, 440);
  text(capitalize(months[today.getMonth()]), 87, midY + 28, 475, 36, ink, true);
  for (const [col, name] of Array.from('LMXJVSD').entries()) {
    text(name, 86 + col * 68, midY + 90, 68, 20, muted, false, 'center');
  }
  const rowHeight = Math.min(53, 302 / weeks);
  for (let i = 0; i < weeks * 7; i++) {
    const day = offsetDay(start, i);
    const key = dayNumber(day);
    const x = 86 + (i % 7) * 68;
    const y = midY + 122 + Math.floor(i / 7) * rowHeight;
    if (key === todayKey) pill(x + 15, y - 2, 38, 38, accent);
    const color = key === todayKey ? dark : day.getMonth() === today.getMonth() ? ink : muted;
    text(day.getDate(), x, y + 3, 68, 23, color, key === todayKey, 'center');
    const dayItems = items.get(key) || [];
    if (!dayItems.length || day.getMonth() !== today.getMonth()) continue;
    const marks = dayItems.slice(0, 3);
    marks.forEach((item, index) => {
      pill(x + 31 - (marks.length - 1) * 5 + index * 10, y + 38, 6, 6, item.type === 'reminder' ? reminder : event);
    });
  }

  text('Pendiente', 645, midY + 28, 333, 36, ink, true);
  text(reminders.length, 1000, midY + 35, 118, 26, muted, true, 'right');
  const ordered = reminders.slice().sort((a, b) => (a.dueDate || Infinity) - (b.dueDate || Infinity));
  if (!ordered.length) text('Nada pendiente', 645, midY + 104, 473, 26, muted);
  for (const [index, task] of ordered.slice(0, 5).entries()) {
    const y = midY + 102 + index * 57;
    const delta = task.dueDate ? dayNumber(task.dueDate) - todayKey : Infinity;
    const due = delta < 0 ? 'Vencido' : delta === 0 ? 'Hoy' : delta === 1 ? 'Mañana'
      : task.dueDate ? shortDate(task.dueDate) : 'Sin fecha';
    pill(645, y + 5, 5, 42, reminder);
    text(task.title, 666, y, 452, 25, ink);
    text(due, 666, y + 30, 452, 19, delta <= 0 ? reminder : muted);
  }
  if (ordered.length > 5) text('+' + (ordered.length - 5) + ' más', 948, midY + 397, 170, 20, muted, false, 'right');

  const listY = midY + 464;
  const listHeight = 2240 - listY;
  card(58, listY, 1090, listHeight);
  text('Próximos días', 98, listY + 28, 720, 36, ink, true);
  text('VÉRTIGO DAY', 868, listY + 38, 240, 21, accent, true, 'right');
  let shown = 0;
  const maxRows = Math.floor((listHeight - 144) / 66);
  for (let offset = 1; offset <= 14 && shown < maxRows; offset++) {
    const date = offsetDay(today, offset);
    const dayEvents = upcoming.filter(item => item.startDate < offsetDay(date, 1) && endDay(item) >= date);
    const dayTasks = ordered.filter(task => task.dueDate && dayNumber(task.dueDate) === dayNumber(date));
    if (!dayEvents.length && !dayTasks.length) continue;
    const y = listY + 88 + shown * 66;
    const first = dayEvents[0];
    const timed = first && !first.isAllDay && first.startDate >= date;
    const title = first ? (timed ? isoTime(first.startDate) + '  ' : '') + first.title : 'Recordar · ' + dayTasks[0].title;
    const extra = dayEvents.length + dayTasks.length - 1;
    text(offset === 1 ? 'Mañana' : capitalize(weekdays[date.getDay()].slice(0, 3)), 98, y + 1, 140, 21, accent, true);
    text(shortDate(date), 98, y + 28, 140, 20, muted);
    pill(254, y + 7, 5, 39, first ? event : reminder);
    text(title, 278, y + 9, extra ? 716 : 827, 28, ink);
    if (extra) text('+' + extra, 1003, y + 13, 105, 22, muted, true, 'right');
    shown++;
  }
  if (!shown) text('Sin citas ni recordatorios en las próximas dos semanas', 98, listY + 108, 1010, 25, muted);
  text('Actualizado ' + shortDate(now) + ' · ' + isoTime(now), 775, 2198, 333, 18, muted, false, 'right');
}

const parameter = typeof args.shortcutParameter === 'string' ? args.shortcutParameter.trim().toLowerCase() : '';
const [mode, requested = 'ambar'] = parameter.split(/\s+/);
const normalized = requested === 'ámbar' ? 'ambar' : requested;
if (mode === 'fondo' || mode === 'demo') {
  if (!Object.prototype.hasOwnProperty.call(themes, normalized)) {
    throw new Error('Elige uno de estos fondos: ambar, noche o tinta.');
  }
  const live = mode === 'fondo';
  const image = renderAgenda(live ? await deviceAgenda() : demoAgenda(), !live, normalized);
  Script.setShortcutOutput(Data.fromPNG(image).toBase64String());
} else if (config.runsInApp) {
  const picker = new Alert();
  picker.title = 'Elige un fondo';
  picker.message = 'La vista previa usa una agenda de ejemplo.';
  const styles = Object.keys(themes);
  styles.forEach(style => picker.addAction(themes[style].label));
  picker.addCancelAction('Cancelar');
  const index = await picker.presentSheet();
  if (index >= 0) await QuickLook.present(renderAgenda(demoAgenda(), true, styles[index]));
}
