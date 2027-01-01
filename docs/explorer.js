const $ = (id) => document.getElementById(id);
const repo = "https://github.com/maxproske/prove-reality/blob/main/";
const files = ["cpu-ready", "branch-pla", "reset-vector", "reset-start", "clock-pad", "next-pc"];

const stops = [
  [
    "overview",
    "Overview",
    "The question",
    "Can an Atari finish in 5.51?",
    "On the original NTSC cartridge with reliable memory, the fastest legitimate finish in the 6507 model is <b>5.57</b>. Rattle checks a winning run and proves that no choice of controls can beat it.",
    `So how could a TV show <b>5.51</b>? Catch the car <a href="#photo">before it finishes</a>, change <a href="#fault">one bit of distance</a> or redirect <a href="#optics">the light</a>. Only one of those experiments stops the game clock at 5.51.`,
    "Try the drawing",
    "Click a label. Drag to pan, scroll or pinch to zoom. On the die you can look up any transistor by number.",
    "PROOF.md",
    "Read the proof guide",
    600,
    227,
    1,
  ],
  [
    "gate",
    "Gate",
    "◐ Conditional",
    "One switch, two cases",
    "Find the yellow path. That's wire 89, the ready signal (RDY). At transistor t475 a high input connects wire 958 to ground. A low input leaves this switch off.",
    "Why does the output go high when the switch is off? The proof checks the other path to ground too. With the circuit settled and the pull-up working, wire 958 is the opposite of RDY. This is a claim about the whole gate.",
    "Change RDY",
    "",
    "tools/cpu-ready.py",
    "See the gate equations",
    0,
    0,
    34,
  ],
  [
    "die",
    "Die",
    "◐ Conditional",
    "What's been checked?",
    "This is the Visual6502 revision D layout used to study the 6507. Click a transistor to see its gate, the two wires it connects and which tables list it.",
    "The CPU proof uses a whole network of switches. To apply it to a physical 6507, we need to know the wiring was traced correctly and the model gets the stored charge right when wires connect and disconnect.",
    "Reading the map",
    "Yellow outlines mean the selected tables list the device. Other devices are dimmed. A transistor can appear in several tables.",
    "hardware/READY.md",
    "Read about RDY",
    163,
    253,
    1.65,
  ],
  [
    "cpu",
    "CPU",
    "● Proved in the switch model",
    "How does the CPU start?",
    "On reset, the CPU reads two bytes that tell it where to start. The cartridge supplies 00 and F0 in that order. Together they give the address $F000.",
    "The proof follows the first instructions, the loop clearing RAM and the rest of the run. The CPU checker covers 190 paths for all 151 documented opcodes, including the effects of waits.",
    "Why this covers a whole race",
    "First prove that the circuits agree with the instruction model at startup. Then prove that each instruction preserves that agreement. That's induction.",
    "hardware/README.md#what-the-top-level-proof-requires",
    "Follow the startup proof",
    485,
    254,
    4.7,
  ],
  [
    "rom",
    "ROM",
    "● Proved in the CPU model",
    "Why 167 turns?",
    "I checked the cartridge code against the rules used in the search. For every possible choice of controls, a car that finishes without a disqualification needs at least 167 turns.",
    `Even a driver allowed to swap cars every turn falls 16 units short after 166 turns. One recorded input sequence wins in 167. In game 1 the minimum is <a href='${repo}PROOF.md#how-few-presses-does-557-take'>one gas press and nine pulls left</a>.`,
    "What the clock records",
    "",
    "specs/Bound.antt",
    "Read the exact claim",
    564,
    117,
    2.5,
  ],
  [
    "riot",
    "RIOT",
    "◐ Conditional",
    "What if you change the inputs?",
    "The RIOT chip handles RAM, the timer and inputs. For the lower bound I let the model read arbitrary input bytes. That includes anything either joystick can do.",
    "The proof assumes RAM returns the last byte written. A physical RIOT also has to drive and release the data pins on time. The clock skew and memory retention limits still need measurements.",
    "Why the timing matters",
    "A write to WSYNC can hold the CPU until the next scanline. A delay changes which pixels a later write can affect.",
    "hardware/IoSelect.antt",
    "Trace the bus decoder",
    552,
    314,
    4.4,
  ],
  [
    "tia",
    "TIA",
    "● Proved in the switch model",
    "Whose time is it?",
    "The TIA draws each line as the beam moves. A write to WSYNC and the lane byte in RAM identify the car before the receiver reads a single digit.",
    "At each timer reload, every eligible finisher has a unique score row. A number there traces back to the exact crossing. The direct and filtered receivers agree on the car's time to hundredths, even agreeing when the row is blank.",
    "One step you can check",
    "",
    "hardware/ScreenLane.antt",
    "Inspect the lane proof",
    631,
    254,
    4.3,
  ],
  [
    "tv",
    "TV",
    "◐ Conditional · CRT",
    "What reaches the glass?",
    "The receiver recovers all 320 positions in the 40 × 8 clock, decimal point included. In an example picture tube, the electron gun sends a beam across the screen and magnetic fields steer it to each spot.",
    `The trip takes 3.600 to 4.777 nanoseconds. Under the specified field, <a href="${repo}hardware/LIGHT.md">phosphor and exposure conditions</a>, the light preserves the reading.`,
    "What still needs a bench test",
    "Does a particular console and TV meet those timing and landing tolerances? The drawing is an illustration. The project has yet to measure a production set.",
    "hardware/BEAM.md",
    "Follow the electron beam",
    1002, 239, 1.51,
  ],
  [
    "photo",
    "Photo",
    "◐ Conditional · optical replay",
    "Would a photo settle it?",
    "Picture 505 shows a perfectly legible 5.51. The car still has 408 units to go. Step forward in the simulated race and watch the last digit change.",
    `The <a href="${repo}hardware/PHOTO.md">photo reader</a> uses the decimal point and an empty spot beside it to calibrate the image. Even checking all 320 positions against the cartridge font tells you nothing about the finish flag.`,
    "Choose a picture",
    "The finish line is at 24,832 units.",
    "hardware/BRIDGEVIEW.md",
    "Check the replay readings",
    1002, 239, 1.51,
  ],
  [
    "fault",
    "RAM fault",
    "◐ Conditional · one bit",
    "Win by exactly zero",
    "Shift into second, let go of the gas and hold the clutch in. The car coasts to a 14.66 finish. Now replay the same inputs and set bit 6 of RAM byte $BA just after vertical sync 295.",
    "The car jumps 16,384 units. On turn 165 it needs 60 more and gets exactly 60. The clock counts normally to 5.5110. The next 120 complete pictures in the simulation all show 5.51.",
    "Same drive, different memory",
    `<a href="${repo}hardware/WINDOW.md">328 fault timings</a> work on one drive. The odds on a real chip remain unknown. <a href="${repo}BITFLIPS.md">Try other RAM faults</a>.`,
    "hardware/HUMAN.md",
    "Compare both runs from reset",
    1002, 239, 1.51,
  ],
  [
    "optics",
    "Optics",
    "◐ Conditional · redirected light",
    "Can light change a seven?",
    "The cartridge draws a seven and a one differently at 21 of 64 positions. Redirect light after it leaves the glass and a viewer can see a one where the TV drew a seven.",
    `With some light loss, a <a href="${repo}hardware/FIBRE.md">passive optical model</a> removes nine ink positions and adds twelve. A real setup still needs tests for light loss and spill into adjacent digits.`,
    "Choose a viewpoint",
    "The stored time stays at 5.5778 in both views. The digits above illustrate the readings.",
    "hardware/GLYPHS.md",
    "See how the font was checked",
    1002, 239, 1.51,
  ],
  [
    "space",
    "Space",
    "◐ Conditional · thought experiment",
    "Who can still see 1982?",
    "Imagine a telescope near Gamma Cephei pointed at a window in Bridgeview, Illinois. In this thought experiment the light from September 1982 arrives in 2027. A recording sent back at light speed reaches Earth in 2072.",
    `Why a telescope 4,300 astronomical units across? Even on the Moon, a 4 mm pupil has <a href="${repo}hardware/PHOTONS.md">at least a 95% chance of catching zero photons</a> from the modeled score in a year. The <a href="${repo}hardware/replay/BRIDGE.md">seven simulated races</a> include both a passing 5.51 and a stopped one.`,
    "Would a black hole help?",
    `<a href="${repo}hardware/RELAY.md">Two clocks in different orbits</a> can make a spectator measure 5.51 seconds. The Atari still shows 5.57.`,
    "hardware/BRIDGEVIEW.md",
    "Check the telescope calculation",
    1002, 239, 1.51,
  ],
];
let reading = "5.57",
  rdy = 1,
  selected = 0,
  part = 475,
  table = -1,
  camera = { x: 600, y: 227, z: 1 },
  width,
  height,
  base,
  anim;
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const nav = $("stops"),
  control = $("filter");
