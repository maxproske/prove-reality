// World coordinates are in illustration units. Only the die is to scale.
const scene = document.querySelector("#scene"),
  ctx = scene.getContext("2d");
const ink = "#101c23",
  paper = "#f6efdd",
  gold = "#ffd26a",
  coral = "#ff886a",
  mint = "#6fe3ae";
function box(x, y, w, h, c, r = 0, edge = "", weight = 1) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.fillStyle = c;
  ctx.fill();
  if (edge) {
    ctx.strokeStyle = edge;
    ctx.lineWidth = weight;
    ctx.stroke();
  }
}
function path(d, c, width = 1, fill = "") {
  const p = new Path2D(d);
  if (fill) {
    ctx.fillStyle = fill;
    ctx.fill(p);
  }
  if (c) {
    ctx.strokeStyle = c;
    ctx.lineWidth = width;
    ctx.stroke(p);
  }
}
function disk(x, y, r, c, edge = "", width = 1) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, 2 * Math.PI);
  ctx.fillStyle = c;
  ctx.fill();
  if (edge) {
    ctx.strokeStyle = edge;
    ctx.lineWidth = width;
    ctx.stroke();
  }
}
function words(s, x, y, size, c = paper, align = "center", font = "monospace", weight = 600) {
  ctx.font = weight + " " + size + "px " + font;
  ctx.textAlign = align;
  ctx.textBaseline = "middle";
  ctx.fillStyle = c;
  ctx.fillText(s, x, y);
}
function grad(x, y, w, h, ...colors) {
  const g = ctx.createLinearGradient(x, y, x + w, y + h);
  colors.forEach((c, i) => g.addColorStop(i / (colors.length - 1), c));
  return g;
}
function cable(d) {
  path(d, "#071116", 10);
  path(d, "#39464a", 6);
  path(d, "#172327", 4);
}
function screw(x, y, r = 4) {
  disk(x, y, r, "#83928c", "#101719");
  path("M" + (x - r * 0.6) + " " + (y + r * 0.45) + "l" + r * 1.2 + " " + -r * 0.9, "#253733", 1.2);
}
function chip(x, y, w, h, pins, name, number, status) {
  for (let i = 0; i < pins; i++)
    for (let side of [-1, 1]) {
      const u = x - w / 2 + ((i + 0.5) * w) / pins;
      box(u - 1.6, y + side * (h / 2 + 4) - 4, 3.2, 8, "#c7c3a8");
      disk(u, y + side * (h / 2 + 7), 1.3, "#736752");
    }
  box(x - w / 2 - 2, y - h / 2 + 2, w + 4, h + 3, "#0b16178a", 4);
  box(
    x - w / 2,
    y - h / 2,
    w,
    h,
    grad(x, y - h / 2, 0, h, "#333c3c", "#11181d", "#171a1d"),
    3,
    status,
    1.5,
  );
  disk(x - w / 2, y, 4, "#18362f", status);
  disk(x - w / 2 + 7, y - h / 2 + 6, 1.4, "#5f6968");
  words(name, x, y - 3, 11, paper);
  words(number, x, y + 8, 5.4, "#9aa7a0");
}
function consoleArt() {
  // Injection-moulded shell, woodgrain face and a cutaway of the PCB.
  box(359, 155, 418, 242, "#030b11", 16);
  box(355, 149, 418, 239, grad(355, 149, 0, 239, "#5e6765", "#222f32", "#101719"), 12, "#7c8477", 1.6);
  for (let i = 0; i < 58; i++) box(361 + i * 7, 156, 4, 198, "#0c1519", 2);
  box(370, 162, 389, 39, "#252e30", 4, "#958971", 1.2);
  for (const x of [391, 423, 455, 673, 705, 737]) {
    box(x - 6, 166, 12, 28, "#070e11", 5, "#5c625b");
    box(x - 4, 169 + (x % 3) * 3, 8, 13, grad(x - 4, 0, 8, 0, "#82847b", "#eee4ca", "#7d8582"), 2);
  }
  box(480, 166, 168, 28, "#0d1214", 4, "#767b70");
  box(493, 171, 142, 16, "#03090a", 4);
  box(382, 206, 366, 146, "#0b1413", 6, "#c89956", 1.8);
  box(388, 211, 354, 135, "#194539", 3, "#447065");
  ctx.save();
  ctx.beginPath();
  ctx.rect(388, 211, 354, 135);
  ctx.clip();
  for (let i = 0; i < 16; i++) {
    const a = 394 + i * 4,
      b = 218 + i * 6;
    path(
      "M" + a + " 344v-" + (30 + i * 2) + "l32 -32V" + b + "H" + (708 - i * 4) + "l24 24v94",
      i % 3 ? "#3e7160" : "#58856a",
      1.3,
    );
    path(
      "M" + (510 + i * 5) + " 211v" + (33 + i * 3) + "l34 34h" + (70 - i * 3) + "l24 24v40",
      "#50806a",
      1.5,
    );
    for (const x of [408 + i * 5, 620 + i * 6]) disk(x, 337, 1.6, "#b49b65");
  }
  for (let j = 0; j < 8; j++) {
    path("M474 " + (292 + j * 3) + "h" + (110 - j * 4) + "l20 -20h54", "#8b8b57", 1.5);
    box(694, 227 + j * 10, 25, 4, "#d3ab6b", 2);
    box(700, 227 + j * 10, 3, 4, "#933d2d");
    box(707, 227 + j * 10, 2, 4, "#333");
  }
  ctx.restore();
  for (const x of [396, 734]) for (const y of [219, 339]) screw(x, y, 3);
  for (const [x, y] of [
    [410, 237],
    [410, 267],
    [708, 324],
    [438, 323],
    [666, 320],
  ]) {
    disk(x, y, 9, "#0c201e", "#788983");
    disk(x, y - 2, 7, "#9cafa4");
    path("M" + (x - 5) + " " + (y - 2) + "h10m-5 -5v10", "#566866");
  }
  chip(485, 254, 97, 37, 14, "6507", "CPU", mint);
  chip(629, 254, 109, 37, 20, "TIA", "VIDEO  /  AUDIO", mint);
  chip(552, 313, 109, 34, 20, "6532", "RIOT", gold);
  box(363, 356, 402, 28, grad(0, 356, 0, 28, "#b2743c", "#7d4324", "#ad6b35"), 4, "#cc9256");
  for (let i = 0; i < 10; i++)
    path("M366 " + (358 + 2.5 * i) + "q80 " + Math.sin(i) * 8 + " 171 0t223 0", "#44231372", 0.9);
  words("A T A R I   2 6 0 0", 564, 371, 13, "#fff1d1", "center", "Arial", 800);
  disk(743, 370, 3, "#ff7450");
  // Cartridge.
  box(504, 48, 123, 133, "#10191a", 5, "#697370", 1.5);
  for (let i = 0; i < 6; i++) box(508, 54 + i * 3, 115, 1, "#434d4c");
  box(511, 77, 109, 86, "#ebd39c", 2, mint, 2);
  box(514, 80, 103, 80, "#d36c35");
  for (let i = 0; i < 4; i++)
    box(514, 121 + i * 8, 103, 8, ["#f2c854", "#e69c3f", "#a54225", "#462922"][i]);
  words("DRAGSTER", 565, 101, 17, "#fff5d2", "center", "Arial", 900);
  words("2,048 BYTES", 565, 147, 9, "#fff8de");
  for (let j = 0; j < 16; j++) box(518 + j * 6, 165, 3, 10, "#b09255");
}
function televisionArt() {
  // A CRT illustration. The example digits are drawn, not decoded.
  box(871, 369, 50, 20, "#090e11", 4);
  box(1094, 369, 50, 20, "#090e11", 4);
  box(839, 110, 333, 264, "#080e10", 22);
  box(
    834,
    102,
    333,
    264,
    grad(834, 102, 330, 260, "#c99459", "#754426", "#a0693e", "#784327"),
    19,
    "#d8a871",
    1.8,
  );
  for (let i = 0; i < 5; i++)
    box(838 + i * 2, 106 + i * 2, 325 - i * 4, 256 - i * 4, "#0000", 17 - i, "#3e241855");
  box(850, 118, 301, 232, "#303534", 10, "#e4ceb0", 2);
  box(857, 124, 235, 219, "#080f12", 13, "#69706b", 2);
  const tube =
    "M880 142 Q973 132 1068 142 Q1087 143 1080 283 Q1078 317 1066 320 Q974 331 882 320 Q863 319 868 181 Q869 145 880 142Z";
  const glow = ctx.createRadialGradient(974, 232, 15, 974, 232, 150);
  glow.addColorStop(0, "#33584f");
  glow.addColorStop(0.66, "#1c3736");
  glow.addColorStop(1, "#020e14");
  path(tube, "#596a60", 2, glow);
  ctx.save();
  ctx.clip(new Path2D(tube));
  ctx.shadowColor = "#b4ffad";
  ctx.shadowBlur = 14;

  const digits = {
    1: ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    4: ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    5: ["11111", "10000", "10000", "11110", "00001", "00001", "11110"],
    6: ["01111", "10000", "10000", "11110", "10001", "10001", "01110"],
    7: ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
  };
  let left = 974 - ((reading.length - 1) * 48 + 8) / 2;
  for (const digit of reading) {
    if (digit === ".") {
      box(left, 250, 8, 8, "#d5ffb4");
      left += 16;
      continue;
    }
    digits[digit].forEach((line, y) =>
      [...line].forEach((v, x) => {
        if (v === "1") box(left + x * 8, 202 + y * 8, 8, 8, "#d5ffb4");
      }),
    );
    left += 48;
  }
  ctx.shadowBlur = 0;
  for (let i = 0; i < 70; i++) box(860, 134 + i * 3, 224, 1, "#041b2180");
  path("M880 155Q951 142 1055 151L897 183Z", "", 0, "#ecfff415");
  ctx.restore();
  for (const y of [163, 219]) {
    disk(1121, y, 21, "#11191b", "#a99c88", 2);
    disk(1121, y, 15, "#434b49", "#6f7469", 2);
    for (let i = 0; i < 12; i++)
      disk(1121 + 18 * Math.cos(i * 0.524), y + 18 * Math.sin(i * 0.524), 0.8, paper);
    path("M1114 " + (y + 10) + "l14 -20", "#decaa7", 4);
  }
  for (let i = 0; i < 13; i++) box(1102, 259 + 6 * i, 37, 3, "#0a1214", 1);
}
function badge(x, y, title, status, align = "center") {
  const c = [mint, gold, coral][status];
  const width = title.length * 9.3 + 39;
  const left = align === "left" ? x : x - width / 2;
  box(left, y - 14, width, 28, "#0b151b", 5, c, 1);
  disk(left + 14, y, 5, status === 0 ? c : ink, c, 1.6);
  if (status === 1) {
    ctx.beginPath();
    ctx.arc(left + 14, y, 5, Math.PI / 2, Math.PI * 1.5);
    ctx.fillStyle = c;
    ctx.fill();
  }
  words(title, left + 27, y + 0.4, 15, c, "left");
}
function board() {
  cable("M738 184C817 175 774 89 825 89S789 318 850 318");

  ctx.setLineDash([5, 5]);
  path("M285 88L485 234M285 372L485 274", "#e3bb7280", 1.4);
  ctx.setLineDash([]);
  consoleArt();
  televisionArt();
  box(32, 81, 261, 291, "#1a282e", 5, "#bd9563", 1.6);
  box(37, 86, 251, 281, "#101418", 1, "#415760");
  for (let i = 0; i < 14; i++) for (const x of [23, 294]) box(x, 98 + 19.7 * i, 9, 10, "#c5965d", 1);
  if (camera.z < 1.25 && selected !== 2) {
    badge(162, 50, "6502 DIE", 1);
    badge(565, 22, "CARTRIDGE", 0);
    badge(1001, 69, "NTSC TELEVISION", 1);
    badge(166, 412, "RDY  /  t475", 1);
    badge(420, 421, "CPU", 0);
    badge(552, 421, "RIOT", 1);
    badge(686, 421, "TIA", 0);
    badge(1002, 421, "LUMINANCE", 0);
    badge(716, 85, "CLOCK SKEW", 2);
    path("M716 99V144", "#fb8a6b", 1.4);
    path("M420 406V396L485 385V274M552 406V331M686 406V395L629 384V274", "#a5c0ae", 1);
    for (const [x, y] of [
      [485, 274],
      [552, 331],
      [629, 274],
    ])
      disk(x, y, 2.5, paper);
    words("RF", 807, 212, 12, "#a6c9cb");
  }
}
const dx = 40,
  dy = 92,
  unit = 0.0272;
