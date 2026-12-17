// The report itself: a browser rises into a pool of light, showing the report's departures
// board. The title flaps into place letter by letter, then the chapter rows drop in like
// departures being posted. Beside it the name rises in gradient type, and the three facts
// land one after another. Wide frames put them side by side; narrow frames stack them.
Bezel.scene((root, kit) => {
  const { u, safe, colours, props, fonts, width } = kit;
  const s = kit.stage();
  const [blue, pink] = colours.palette;
  const yellow = "#FFCD00";
  const wide = kit.shape === "wide";

  // Layout: browser on the right on wide frames, below the words on narrow ones.
  const bw = wide ? safe.width * 0.56 : safe.width * 0.92;
  const bx = wide ? safe.x + safe.width - bw : safe.x + (safe.width - bw) / 2;
  const by = wide ? safe.y + safe.height * 0.12 : safe.y + safe.height * 0.42;
  const light = kit.glow(s, { cx: bx + bw / 2, cy: by + bw * 0.3, r: bw * 0.62, colour: blue, strength: 0.28 });
  const browser = kit.device(s, { kind: "browser", x: bx, y: by, width: bw });
  const sc = browser.screen, ui = browser.content;

  // The board: always black, as on the site.
  kit.svg("rect", { x: sc.x, y: sc.y, width: sc.width, height: sc.height, fill: "#070707" }, ui);

  // Title cells: one flap per letter, word-grouped like the site.
  const title = props.board;
  const cols = title.length;
  const cw = (sc.width * 0.9) / cols, ch = cw * 1.45;
  const tx = sc.x + sc.width * 0.05, ty = sc.y + sc.height * 0.1;
  const cells = [...title].map((c, i) => {
    const g = kit.svg("g", {}, ui);
    if (c !== " ") kit.svg("rect", { x: tx + i * cw + cw * 0.06, y: ty, width: cw * 0.88, height: ch, rx: cw * 0.08, fill: "#222222", stroke: "#2c2c2c" }, g);
    kit.svg("line", { x1: tx + i * cw + cw * 0.06, x2: tx + i * cw + cw * 0.94, y1: ty + ch / 2, y2: ty + ch / 2, stroke: "#070707", "stroke-width": Math.max(1, cw * 0.03) }, g);
    const t = kit.svg("text", { x: tx + i * cw + cw / 2, y: ty + ch * 0.74, "text-anchor": "middle", "font-family": fonts.mono, "font-weight": 600, "font-size": ch * 0.68, fill: yellow }, g);
    return { c, g, t };
  });
  // Letters it flicks through before landing, the same each time.
  const rand = kit.random(7);
  const pool = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
  const flips = cells.map(() => Array.from({ length: 6 }, () => pool[Math.floor(rand() * pool.length)]));

  // Departures rows: number, chapter, status.
  const rowTop = ty + ch * 1.6, rowH = (sc.y + sc.height * 0.95 - rowTop) / props.rows.length;
  const fs = Math.min(rowH * 0.42, sc.width * 0.032);
  const rows = props.rows.map(([n, name], i) => {
    const g = kit.svg("g", {}, ui);
    const y = rowTop + i * rowH;
    kit.svg("line", { x1: sc.x + sc.width * 0.05, x2: sc.x + sc.width * 0.95, y1: y, y2: y, stroke: "#222" }, g);
    const num = kit.svg("text", { x: sc.x + sc.width * 0.05, y: y + rowH * 0.66, "font-family": fonts.mono, "font-size": fs, "font-weight": 600, fill: yellow }, g);
    num.textContent = n;
    const nm = kit.svg("text", { x: sc.x + sc.width * 0.14, y: y + rowH * 0.66, "font-family": fonts.mono, "font-size": fs, "font-weight": 500, fill: "#F4EFE6", "letter-spacing": fs * 0.06 }, g);
    nm.textContent = name;
    const last = i === props.rows.length - 1;
    const st = kit.svg("text", { x: sc.x + sc.width * 0.95, y: y + rowH * 0.66, "text-anchor": "end", "font-family": fonts.mono, "font-size": fs * 0.85, "font-weight": 600, fill: last ? "#4D8BFF" : "#5EE6A0", "letter-spacing": fs * 0.08 }, g);
    st.textContent = last ? "FORECAST" : "ON TIME";
    return g;
  });

  // The words: name in gradient type, then the facts.
  const nameSize = wide ? 8.2 : 7;
  const wx = wide ? safe.x : width / 2;
  const align = wide ? "left" : "center";
  const name = kit.text(root, props.name, {
    x: wx, y: safe.y + (wide ? safe.height * 0.2 : 0), size: nameSize, font: "heading", align, colour: colours.text,
    maxWidth: wide ? safe.width * 0.38 : safe.width,
    style: { letterSpacing: "-0.04em", lineHeight: "1.02", paddingBottom: `${u}px`, textWrap: "balance",
      background: `linear-gradient(100deg, ${colours.text} 30%, ${blue} 62%, ${pink} 90%)`, backgroundSize: "200% 100%",
      WebkitBackgroundClip: "text", backgroundClip: "text", WebkitTextFillColor: "transparent" },
  });
  const factTop = wide ? safe.y + safe.height * 0.58 : safe.y + safe.height * 0.24;
  const facts = props.facts.map((f, i) => kit.text(root, f, {
    x: wide ? wx : safe.x + safe.width * (0.17 + i * 0.33), y: wide ? factTop + i * u * 7.5 : factTop,
    size: wide ? 5 : 4.2, font: "heading", align: wide ? "left" : "center", colour: i === 2 ? yellow : colours.text,
    style: { letterSpacing: "-0.02em" },
  }));

  return (t) => {
    light.style.opacity = String(kit.progress(t, 0, 1.8, "inOut"));
    const b = kit.progress(t, 0.1, 1.3, "out");
    browser.group.setAttribute("transform", `translate(0 ${(1 - b) * u * 14})`);
    browser.group.style.opacity = String(b);

    // Each title cell flicks through a few letters, left to right, then lands.
    cells.forEach((cell, i) => {
      if (cell.c === " ") { cell.t.textContent = ""; return; }
      const start = 0.9 + i * 0.05, land = start + 0.42;
      if (t < start) cell.t.textContent = "";
      else if (t >= land) cell.t.textContent = cell.c;
      else cell.t.textContent = flips[i][Math.floor(((t - start) / 0.42) * flips[i].length)];
    });

    // Rows drop in one by one once the title has landed.
    rows.forEach((g, i) => {
      const r = kit.progress(t, 1.9 + i * 0.22, 0.5, "out");
      g.style.opacity = String(r);
      g.setAttribute("transform", `translate(0 ${(1 - r) * -u * 1.2})`);
    });

    const n = kit.progress(t, 0.4, 1.2, "out");
    name.style.opacity = String(n);
    name.style.translate = `${wide ? "0" : "-50%"} ${(1 - n) * u * 3}px`;
    name.style.backgroundPosition = `${(t * 6) % 200}% 0`;

    // The facts land on the second half of the sentence.
    const from = Math.max(1.8, (kit.at(0) || 0) + (kit.lines[0] ? (kit.lines[0].end - kit.lines[0].start) * 0.45 : 1.8));
    facts.forEach((el, i) => {
      const a = kit.progress(t, from + i * 0.55, 0.7, "out");
      el.style.opacity = String(a);
      el.style.translate = `${wide ? "0" : "-50%"} ${(1 - a) * u * 1.5}px`;
    });
  };
});