modules.forEach((name, i) => control.add(new Option(name, i)));
for (const [i, stop] of stops.entries()) {
  const el = document.createElement("button");
  el.textContent = stop[1];
  el.onclick = () => go(i);
  nav.append(el);
}
function draw() {
  const ratio = scene.width / width;
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.fillStyle = ink;
  ctx.fillRect(0, 0, width, height);
  ctx.strokeStyle = "#23343b";
  ctx.lineWidth = 0.6;
  ctx.beginPath();
  for (let i = (width / 2) % 27; i < width; i += 27) {
    ctx.moveTo(i, 0);
    ctx.lineTo(i, height);
  }
  for (let i = (height / 2) % 27; i < height; i += 27) {
    ctx.moveTo(0, i);
    ctx.lineTo(width, i);
  }
  ctx.stroke();
  const factor = base * camera.z;
  ctx.translate(width / 2, height / 2);
  ctx.scale(factor, factor);
  ctx.translate(-camera.x, -camera.y);
  if ((selected !== 2 || camera.x > 310) && camera.x + width / (2 * factor) > 300) board();
  die();
  if (selected === 1 && part === 475 && camera.z > 8) {
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    const x = width > 650 ? 22 : 8;
    const y = width > 650 ? 20 : 5;
    const w = width > 650 ? 214 : 160;
    box(x, y, w, 58, "#0a161bf2", 5, "#536971");
    words("89   RDY     " + (rdy ? "HIGH" : "LOW"), x + 10, y + 17, 13, gold, "left");
    words("958  OUTPUT  " + (rdy ? "LOW" : "HIGH"), x + 10, y + 40, 13, "#7effe0", "left");
  }
  if (selected === 2 && width > 900 && camera.z < 2.2) {
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    words("VISUAL6502", 26, 42, 17, paper, "left");
    words("Revision D", 26, 68, 15, "#abbebf", "left");
    words("Click any device", 26, 111, 14, gold, "left");
    words("to inspect its wires.", 26, 133, 14, gold, "left");
    const i = width - 212;
    for (const [j, n] of [
      "Metal",
      "Diffusion",
      "Input diode",
      "Grounded diffusion",
      "Powered diffusion",
      "Polysilicon",
    ].entries()) {
      box(i, 48 + j * 25, 11, 11, palette[j], 2);
      words(n, i + 20, 54 + j * 25, 13, paper, "left");
    }
  }
  $("scale").textContent = Number(camera.z.toFixed(1)) + "×";
}
function frame(i) {
  let [x, y, z] = stops[i].slice(-3);
  if (i === 1) {
    const [a, b, w, h] = bounds[part];
    x = a + w / 2;
    y = b + h / 2;
    z = Math.min(48, (height - 125) / ((h + 4) * base), width / ((w + 5) * base));
    y += (width < 720 ? 36 : 24) / (base * z);
  } else if (i === 2) {
    z = Math.min(width / (base * 300), (height - 85) / (base * 290));
    y = 227 + 33 / (base * z);
  } else if (i >= 7) z = Math.min(2.7, width / (base * 370), (height - 10) / (base * 316));
  return { x, y, z };
}
function renderPart() {
  const row = devices[part];
  const list = modules.flatMap((name, i) =>
    row[7] & (1 << i)
      ? [
          '<a target="_blank" rel="noopener" href="' +
            repo +
            "tools/" +
            files[i] +
            '.py">' +
            name +
            " ↗</a>",
        ]
      : [],
  );
  $("part").value = part;
  $("title").textContent = "Transistor t" + part;
  $("tag").textContent = "01 / Die index · " + (list.length ? "Listed" : "Unlisted");
  $("story").innerHTML =
    "<p>Wire <b>" +
    row[0] +
    "</b> controls the connection between wires <b>" +
    row[1] +
    "</b> and <b>" +
    row[2] +
    "</b>.</p><p>The yellow trace is the gate. The rectangle marks the device bounds in the extracted layout.</p>";
  $("example").innerHTML =
    "<b>Listed in</b><p>" +
    (list.join(" · ") || "None of the six indexed tables.") +
    "</p>Listing a device tells you where to look. It doesn't establish that the whole processor works.";
  $("source").textContent = "Return to the RDY example";
  $("source").href = "#gate";
  $("source").removeAttribute("target");
}
function counterExample() {
  const el = $("example");
  el.innerHTML = `<b>Can you prove the counter should reset?</b>
    <p>The <a href="${repo}tools/tia-timing.py#L405-L407" target="_blank" rel="noopener">reset rule</a> accepts 111111 or 010100 in wire order. Flip any bit.</p>
    <div></div><output aria-live="polite"></output>`;
  const bits = Array(6).fill(1);
  function check() {
    const word = bits.join("");
    const result = word === "111111" || word === "010100";
    el.querySelector("output").textContent =
      "terminal(" +
      word +
      ") = true? " +
      (result
        ? "That reduces to true = true. Both sides are identical. Rattle calls this step refl, short for reflexivity."
        : "That reduces to false = true. The proof fails. For these wires you can prove the opposite claim, since false = false.");
  }
  bits.forEach((_, k) => {
    const button = document.createElement("button");
    const update = () => {
      button.textContent = bits[k];
      button.setAttribute("aria-label", "Wire " + (k + 1));
      button.setAttribute("aria-pressed", String(Boolean(bits[k])));
    };
    button.onclick = () => {
      bits[k] ^= 1;
      update();
      check();
    };
    update();
    el.querySelector("div").append(button);
  });
  check();
}
const comparisons = {
  photo: [
    ["505", "5.51", "Racing · 24,424 units"],
    ["506", "5.54", "Racing · 24,677 units"],
    ["508", "5.57", "Finished · 24,929 units"],
  ],
  fault: [
    ["Intact", "14.66", "Normal finish"],
    ["Flip bit 6", "5.51", "Finished exactly on the line"],
  ],
  optics: [
    ["At the glass", "5.57", "Original picture"],
    ["At the eye", "5.51", "21 positions changed"],
  ],
};
function compare(options) {
  const controls = document.createElement("div");
  const result = document.createElement("output");
  result.setAttribute("aria-live", "polite");
  $("example").firstElementChild.after(controls, result);
  for (const [label, value, note] of options) {
    const button = document.createElement("button");
    button.textContent = label;
    button.onclick = () => {
      reading = value;
      result.textContent = value + " · " + note;
      for (const other of controls.children)
        other.setAttribute("aria-pressed", String(other === button));
      draw();
    };
    controls.append(button);
  }
  controls.firstElementChild.click();
}
function explain(i) {
  reading = "5.57";
  $("part").value = part;
  const [, , status, title, a, b, sub, detail, file, label] = stops[i];
  $("tag").textContent = (i ? String(i).padStart(2, "0") + " / " : "") + status;
  $("title").textContent = title;
  $("story").innerHTML = "<p>" + a + "</p><p>" + b + "</p>";
  $("example").innerHTML = "<b>" + sub + "</b><p>" + detail + "</p>";
  $("source").textContent = label + " ↗";
  $("source").target = "_blank";
  $("source").href = repo + file;
  $("next").textContent = i === stops.length - 1 ? "Overview ↗" : i ? "Next →" : "Start the tour →";
  $("prev").disabled = !i;
  $("inspect").hidden = i !== 1 && i !== 2;
  [...nav.children].forEach((el, j) =>
    j === i ? el.setAttribute("aria-current", "step") : el.removeAttribute("aria-current"),
  );
  if (i === 1 && part !== 475) return renderPart();
  if (i === 6) return counterExample();
  const options = comparisons[stops[i][0]];
  if (options) return compare(options);
  if (i === 1 || i === 4) {
    const config = {
      1: [
        ["Low", "High"],
        ["RDY = 0 → wire 958 = 1", "RDY = 1 → wire 958 = 0"],
        "There are only two input values. Once both cases check out, there's no third case left to try.",
      ],
      4: [
        ["166 turns", "167 turns"],
        ["166 × 0.0334 = 5.5444", "167 × 0.0334 = 5.5778"],
        "166 turns is too soon. 167 is achievable. The game drops the last two digits.",
      ],
    }[i];
    const el = $("example");
    el.innerHTML = "<b>" + sub + '</b><div></div><output aria-live="polite"></output>' + config[2];
    const buttons = config[0].map((txt, j) => {
      const btn = document.createElement("button");
      btn.textContent = txt;
      el.querySelector("div").append(btn);
      btn.onclick = () => {
        if (i === 1) {
          rdy = j;
          draw();
        }
        buttons.forEach((other, k) => other.setAttribute("aria-pressed", String(j === k)));
        el.querySelector("output").textContent = config[1][j];
      };
      return btn;
    });
    buttons[1].click();
  }
}
function go(i, id = 475, instant = false, record = true) {
  selected = i;
  part = id;
  explain(i);
  updateCount();
  const hash = "#" + (i === 1 && part !== 475 ? "t" + part : stops[i][0]);
  if (record && location.hash !== hash) history.pushState(null, "", hash);
  cancelAnimationFrame(anim);
  const from = camera,
    to = frame(i),
    start = performance.now();
  if (instant || reduced.matches) {
    camera = to;
    draw();
    return;
  }
  const wide = Math.min(from.z, to.z, 650 / Math.max(1, Math.hypot(from.x - to.x, from.y - to.y)));
  function step(now) {
    const p = Math.min(1, (now - start) / 680),
      u = p * p * (3 - 2 * p);
    const z = Math.exp(
      (1 - u) ** 2 * Math.log(from.z) + 2 * (1 - u) * u * Math.log(wide) + u * u * Math.log(to.z),
    );
    camera = { x: from.x + (to.x - from.x) * u, y: from.y + (to.y - from.y) * u, z };
    draw();
    if (p < 1) anim = requestAnimationFrame(step);
  }
  anim = requestAnimationFrame(step);
}
function updateCount() {
  const hits = devices.filter((d) => maskHits(d[7])).length;
  $("tip").textContent =
    table === -2 ? "Metal · diffusion · polysilicon" : hits.toLocaleString("en-US") + " / 3,510 listed";
}
function resize() {
  width = scene.clientWidth;
  height = scene.clientHeight;
  base = Math.min(width / 1200, height / 460);
  const d = Math.min(devicePixelRatio, 2);
  scene.width = width * d;
  scene.height = height * d;
  cancelAnimationFrame(anim);
  camera = frame(selected);
  draw();
}
function route() {
  const hash = location.hash.slice(1),
    t = /^t(\d{1,4})$/.exec(hash);
  if (t && +t[1] < devices.length) go(1, +t[1], true, false);
  else
    go(
      Math.max(
        0,
        stops.findIndex((s) => s[0] === hash),
      ),
      475,
      true,
      false,
    );
}
$("home").onclick = () => go(0);
$("next").onclick = () => go((selected + 1) % stops.length);
$("prev").onclick = () => go(Math.max(selected - 1, 0));
$("find").onsubmit = (e) => {
  e.preventDefault();
  go(1, Number($("part").value));
};
control.onchange = () => {
  table = Number(control.value);
  updateCount();
  draw();
};
function zoom(x, y, mul) {
  cancelAnimationFrame(anim);
  const z = Math.max(1, Math.min(80, camera.z * mul));
  camera.x += ((x - width / 2) / base) * (1 / camera.z - 1 / z);
  camera.y += ((y - height / 2) / base) * (1 / camera.z - 1 / z);
  camera.z = z;
  if (z === 1) camera = frame(0);
  draw();
}
$("minus").onclick = () => zoom(width / 2, height / 2, 0.65);
$("plus").onclick = () => zoom(width / 2, height / 2, 1.6);
scene.addEventListener(
  "wheel",
  (e) => {
    e.preventDefault();
    zoom(e.offsetX, e.offsetY, Math.exp(-e.deltaY * 0.002));
  },
  { passive: false },
);
function hit(x, y) {
  x = camera.x + (x - width / 2) / (base * camera.z);
  y = camera.y + (y - height / 2) / (base * camera.z);
  if (x > 15 && x < 305 && y > 25 && y < 445) {
    if (camera.z < 1.6 && selected !== 2) return [y > 390 || Math.hypot(x - 110, y - 110) < 20 ? 1 : 2];
    let best = 16 / (base * camera.z),
      id = -1;
    bounds.forEach(([a, b, w, h], i) => {
      const dist = Math.hypot(Math.max(0, a - x, x - a - w), Math.max(0, b - y, y - b - h));
      if (dist < best) {
        best = dist;
        id = i;
      }
    });
    return id < 0 ? null : [1, id];
  }
  if (selected === 2 && camera.x <= 310) return null;
  if (x > 640 && x < 795 && y > 55 && y < 150) return [5];
  if (y > 395 && camera.z < 1.25) {
    if (x > 900 && x < 1100) return [6];
    if (x > 360 && x < 755) return [x < 485 ? 3 : x < 620 ? 5 : 6];
  }
  if (x > 826 && x < 1177 && y > 40 && y < 390) return [7];
  if (x > 485 && x < 644 && y < 190) return [4];
  if (x > 358 && x < 783 && y > 154 && y < 391) return [y > 286 ? 5 : x > 555 ? 6 : 3];
  return null;
}
const pointers = new Map();
let originPoint, drag;
function span() {
  const [a, b] = pointers.values();
  return Math.hypot(a.x - b.x, a.y - b.y);
}
function pan(x, y) {
  cancelAnimationFrame(anim);
  camera.x = Math.max(0, Math.min(1200, camera.x + x / (base * camera.z)));
  camera.y = Math.max(0, Math.min(460, camera.y + y / (base * camera.z)));
  draw();
}
scene.onpointerdown = (e) => {
  scene.setPointerCapture(e.pointerId);
  originPoint = { x: e.offsetX, y: e.offsetY };
  pointers.set(e.pointerId, originPoint);
  drag = pointers.size > 1;
};
scene.onpointermove = (e) => {
  const x = e.offsetX,
    y = e.offsetY,
    p = pointers.get(e.pointerId);
  if (!p) {
    scene.style.cursor = hit(x, y) ? "pointer" : "grab";
    return;
  }
  const old = pointers.size === 2 ? span() : 0;
  pointers.set(e.pointerId, { x, y });
  if (old) {
    const [a, b] = pointers.values();
    zoom((a.x + b.x) / 2, (a.y + b.y) / 2, span() / old);
    return;
  }
  if (Math.hypot(x - originPoint.x, y - originPoint.y) > 4) drag = true;
  if (drag) pan(p.x - x, p.y - y);
};
scene.onpointercancel = (e) => pointers.delete(e.pointerId);
scene.onpointerup = (e) => {
  pointers.delete(e.pointerId);
  if (!drag) {
    const target = hit(e.offsetX, e.offsetY);
    if (target) go(...target);
  }
};
window.onkeydown = (e) => {
  if (e.target.matches("input,select")) return;
  if (e.key === "Escape") go(0);
  if (e.key === "+" || e.key === "=") $("plus").click();
  if (e.key === "-") $("minus").click();
  if (e.target === scene && e.key.startsWith("Arrow")) {
    e.preventDefault();
    pan(
      e.key === "ArrowRight" ? 70 : e.key === "ArrowLeft" ? -70 : 0,
      e.key === "ArrowDown" ? 70 : e.key === "ArrowUp" ? -70 : 0,
    );
  }
};
window.addEventListener("hashchange", route);
new ResizeObserver(resize).observe(scene);
resize();
route();