const px = (x) => dx + (x - 150) * unit,
  py = (y) => dy + (9900 - y) * unit;
const silicon = document.createElement("canvas");
silicon.width = 2300;
silicon.height = 2500;
const palette = ["#7ca6a7ac", "#e9b369", "#cab298", "#448f84", "#b86845", "#c9824c"];
const traces = layers.map((layer) =>
  layer.map(([node, ...coords]) => {
    const p = new Path2D();
    p.moveTo(coords[0], coords[1]);
    for (let i = 2; i < coords.length; i += 2) p.lineTo(coords[i], coords[i + 1]);
    p.closePath();
    return [node, p];
  }),
);
function layout(c, focus) {
  for (const layer of [1, 2, 3, 4, 5, 0]) {
    c.fillStyle = palette[layer];
    for (const [, p] of traces[layer]) c.fill(p);
  }
  if (focus) {
    c.fillStyle = "#05192570";
    c.fillRect(0, 0, 10000, 10000);
    for (const layer of traces)
      for (const [node, p] of layer) {
        if (node === focus[0] || (node === focus[2] && node !== 558 && node !== 657)) {
          c.fillStyle = node === focus[0] ? gold : part === 475 && rdy ? "#4a8e86" : "#7effe0";
          c.fill(p);
        }
      }
  }
}
const cache = silicon.getContext("2d");
cache.setTransform(0.25, 0, 0, 0.25, 0, 0);
layout(cache, null);
const bounds = devices.map(([, , , x0, x1, y0, y1]) => [
  px(x0),
  py(y1),
  unit * (x1 - x0),
  unit * (y1 - y0),
]);
function maskHits(mask) {
  return table === -1 ? mask : table >= 0 && mask & (1 << table);
}
function die() {
  const z = camera.z;
  if (camera.x - 650 / z > 300 || camera.x + 650 / z < 20) return;
  ctx.save();
  ctx.translate(px(0), py(0));
  ctx.scale(unit, -unit);
  if (z < 6) ctx.drawImage(silicon, 0, 0, 9200, 10000);
  else layout(ctx, selected === 1 ? devices[part] : null);
  ctx.restore();
  if ((selected === 2 || z >= 1.65) && table !== -2) {
    ctx.lineWidth = 0.95 / z;
    for (let i = 0; i < devices.length; i++) {
      const [x, y, w, h] = bounds[i];
      if (Math.abs(x - camera.x) > 760 / z + w || Math.abs(y - camera.y) > 650 / z + h) continue;
      const hit = maskHits(devices[i][7]);
      ctx.fillStyle = hit ? "#ffca495c" : "#09161c59";
      ctx.fillRect(x, y, w, h);
      ctx.strokeStyle = hit ? gold : "#9eb3b7a6";
      ctx.strokeRect(x, y, w, h);
    }
  }
  const [x, y, w, h] = bounds[part],
    cx = x + w / 2,
    cy = y + h / 2;
  if (z < 1.65 || selected === 1 || selected === 2) {
    ctx.strokeStyle = gold;
    ctx.lineWidth = 2 / z;
    ctx.strokeRect(x - 3 / z, y - 3 / z, w + 6 / z, h + 6 / z);
    if (z < 12) {
      disk(cx, cy, 12 / z, "#fcad2433", gold, 1.8 / z);
      disk(cx, cy, 3 / z, gold);
      if (z < 1.25 && selected !== 2) path("M" + cx + " " + cy + "L48 66H106", gold, 1.5);
    } else {
      const top = y - 20 / z;
      box(cx - 37 / z, top - 11 / z, 74 / z, 21 / z, ink, 3 / z, gold, 1 / z);
      words("t" + part, cx, top, 14 / z, gold);
    }
  }
}
