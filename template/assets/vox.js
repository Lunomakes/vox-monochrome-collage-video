window.VOX = (() => {
  const els = (target) => gsap.utils.toArray(target);

  // Motion: fn(tl, target, at, opts). Each only adds tweens to the given timeline.
  function rackFocus(tl, target, at, { dur = 0.42 } = {}) {
    return tl.fromTo(target, { opacity: 0, scale: 1.1, filter: "blur(12px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: dur, ease: "power3.out" }, at);
  }

  function sweepBadge(tl, target, at) {
    for (const badge of els(target)) {
      tl.fromTo(badge.querySelector(".badge-bg"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out" }, at);
      tl.fromTo(badge.querySelector(".badge-text"), { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.36, ease: "power3.out" }, at + 0.12);
    }
  }

  function riseIn(tl, target, at, { dur = 0.42 } = {}) {
    return tl.fromTo(target, { opacity: 0, y: 28, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: dur, ease: "power3.out" }, at);
  }

  function drift(tl, target, at, { dur, to = 1.06, from = 1, x = 0, y = 0 }) {
    return tl.fromTo(target, { scale: from, x: 0, y: 0 }, { scale: to, x, y, duration: dur, ease: "none" }, at);
  }

  function cutMotion(tl, stage, { dur, enter, exit }) {
    if (enter === "push") tl.fromTo(stage, { scale: 1.16, filter: "blur(14px)" }, { scale: 1, filter: "blur(0px)", duration: 0.32, ease: "power3.out" }, 0);
    if (exit === "push") tl.fromTo(stage, { scale: 1, filter: "blur(0px)" }, { scale: 1.2, filter: "blur(16px)", duration: 0.24, ease: "power2.in", immediateRender: false }, dur - 0.24);
  }

  function drawStroke(tl, target, at, { dur = 0.6 } = {}) {
    for (const el of els(target)) {
      const len = el.getTotalLength();
      tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.01 }, at);
      tl.fromTo(el, { strokeDasharray: len, strokeDashoffset: len }, { strokeDashoffset: 0, duration: dur, ease: "power2.out" }, at);
    }
  }

  function countUp(tl, target, at, { from = 0, to, dur = 1.4, decimals = 0, group = true, prefix = "", suffix = "" }) {
    const el = els(target)[0];
    const state = { v: from };
    const render = () => {
      const n = Number(state.v.toFixed(decimals)).toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals, useGrouping: group });
      el.textContent = prefix + n + suffix;
    };
    render();
    return tl.fromTo(state, { v: from }, { v: to, duration: dur, ease: "power2.out", onUpdate: render }, at);
  }

  // Layout: condensed VoxSerif CJK advance is 0.70em, digits and Latin about 0.55em.
  const textWidth = (text, size) => [...text].reduce((w, ch) => w + (ch.charCodeAt(0) > 0x2000 ? 0.7 : 0.55) * size, 0);
  const titleSize = (n) => (n <= 4 ? 190 : n === 5 ? 160 : Math.min(135, Math.floor(920 / (0.7 * n))));
  const fitSize = (text, max, width = 952) => Math.min(max, Math.floor(width / [...text].length));
  const isNumeric = (text) => /^[\d.,%+\-:/ ]+$/.test(text);

  function el(tag, cls, html, parent) {
    const node = tag === "svg" ? document.createElementNS("http://www.w3.org/2000/svg", tag) : document.createElement(tag);
    if (cls) node.setAttribute("class", cls);
    if (html != null) node.innerHTML = html;
    if (parent) parent.appendChild(node);
    return node;
  }

  function accented(text, accent, cls = "accent") {
    if (!accent || !text.includes(accent)) return text;
    return text.replace(accent, `<em class="${cls}">${accent}</em>`);
  }

  // `video` entries need a unique id; the caller passes one.
  function mountMedia(parent, src, { id, cls = "plate", trim = 0 } = {}) {
    if (!/\.(mp4|webm|mov)$/i.test(src)) {
      const img = el("img", cls, null, parent);
      img.src = src;
      img.alt = "";
      img.setAttribute("data-layout-allow-overflow", "");
      return img;
    }
    const video = el("video", cls, null, parent);
    video.setAttribute("data-layout-allow-overflow", "");
    video.id = id;
    video.src = src;
    video.muted = true;
    video.setAttribute("muted", "");
    video.setAttribute("playsinline", "");
    video.setAttribute("data-start", "0");
    video.setAttribute("data-media-start", String(trim));
    return video;
  }

  // Scene layout uses x 56-1024, wider than the checker's platform band (x 120-888).
  function allowEdge(root) {
    for (const node of [root, ...root.querySelectorAll("*")]) node.setAttribute("data-layout-allow-safe-zone", "");
    return root;
  }

  function mountPaper(parent) {
    const node = el("div", "paper-tex", null, parent);
    node.setAttribute("data-layout-allow-overflow", "");
    return node;
  }

  function mountTitle(parent, lines, { align = "center", swap = false, paper = false } = {}) {
    const box = el("div", `title-block${align === "left" ? " left" : ""}${swap ? " swap" : ""}`, null, parent);
    for (const line of lines) {
      const num = paper && isNumeric(line.text);
      const h = el("div", `headline${num ? " num" : ""}`, accented(line.text, line.accent), box);
      if (!num) h.style.fontSize = `${line.size ?? titleSize([...line.text].length)}px`;
    }
    return box;
  }

  function playTitle(tl, box, lines, { swap = false } = {}) {
    const nodes = [...box.children];
    lines.forEach((line, i) => {
      rackFocus(tl, nodes[i], line.at);
      if (swap && i > 0) tl.to(nodes[i - 1], { opacity: 0, duration: 0.2, ease: "power2.in" }, line.at - 0.2);
    });
  }

  function mountBadges(parent, rows, cls = "badge-stack") {
    const box = el("div", cls, null, parent);
    for (const row of rows) {
      const style = row.style ?? "black";
      const size = row.size ?? (isNumeric(row.text) ? "num" : "");
      let html = row.text;
      if (row.strike && row.text.includes(row.strike)) {
        const [before, after] = row.text.split(row.strike);
        const w = Math.round(textWidth(row.strike, size === "num" ? 140 : 90));
        html = `${before}<span class="strike">${row.strike}<svg viewBox="0 0 ${w} 10" preserveAspectRatio="none"><line x1="0" y1="5" x2="${w}" y2="5"></line></svg></span>${after}`;
      }
      el("div", `badge ${style} ${size}`, `<span class="badge-bg"></span><span class="badge-text" data-layout-allow-occlusion>${html}</span>`, box);
    }
    return box;
  }

  function playBadges(tl, box, rows) {
    [...box.children].forEach((badge, i) => {
      sweepBadge(tl, badge, rows[i].at);
      if (rows[i].strike) drawStroke(tl, badge.querySelector(".strike line"), rows[i].at + 0.5);
    });
  }

  // Hand-drawn callout around a box centred at (cx, cy), left slightly open like a pen stroke.
  function mountCallout(parent, kind, { cx, cy, w, h }) {
    const pad = 40;
    const svg = el("svg", "callout", null, parent);
    svg.setAttribute("viewBox", `${cx - w / 2 - pad} ${cy - h / 2 - pad} ${w + 2 * pad} ${h + 2 * pad}`);
    Object.assign(svg.style, { left: `${cx - w / 2 - pad}px`, top: `${cy - h / 2 - pad}px`, width: `${w + 2 * pad}px`, height: `${h + 2 * pad}px` });
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    const rx = w / 2 + 36, ry = h / 2 + 16;
    const at = (deg) => `${(cx + rx * Math.cos((deg * Math.PI) / 180)).toFixed(1)} ${(cy + ry * Math.sin((deg * Math.PI) / 180)).toFixed(1)}`;
    const d = {
      ellipse: `M ${at(-40)} A ${rx} ${ry} -3 1 1 ${at(-48)}`,
      underline: `M ${cx - w / 2 - 10} ${cy + h / 2 + 8} Q ${cx - w / 6} ${cy + h / 2 - 2} ${cx + w / 6} ${cy + h / 2 + 10} T ${cx + w / 2 + 10} ${cy + h / 2 + 4}`,
      arrow: `M ${cx - w / 2 - 20} ${cy - h / 2 - 20} C ${cx - w / 4} ${cy - h / 2 - 40} ${cx + w / 4} ${cy - h / 2 - 30} ${cx + w / 2} ${cy + h / 2 - 10} M ${cx + w / 2 - 22} ${cy + h / 2 - 14} L ${cx + w / 2} ${cy + h / 2 - 10} L ${cx + w / 2 + 14} ${cy + h / 2 - 34}`,
    }[kind];
    path.setAttribute("d", d);
    svg.appendChild(path);
    return path;
  }

  return { mountCallout, rackFocus, sweepBadge, riseIn, drift, cutMotion, drawStroke, countUp, textWidth, titleSize, fitSize, isNumeric, el, accented, mountMedia, allowEdge, mountPaper, mountTitle, playTitle, mountBadges, playBadges };
})();
