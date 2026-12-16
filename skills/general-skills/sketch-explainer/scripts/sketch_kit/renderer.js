/* Sketch Explainer vector renderer.
 * Runs in a browser page. Turns a scene spec (JSON) into a hand-drawn SVG:
 * watercolor washes, rough.js ink lines, hand-lettered text, lucide icons.
 * Every string in the spec is rendered exactly, so the output never misspells.
 * Same spec + same seed = same picture, which keeps approved baselines stable.
 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';

  // Watercolor families. wash = pale fill, edge = pooled pigment, ink = text accent.
  const FAMILIES = {
    orange: { wash: '#F7E2C2', edge: '#E5A45B', ink: '#9A5B17' },
    blue:   { wash: '#DCE6F2', edge: '#7EA6D6', ink: '#2F5D8C' },
    green:  { wash: '#E1E9D8', edge: '#92AF7F', ink: '#46663A' },
    yellow: { wash: '#F8E9B8', edge: '#D8B85C', ink: '#7D6418' },
    purple: { wash: '#E8E1F0', edge: '#A894C9', ink: '#5C4A86' },
    rose:   { wash: '#F5DEDB', edge: '#D99590', ink: '#9A3F38' },
    gray:   { wash: '#ECEAE6', edge: '#B4AFA6', ink: '#55524C' },
  };
  const PAPERS = { cream: '#FBF7EE', white: '#FFFFFF', warm: '#FAF3E6' };
  const INK = '#2B2B2B';
  const FONT = 'Kalam, "Comic Neue", cursive';

  let svg, rc, defs, icons, diag, fam, measureCtx;

  // ---------- small helpers ----------
  function hash(s) { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return Math.abs(h) % 2147483647 || 1; }
  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) if (attrs[k] !== undefined && attrs[k] !== null) e.setAttribute(k, attrs[k]);
    (parent || svg).appendChild(e); return e;
  }
  function F(name) { return fam[name] || fam.gray; }
  function ink(opts) { return Object.assign({ stroke: INK, strokeWidth: 1.6, roughness: 1.0, bowing: 0.8 }, opts || {}); }

  function measure(text, size, weight) {
    measureCtx.font = `${weight || 400} ${size}px Kalam`;
    return measureCtx.measureText(text).width;
  }
  function wrap(text, size, weight, width) {
    const out = [];
    for (const para of String(text).split('\n')) {
      const words = para.split(/\s+/).filter(Boolean); let line = '';
      for (const w of words) {
        const t = line ? line + ' ' + w : w;
        if (measure(t, size, weight) <= width || !line) line = t; else { out.push(line); line = w; }
      }
      out.push(line);
    }
    return out;
  }
  // Fit text in a box by shrinking. Returns {lines,size,height}.
  function fit(text, size, weight, width, maxH, minSize, lh) {
    lh = lh || 1.25; minSize = minSize || 13;
    let s = size, lines;
    for (; s >= minSize; s -= 1) {
      lines = wrap(text, s, weight, width);
      if (!maxH || lines.length * s * lh <= maxH) break;
    }
    if (s < minSize) { s = minSize; lines = wrap(text, s, weight, width); }
    const height = lines.length * s * lh;
    if (maxH && height > maxH + 1) diag.warnings.push(`Text overflows its box: "${String(text).slice(0, 60)}"`);
    if (s < size) diag.notes.push(`Shrunk "${String(text).slice(0, 40)}" from ${size}px to ${s}px to fit`);
    return { lines, size: s, height, lh };
  }
  function text(str, x, y, o) {
    o = o || {};
    if (str === undefined || str === null || str === '') return 0;
    const size = o.size || 18, weight = o.weight || 400, lh = o.lh || 1.25;
    const f = o.width ? fit(str, size, weight, o.width, o.maxH, o.minSize, lh) : { lines: String(str).split('\n'), size, height: size * lh, lh };
    if (o.dry) return f.lines.length * f.size * lh;
    const anchor = o.anchor || 'start';
    f.lines.forEach((ln, i) => {
      const t = el('text', { x, y: y + f.size * 0.85 + i * f.size * lh, 'font-family': FONT, 'font-size': f.size, 'font-weight': weight, fill: o.fill || INK, 'text-anchor': anchor, 'font-style': o.italic ? 'italic' : null, opacity: o.opacity }, o.parent);
      t.textContent = ln;
    });
    diag.text.push(String(str));
    return f.lines.length * f.size * lh;
  }

  // ---------- drawing primitives ----------
  function wash(x, y, w, h, famName, o) {
    o = o || {};
    const g = el('g', { opacity: o.opacity ?? 1 });
    const c = F(famName), r = o.radius ?? 18;
    el('rect', { x, y, width: w, height: h, rx: r, fill: c.wash, filter: 'url(#wc)' }, g);
    el('rect', { x: x + 3, y: y + 3, width: w - 6, height: h - 6, rx: r, fill: 'none', stroke: c.edge, 'stroke-width': o.edgeWidth || 7, opacity: 0.38, filter: 'url(#edge)' }, g);
    return g;
  }
  function box(x, y, w, h, o) {
    o = o || {};
    const g = el('g');
    if (o.family) el('rect', { x: x + 2, y: y + 2, width: w - 4, height: h - 4, rx: 8, fill: F(o.family).wash, opacity: o.fillOpacity ?? 0.9, filter: 'url(#wc)' }, g);
    else if (o.fill) el('rect', { x, y, width: w, height: h, rx: 8, fill: o.fill }, g);
    g.appendChild(rc.rectangle(x, y, w, h, ink({ seed: hash(o.seed || x + ':' + y), strokeWidth: o.strokeWidth || 1.5, stroke: o.stroke || INK, roughness: 0.9 })));
    return g;
  }
  function circle(cx, cy, d, o) {
    o = o || {};
    const g = el('g');
    if (o.family) el('circle', { cx, cy, r: d / 2 - 2, fill: F(o.family).wash, filter: 'url(#wc)' }, g);
    g.appendChild(rc.circle(cx, cy, d, ink({ seed: hash('c' + cx + cy), strokeWidth: o.strokeWidth || 1.6 })));
    return g;
  }
  function numberBadge(n, cx, cy, d, famName) {
    circle(cx, cy, d, { family: famName });
    text(String(n), cx, cy - d * 0.36, { size: Math.round(d * 0.55), weight: 700, anchor: 'middle' });
  }
  function arrow(pts, o) {
    o = o || {};
    const seed = hash('a' + JSON.stringify(pts));
    const stroke = o.family ? F(o.family).edge : INK;
    const opts = ink({ seed, strokeWidth: o.width || 2.2, stroke, roughness: 0.8 });
    if (o.curve && pts.length > 2) svg.appendChild(rc.curve(pts, opts)); else svg.appendChild(rc.linearPath(pts, opts));
    const [x1, y1] = pts[pts.length - 2], [x2, y2] = pts[pts.length - 1];
    const a = Math.atan2(y2 - y1, x2 - x1), L = o.head || 14;
    const h1 = [x2 - L * Math.cos(a - 0.45), y2 - L * Math.sin(a - 0.45)];
    const h2 = [x2 - L * Math.cos(a + 0.45), y2 - L * Math.sin(a + 0.45)];
    svg.appendChild(rc.linearPath([h1, [x2, y2], h2], opts));
    if (o.label) {
      const mx = (pts[0][0] + pts[1][0]) / 2, my = (pts[0][1] + pts[1][1]) / 2;
      text(o.label, mx + (o.labelDx || 0), my + (o.labelDy ?? -30), { size: o.labelSize || 19, anchor: 'middle', fill: '#3A3A3A', italic: true, weight: 700 });
    }
  }
  function icon(name, x, y, s, o) {
    o = o || {};
    const ALIAS = { phone: 'smartphone', mobile: 'smartphone', app: 'smartphone', magnifier: 'search', inspect: 'scan-search', money: 'dollar-sign', refund: 'wallet', robot: 'bot', agent: 'bot', person: 'user', people: 'users', team: 'users', document: 'file-text', doc: 'file-text', email: 'mail', chat: 'message-circle', warning: 'triangle-alert', alert: 'triangle-alert', question: 'circle-help', ok: 'circle-check', check: 'circle-check', warehouse: 'factory', money_bag: 'wallet', rules: 'list-checks', checklist: 'list-checks', ai: 'sparkles', idea: 'lightbulb', time: 'clock', chart: 'chart-bar', storage: 'database', db: 'database', review: 'eye' };
    if (!icons[name] && ALIAS[name]) { diag.notes.push(`Icon "${name}" drawn as "${ALIAS[name]}"`); name = ALIAS[name]; }
    const shapes = icons[name];
    if (!shapes) { diag.warnings.push(`Unknown icon "${name}" (see icons.json for the list)`); return; }
    if (o.family && s >= 48) el('circle', { cx: x + s / 2, cy: y + s / 2, r: s * 0.66, fill: F(o.family).edge, opacity: 0.18, filter: 'url(#wc)' });
    const k = s / 24, g = el('g', { transform: `translate(${x},${y}) scale(${k})` });
    const px = s >= 48 ? 2.6 : 1.9; // on-screen stroke width
    const opts = ink({ seed: hash(name + x + y), strokeWidth: (o.stroke || px) / k, roughness: s >= 48 ? 0.6 : 0.45, bowing: 0.5, disableMultiStroke: s >= 48, stroke: o.color || INK });
    for (const [tag, a] of shapes) {
      const n = (v) => parseFloat(v || 0);
      let node;
      if (tag === 'path') node = rc.path(a.d, opts);
      else if (tag === 'circle') node = rc.circle(n(a.cx), n(a.cy), n(a.r) * 2, opts);
      else if (tag === 'ellipse') node = rc.ellipse(n(a.cx), n(a.cy), n(a.rx) * 2, n(a.ry) * 2, opts);
      else if (tag === 'line') node = rc.line(n(a.x1), n(a.y1), n(a.x2), n(a.y2), opts);
      else if (tag === 'rect') {
        const rx = n(a.rx), X = n(a.x), Y = n(a.y), W = n(a.width), H = n(a.height);
        node = rx > 0 ? rc.path(`M${X + rx},${Y} h${W - 2 * rx} a${rx},${rx} 0 0 1 ${rx},${rx} v${H - 2 * rx} a${rx},${rx} 0 0 1 -${rx},${rx} h-${W - 2 * rx} a${rx},${rx} 0 0 1 -${rx},-${rx} v-${H - 2 * rx} a${rx},${rx} 0 0 1 ${rx},-${rx} z`, opts) : rc.rectangle(X, Y, W, H, opts);
      } else if (tag === 'polyline' || tag === 'polygon') {
        const p = a.points.trim().split(/[\s,]+/).map(Number), pts = [];
        for (let i = 0; i < p.length; i += 2) pts.push([p[i], p[i + 1]]);
        node = tag === 'polygon' ? rc.polygon(pts, opts) : rc.linearPath(pts, opts);
      }
      if (node) g.appendChild(node);
    }
    diag.icons.push(name);
  }
  function underline(x, y, w) {
    svg.appendChild(rc.line(x, y, x + w, y + 2, ink({ seed: hash('u' + x + y), strokeWidth: 2, roughness: 1.4 })));
  }

  // ---------- shared page furniture ----------
  function header(spec, W) {
    let y = 26;
    if (spec.title) {
      const h = text(spec.title, W / 2, y, { size: spec.titleSize || 50, weight: 700, anchor: 'middle', width: W - 260, maxH: 130, minSize: 32 });
      const tw = Math.min(W - 260, measure(spec.title, spec.titleSize || 50, 700));
      underline(W / 2 - tw / 2, y + h + 2, tw); y += h + 12;
    }
    if (spec.subtitle) y += text(spec.subtitle, W / 2, y, { size: 25, anchor: 'middle', width: W - 200, fill: '#3A3A3A' }) + 10;
    return y + 8;
  }
  function rail(stages, x, y, w) {
    const n = stages.length, gap = 8, cw = (w - gap * (n - 1)) / n, h = 62;
    stages.forEach((s, i) => {
      const cx = x + i * (cw + gap), tip = 22;
      const pts = [[cx, y], [cx + cw - tip, y], [cx + cw, y + h / 2], [cx + cw - tip, y + h], [cx, y + h], ...(i ? [[cx + tip, y + h / 2]] : [])];
      el('polygon', { points: pts.map((p) => p.join(',')).join(' '), fill: F(s.family).wash, filter: 'url(#wc)' });
      svg.appendChild(rc.polygon(pts, ink({ seed: hash('r' + i), strokeWidth: 1.2, stroke: F(s.family).edge, roughness: 0.8 })));
      numberBadge(i + 1, cx + (i ? tip : 0) + 30, y + h / 2, 34, s.family);
      text(s.rail || s.heading, cx + (i ? tip : 0) + 56, y + (s.railSub ? 6 : 15), { size: 26, weight: 700, width: cw - 90, maxH: 34, minSize: 16 });
      if (s.railSub) text(s.railSub, cx + (i ? tip : 0) + 56, y + 36, { size: 15, width: cw - 90, maxH: 20, minSize: 11, fill: '#444' });
    });
    return y + h + 18;
  }
  function footer(spec, W, H) {
    if (!spec.footer) return H;
    const lines = Array.isArray(spec.footer) ? spec.footer : [spec.footer];
    let y = H - 24 - lines.length * 30;
    lines.forEach((ln, i) => { text(ln, W / 2, y, { size: i === 0 ? 30 : 20, weight: i === 0 ? 700 : 400, anchor: 'middle', width: W - 200, fill: i === 0 ? '#1F3A5F' : '#2F4A6B' }); y += i === 0 ? 38 : 26; });
    return H - 30 - lines.length * 32;
  }
  function legend(spec, x, y) {
    if (!spec.legend) return;
    let cx = x;
    for (const [f, label] of Object.entries(spec.legend)) {
      el('rect', { x: cx, y, width: 28, height: 18, rx: 4, fill: F(f).wash, filter: 'url(#wc)' });
      svg.appendChild(rc.rectangle(cx, y, 28, 18, ink({ seed: hash('lg' + f), strokeWidth: 1, stroke: F(f).edge })));
      text(label, cx + 36, y - 2, { size: 16 }); cx += 52 + measure(label, 16, 400);
    }
  }

  // ---------- panel content ----------
  function panelItems(items, x, y, w, maxY, famName, dry) {
    const iconS = 26;
    for (const it of items || []) {
      if (!dry && y > maxY - 20) { diag.warnings.push(`Panel too full, dropped item: "${(it.text || it).toString().slice(0, 40)}"`); break; }
      const t = typeof it === 'string' ? { text: it } : it;
      if (!dry) { if (t.icon) icon(t.icon, x, y, iconS, { family: t.family || famName }); else el('circle', { cx: x + 8, cy: y + 13, r: 3.2, fill: INK }); }
      const tx = x + (t.icon ? iconS + 12 : 20);
      const h = text(t.text, tx, y + (t.icon ? 2 : 0), { dry, size: t.size || 19, width: w - (tx - x), maxH: 80, fill: t.muted ? '#8A8680' : INK, weight: t.bold ? 700 : 400 });
      y += Math.max(h, t.icon ? iconS + 4 : 0) + 10;
    }
    return y;
  }
  // Height a panel needs for its content at width w (used for auto-height canvases).
  function panelNeed(s, w) {
    const narrow = w < 380;
    let hh = 14 + text(s.heading, 0, 0, { dry: true, size: 30, weight: 700, width: w - 90, maxH: 80, minSize: 20 });
    if (s.sub) hh += text(s.sub, 0, 0, { dry: true, size: 19, width: w - 90, maxH: 50 }) + 6;
    hh = Math.max(hh + 14, 80) + (s.input ? 46 : 0);
    const iconSpace = s.icon ? (narrow ? 96 : 150) : 0;
    const items = panelItems(s.items, 0, 0, narrow ? w - 50 : w - iconSpace - 60, 1e9, s.family, true);
    const body = narrow ? iconSpace + items + (s.icon ? 16 : 0) : Math.max(items, iconSpace);
    return hh + body + (s.note ? 60 : 0) + (s.aside ? 62 : 0) + 24;
  }
  function panel(s, i, x, y, w, h) {
    const muted = s.emphasis === 'optional' || s.emphasis === 'inactive';
    wash(x, y, w, h, s.family, { opacity: muted ? 0.55 : 1 });
    numberBadge(s.number ?? i + 1, x + 34, y + 36, 42, s.family);
    let cy = y + 14;
    cy += text(s.heading, x + 66, cy, { size: 30, weight: 700, width: w - 90, maxH: 80, minSize: 20 });
    if (s.sub) cy += text(s.sub, x + 66, cy + 2, { size: 19, width: w - 90, maxH: 50, fill: '#3C3C3C' }) + 4;
    cy = Math.max(cy + 14, y + 80);
    if (s.input) { const bw = Math.min(w - 120, measure(s.input, 17, 400) + 30); box(x + (w - bw) / 2, cy, bw, 32, { family: s.family, seed: 'in' + i }); text(s.input, x + w / 2, cy + 4, { size: 17, anchor: 'middle' }); cy += 46; }
    let bottomNote = s.note ? 48 : 0;
    if (s.aside) { // optional side branch: dashed callout at the panel's foot, visibly secondary
      const a = typeof s.aside === 'string' ? { text: s.aside } : s.aside;
      const ah = 46, ay = y + h - bottomNote - ah - 12, ax = x + 24, aw = w - 48;
      el('rect', { x: ax, y: ay, width: aw, height: ah, rx: 10, fill: F(a.family || 'gray').wash, opacity: 0.9 });
      svg.appendChild(rc.rectangle(ax, ay, aw, ah, ink({ seed: hash('aside' + i), strokeWidth: 1.3, stroke: '#8A8680', strokeLineDash: [7, 6], roughness: 0.7 })));
      if (a.icon) icon(a.icon, ax + 12, ay + 10, 26);
      text(a.text, ax + (a.icon ? 48 : 14), ay + 9, { size: 17, width: aw - (a.icon ? 60 : 28), maxH: 30, minSize: 13, italic: true, fill: '#55524C' });
      bottomNote += ah + 16;
    }
    if (w < 380) { // narrow column: icon on top, items underneath at full width
      const iconS = s.icon ? 80 : 0;
      const need = (s.icon ? iconS + 16 : 0) + panelItems(s.items, 0, 0, w - 50, 1e9, s.family, true);
      const avail = y + h - bottomNote - 10 - cy;
      if (need < avail) cy += (avail - need) / 2.2;
      if (s.icon) { icon(s.icon, x + (w - iconS) / 2, cy, iconS, { family: s.family }); cy += iconS + 16; }
      panelItems(s.items, x + 24, cy, w - 50, y + h - bottomNote - 10, s.family);
      if (s.note) text(s.note, x + w / 2, y + h - bottomNote, { size: 17, anchor: 'middle', width: w - 40, maxH: 44, italic: true, fill: '#3A3A3A' });
      return;
    }
    let iconSpace = s.icon ? Math.min(150, h * 0.42) : 0;
    const colW = s.icon ? w - iconSpace - 60 : w - 60;
    // centre the icon + item block in the space between heading and note
    const avail = y + h - bottomNote - 10 - cy;
    const need = Math.max(panelItems(s.items, x + 30 + iconSpace, 0, colW, 1e9, s.family, true), s.icon ? iconSpace : 0);
    if (need < avail) cy += (avail - need) / 2.2;
    if (s.icon) icon(s.icon, x + 26, cy + Math.max(0, (need - iconSpace) / 2) + 6, iconSpace - 34, { family: s.family });
    panelItems(s.items, x + 30 + iconSpace, cy, colW, y + h - bottomNote - 10, s.family);
    if (s.note) text(s.note, x + w / 2, y + h - bottomNote, { size: 17, anchor: 'middle', width: w - 60, maxH: 44, italic: true, fill: '#3A3A3A' });
  }

  // ---------- layouts ----------
  const LAYOUTS = {
    'stage-matrix'(spec, top, bottom, W) {
      const st = spec.stages || [], n = st.length;
      const cols = spec.layout.cols || (n <= 2 ? n : n <= 4 ? 2 : 3), rows = Math.ceil(n / cols);
      if (spec.layout.rail !== false) top = rail(st, 40, top, W - 80);
      const gx = 44, gy = 30, w = (W - 80 - gx * (cols - 1)) / cols;
      let h = (bottom - top - gy * (rows - 1)) / rows;
      if (spec._auto) h = Math.max(...st.map((s) => panelNeed(s, w)));
      diag.bottom = top + rows * h + (rows - 1) * gy;
      const lastRow = rows - 1, rem = n - lastRow * cols; // centre a short last row
      const pos = st.map((s, i) => { const r = Math.floor(i / cols), c = i % cols; const off = r === lastRow ? ((cols - rem) * (w + gx)) / 2 : 0; return [40 + off + c * (w + gx), top + r * (h + gy)]; });
      st.forEach((s, i) => panel(s, i, pos[i][0], pos[i][1], w, h));
      if (spec.layout.connectors !== false) for (let i = 0; i < n - 1; i++) {
        const [x1, y1] = pos[i], [x2, y2] = pos[i + 1];
        if (y1 === y2) arrow([[x1 + w + 4, y1 + h / 2], [x2 - 4, y2 + h / 2]], { head: 12 });
        else arrow([[x1 + w / 2, y1 + h + 3], [x1 + w / 2, y1 + h + gy / 2], [x2 + w / 2, y1 + h + gy / 2], [x2 + w / 2, y2 - 3]], { head: 10, width: 1.8 });
      }
    },
    steps(spec, top, bottom, W) {
      const st = spec.stages || [], n = st.length, vertical = spec.layout.direction === 'vertical';
      if (spec.layout.rail) top = rail(st, 40, top, W - 80);
      if (!vertical) {
        const g = 50, w = (W - 80 - g * (n - 1)) / n;
        const h = spec._auto ? Math.max(...st.map((s) => panelNeed(s, w))) : bottom - top; diag.bottom = top + h;
        st.forEach((s, i) => { const x = 40 + i * (w + g); panel(Object.assign({ icon: s.icon }, s), i, x, top, w, h); if (i < n - 1) arrow([[x + w + 6, top + h / 2], [x + w + g - 6, top + h / 2]], { head: 12 }); });
      } else {
        const g = 26, w = W - 160;
        const h = spec._auto ? Math.max(...st.map((s) => panelNeed(s, w))) : (bottom - top - g * (n - 1)) / n; diag.bottom = top + n * h + (n - 1) * g;
        st.forEach((s, i) => { const y = top + i * (h + g); panel(s, i, 80, y, w, h); if (i < n - 1) arrow([[W / 2, y + h + 2], [W / 2, y + h + g - 2]], { head: 9 }); });
      }
    },
    stack(spec, top, bottom, W) {
      const L = spec.layers || spec.stages || [], n = L.length, g = 16;
      const left = spec.layout.bracket ? 190 : 40, w = W - left - 40;
      const h = spec._auto ? 150 : (bottom - top - g * (n - 1)) / n; diag.bottom = top + n * h + (n - 1) * g; bottom = diag.bottom;
      L.forEach((l, i) => {
        const y = top + i * (h + g);
        wash(left, y, w, h, l.family, { radius: 12 });
        text(l.heading, left + 24, y + 12, { size: 28, weight: 700, width: 260, maxH: h * 0.5 });
        if (l.sub) text(l.sub, left + 24, y + h - 52, { size: 16, width: 260, maxH: 44, italic: true, fill: '#3C3C3C' });
        const chips = l.items || [], cw = Math.min(230, (w - 330 - 18 * chips.length) / Math.max(1, chips.length));
        chips.forEach((c, j) => {
          const t = typeof c === 'string' ? { text: c } : c, cx = left + 310 + j * (cw + 18), ch = Math.min(h - 28, 78);
          box(cx, y + (h - ch) / 2, cw, ch, { fill: '#FFFFFF', seed: 'chip' + i + j });
          if (t.icon) icon(t.icon, cx + 12, y + h / 2 - 14, 28);
          text(t.text, cx + (t.icon ? 50 : 12), y + (h - ch) / 2 + 10, { size: 18, width: cw - (t.icon ? 60 : 24), maxH: ch - 16 });
        });
      });
      if (spec.layout.bracket) {
        const [topLabel, bottomLabel] = spec.layout.bracket;
        arrow([[160, bottom - 10], [160, top + 10]], { head: 12 });
        text(topLabel, 20, top + 4, { size: 19, width: 125, italic: true, weight: 700 });
        text(bottomLabel, 20, bottom - 52, { size: 19, width: 125, italic: true, weight: 700 });
      }
    },
    grid(spec, top, bottom, W) {
      const C = spec.cards || spec.stages || [], n = C.length;
      const cols = spec.layout.cols || Math.min(4, Math.ceil(Math.sqrt(n * 1.6))), rows = Math.ceil(n / cols), g = 28;
      const w = (W - 80 - g * (cols - 1)) / cols;
      const cardNeed = (c) => (c.sub ? 136 : 90) + panelItems(c.items, 0, 0, w - 48, 1e9, c.family, true) + 20;
      const h = spec._auto ? Math.max(...C.map(cardNeed)) : (bottom - top - g * (rows - 1)) / rows;
      diag.bottom = top + rows * h + (rows - 1) * g;
      C.forEach((c, i) => {
        const x = 40 + (i % cols) * (w + g), y = top + Math.floor(i / cols) * (h + g);
        wash(x, y, w, h, c.family, { radius: 14 });
        if (c.icon) icon(c.icon, x + 22, y + 20, 40, { family: c.family });
        text(c.heading, x + (c.icon ? 78 : 22), y + 22, { size: 26, weight: 700, width: w - (c.icon ? 100 : 44), maxH: 70, minSize: 18 });
        if (c.sub) text(c.sub, x + 22, y + 86, { size: 17, width: w - 44, maxH: 46, fill: '#3C3C3C', italic: true });
        panelItems(c.items, x + 24, y + (c.sub ? 136 : 90), w - 48, y + h - 8, c.family);
      });
    },
    wheel(spec, top, bottom, W) {
      const S = spec.spokes || spec.stages || [], n = S.length;
      const cx = W / 2, cy = (top + bottom) / 2, Ry = (bottom - top) / 2 - 80, Rx = Math.max(Ry, W / 3.3); diag.bottom = bottom;
      const hub = spec.hub || {}, hd = Math.min(240, Ry * 0.75);
      S.forEach((s, i) => {
        const a = -Math.PI / 2 + (i * 2 * Math.PI) / n, px = cx + Rx * Math.cos(a), py = cy + Ry * Math.sin(a);
        if (!s.sub && s.items) s.sub = s.items.map((t) => (typeof t === 'string' ? t : t.text)).join('; ');
        const bw = Math.min(330, W / (n > 6 ? 4.6 : 4)), bh = 150;
        const t = Math.min((bw / 2 + 6) / Math.abs(Math.cos(a) || 1e-6), (bh / 2 + 6) / Math.abs(Math.sin(a) || 1e-6));
        svg.appendChild(rc.line(cx + (hd / 2 + 4) * Math.cos(a), cy + (hd / 2 + 4) * Math.sin(a), px - t * Math.cos(a), py - t * Math.sin(a), ink({ seed: hash('sp' + i), strokeWidth: 1.8 })));
        wash(px - bw / 2, py - bh / 2, bw, bh, s.family, { radius: 40 });
        if (s.icon) icon(s.icon, px - bw / 2 + 18, py - bh / 2 + 18, 34, { family: s.family });
        text(s.heading, px - bw / 2 + (s.icon ? 64 : 20), py - bh / 2 + 18, { size: 24, weight: 700, width: bw - (s.icon ? 84 : 40), maxH: 64, minSize: 16 });
        if (s.sub) text(s.sub, px - bw / 2 + 20, py - bh / 2 + 78, { size: 17, width: bw - 40, maxH: 62, fill: '#3C3C3C' });
      });
      circle(cx, cy, hd, { family: hub.family || 'orange', strokeWidth: 2.2 });
      if (hub.icon) icon(hub.icon, cx - 22, cy - hd * 0.36, 44);
      text(hub.heading || spec.title, cx, cy - (hub.icon ? 0 : 20), { size: 30, weight: 700, anchor: 'middle', width: hd - 40, maxH: hd * 0.45, minSize: 18 });
    },
    free(spec) {
      for (const e of spec.elements || []) {
        if (e.type === 'wash') wash(e.x, e.y, e.w, e.h, e.family, e);
        else if (e.type === 'box') { box(e.x, e.y, e.w, e.h, e); if (e.text) text(e.text, e.x + e.w / 2, e.y + 10, { size: e.size || 20, anchor: 'middle', width: e.w - 20, maxH: e.h - 16, weight: e.weight }); }
        else if (e.type === 'diamond') { const pts = [[e.x + e.w / 2, e.y], [e.x + e.w, e.y + e.h / 2], [e.x + e.w / 2, e.y + e.h], [e.x, e.y + e.h / 2]]; el('polygon', { points: pts.map((p) => p.join(',')).join(' '), fill: F(e.family || 'yellow').wash, filter: 'url(#wc)' }); svg.appendChild(rc.polygon(pts, ink({ seed: hash('d' + e.x + e.y) }))); text(e.text, e.x + e.w / 2, e.y + e.h / 2 - 22, { size: e.size || 19, anchor: 'middle', width: e.w * 0.6, maxH: e.h * 0.5 }); }
        else if (e.type === 'circle') { circle(e.x, e.y, e.d, e); if (e.text) text(e.text, e.x, e.y - 14, { size: e.size || 20, anchor: 'middle', width: e.d - 30, maxH: e.d * 0.6, weight: e.weight }); }
        else if (e.type === 'text') text(e.text, e.x, e.y, e);
        else if (e.type === 'arrow') arrow(e.points, e);
        else if (e.type === 'icon') icon(e.name, e.x, e.y, e.size || 40, e);
        else if (e.type === 'number') numberBadge(e.n, e.x, e.y, e.d || 40, e.family);
        else diag.warnings.push(`Unknown element type "${e.type}"`);
      }
    },
  };

  window.renderScene = function (spec, iconData, logos) {
    icons = iconData; diag = { warnings: [], notes: [], text: [], icons: [] };
    fam = Object.assign({}, FAMILIES, spec.families || {});
    const W = spec.width || 1600, H = spec.height || 1000;
    diag.bottom = 0;
    measureCtx = document.createElement('canvas').getContext('2d');
    const root = document.getElementById('root'); root.innerHTML = '';
    svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('xmlns', NS); svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    root.appendChild(svg);
    rc = rough.svg(svg, { options: { seed: hash(spec.seed || spec.title || 'sketch') } });
    defs = el('defs');
    defs.innerHTML = `
      <filter id="wc" x="-4%" y="-4%" width="108%" height="108%">
        <feTurbulence type="fractalNoise" baseFrequency="0.011" numOctaves="3" seed="4" result="n"/>
        <feDisplacementMap in="SourceGraphic" in2="n" scale="12" xChannelSelector="R" yChannelSelector="G" result="d"/>
        <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="9" result="g"/>
        <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.55 1.18" result="ga"/>
        <feComposite in="d" in2="ga" operator="in"/>
      </filter>
      <filter id="edge" x="-4%" y="-4%" width="108%" height="108%">
        <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="2" result="n"/>
        <feDisplacementMap in="SourceGraphic" in2="n" scale="10" xChannelSelector="R" yChannelSelector="G" result="d"/>
        <feGaussianBlur in="d" stdDeviation="2.2"/>
      </filter>
      <filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="5"/>
        <feColorMatrix type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.32  0 0 0 0 0.28  0 0 0 0.07 0"/></filter>`;
    el('rect', { width: W, height: H, fill: PAPERS[spec.paper] || spec.paper || PAPERS.cream });
    if (spec.paper !== 'white') el('rect', { width: W, height: H, filter: 'url(#paper)' });

    const top = header(spec, W);
    let bottom = footer(spec, W, H);
    if (spec.legend) { legend(spec, 40, bottom - 30); bottom -= 40; }
    const layout = spec.layout = Object.assign({ type: 'stage-matrix' }, spec.layout || {});
    const fn = LAYOUTS[layout.type];
    if (!fn) diag.warnings.push(`Unknown layout "${layout.type}". Use one of: ${Object.keys(LAYOUTS).join(', ')}`);
    else fn(spec, top, bottom - 10, W);

    for (const lg of logos || []) {
      const h = lg.height || 56, w = h * (lg.aspect || 1);
      const pos = { 'top-right': [W - w - 28, 22], 'top-left': [28, 22], 'bottom-right': [W - w - 28, H - h - 22], 'bottom-left': [28, H - h - 22] }[lg.corner || 'top-right'] || [lg.x, lg.y];
      el('image', { href: lg.dataUri, x: lg.x ?? pos[0], y: lg.y ?? pos[1], width: w, height: h, preserveAspectRatio: 'xMidYMid meet' });
    }
    return { svg: svg.outerHTML, contentBottom: diag.bottom, headerTop: top, footerSpace: H - bottom, warnings: diag.warnings, notes: diag.notes, text: diag.text, icons: diag.icons };
  };
  window.SKETCH_ICON_NAMES = () => Object.keys(icons || {});
})();
