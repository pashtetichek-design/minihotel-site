// Site animations: Motion (motion.dev) for reveals/scroll, anime.js for the running dog and paw trails.
import { animate as mAnimate, inView, scroll, stagger as mStagger, hover } from "motion";
import { animate, createTimeline, utils } from "animejs";

window.__fx = 1;
const RU = document.documentElement.lang === "ru";
const T = (uk, ru) => (RU ? ru : uk);
// How long the dog waits off-screen between runs, in ms [min, max]. Smaller = appears more often.
const DOG_PAUSE_PHONE = [5000, 10000];
const DOG_PAUSE_DESKTOP = [8000, 15000];
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ---------- booking dialog ---------- */
function booking() {
  const d = document.getElementById("book"), f = document.getElementById("bookf");
  if (!d || !f) return;
  const m = f.querySelector(".fmsg"), b = f.querySelector("[type=submit]");
  const open = (e) => { if (d.showModal) { e && e.preventDefault(); m.textContent = ""; d.showModal(); } };
  document.querySelectorAll('a[href="#book"]').forEach((a) => a.addEventListener("click", open));
  f.querySelector(".x").onclick = () => d.close();
  d.addEventListener("click", (e) => { if (e.target === d) d.close(); });
  f.addEventListener("submit", (e) => {
    e.preventDefault();
    if (!f.name.value.trim() || !/^[0-9 +()\-]{7,20}$/.test(f.phone.value.trim())) { m.textContent = T("Вкажіть ім'я і номер телефону.", "Укажите имя и номер телефона."); return; }
    b.disabled = true; m.textContent = T("Надсилаємо заявку…", "Отправляем заявку…");
    const fd = new FormData(f); fd.append("page", location.pathname);
    fetch("/send.php", { method: "POST", body: fd }).then((r) => r.json()).then((j) => {
      if (!j.ok) throw 0;
      m.textContent = T("Заявку надіслано. Ми передзвонимо найближчим часом.", "Заявка отправлена. Мы перезвоним в ближайшее время."); f.reset();
      if (window.gtag) gtag("event", "booking_sent");
    }).catch(() => { m.innerHTML = T("Заявка не надіслалась. Зателефонуйте нам: ", "Заявка не отправилась. Позвоните нам: ") + '<a href="tel:+380975741760">+38 097 574 17 60</a>'; })
      .finally(() => { b.disabled = false; });
  });
  window.__openBooking = open;
}

/* ---------- language switch: remember the choice ---------- */
document.querySelectorAll(".lang a[data-lang]").forEach((a) => a.addEventListener("click", () => { try { localStorage.setItem("lang", a.dataset.lang); } catch (e) {} }));

/* ---------- header ---------- */
function header() {
  const h = document.querySelector(".top");
  addEventListener("scroll", () => h.classList.toggle("scrolled", scrollY > 8), { passive: true });
}

/* ---------- Motion: reveals, hero, parallax, buttons ---------- */
function motionFx() {
  if (reduce) { document.querySelectorAll(".rv").forEach((el) => (el.style.opacity = 1)); return; }
  // hero entrance
  mAnimate(".hero-text > *", { opacity: [0, 1], y: [28, 0] }, { delay: mStagger(0.12), duration: 0.9, ease: [0.2, 0.7, 0.2, 1] });
  mAnimate(".mosaic", { opacity: [0, 1], scale: [0.96, 1] }, { duration: 1.4, delay: 0.25 });
  // section reveals, children staggered when marked
  inView(".rv", (el) => {
    const kids = el.matches("[data-stagger]") ? el.children : null;
    if (kids) {
      mAnimate(el, { opacity: 1 }, { duration: 0.01 });
      mAnimate(kids, { opacity: [0, 1], y: [30, 0] }, { delay: mStagger(0.08), type: "spring", stiffness: 120, damping: 18 });
    } else {
      mAnimate(el, { opacity: [0, 1], y: [30, 0] }, { type: "spring", stiffness: 110, damping: 20 });
    }
  }, { margin: "0px 0px -12% 0px" });
  // hero mosaic drifts with page scroll as well as on its own
  const mos = document.querySelector(".mosaic");
  if (mos) scroll(mAnimate(mos, { y: [0, 120] }, { ease: "linear" }), { target: document.querySelector(".hero"), offset: ["start start", "end start"] });
  // photos in service rows: gentle parallax
  document.querySelectorAll(".svc-img img").forEach((img) =>
    scroll(mAnimate(img, { y: [-24, 24] }, { ease: "linear" }), { target: img.parentElement, offset: ["start end", "end start"] }));
  // scroll progress bar
  const bar = document.querySelector(".progress");
  if (bar) scroll(mAnimate(bar, { scaleX: [0, 1] }, { ease: "linear" }));
  // springy buttons
  hover(".btn, .hcall", (el) => {
    mAnimate(el, { scale: 1.05 }, { type: "spring", stiffness: 400, damping: 15 });
    return () => mAnimate(el, { scale: 1 }, { type: "spring", stiffness: 400, damping: 20 });
  });
  // photo tiles tilt slightly toward the cursor
  hover(".g-grid img, .post img, .person img", (el) => {
    mAnimate(el, { scale: 1.04, rotate: utils.random(-1.5, 1.5, 1) }, { type: "spring", stiffness: 260, damping: 18 });
    return () => mAnimate(el, { scale: 1, rotate: 0 }, { type: "spring", stiffness: 260, damping: 22 });
  });
}

/* ---------- anime.js: paw dividers, stars ---------- */
function animeFx() {
  if (reduce) return;
  inView(".divider img", (img) => {
    animate(img, { clipPath: ["inset(0 100% 0 0)", "inset(0 0% 0 0)"], duration: 1800, ease: "inOutSine" });
  }, { margin: "0px 0px -10% 0px" });
  document.querySelectorAll(".sky i").forEach((s) => {
    animate(s, { opacity: [0.15, 1], scale: [0.6, 1.2], duration: utils.random(1400, 3200), delay: utils.random(0, 2500), loop: true, alternate: true, ease: "inOutSine" });
  });
  const orb = document.querySelector(".o-moon");
  if (orb) animate(orb, { y: [-8, 8], rotate: [-4, 4], duration: 3600, loop: true, alternate: true, ease: "inOutSine" });
}

/* ---------- the running dog ---------- */
function dog() {
  const wrap = document.getElementById("dog");
  if (!wrap || reduce) { if (wrap) wrap.remove(); return; }
  const svg = wrap.querySelector("svg"), bubble = wrap.querySelector(".bark");
  const legs = { fl: "#d-fl", fr: "#d-fr", bl: "#d-bl", br: "#d-br" };
  const small = matchMedia("(max-width: 700px)").matches;
  const W = () => innerWidth;
  let running = null, x = -140, dir = 1;

  // gallop cycle: legs swing in pairs, body bobs, tail and ear bounce
  const loopOpts = { duration: 190, loop: true, alternate: true, autoplay: false, ease: "inOutSine" };
  const gallop = [
    animate([legs.fl, legs.br], { rotate: [-32, 30], ...loopOpts }),
    animate([legs.fr, legs.bl], { rotate: [30, -32], ...loopOpts }),
    animate("#d-body", { y: [0, -4], ...loopOpts }),
    animate("#d-tail", { rotate: [-10, 22], ...loopOpts }),
    animate("#d-ear", { rotate: [0, -20], ...loopOpts }),
  ];
  const go = () => gallop.forEach((a) => a.play());
  const stop = () => gallop.forEach((a) => a.pause());
  const wag = animate("#d-tail", { rotate: [-25, 35], duration: 140, loop: true, alternate: true, autoplay: false, ease: "inOutSine" });
  const resetLegs = () => utils.set([legs.fl, legs.fr, legs.bl, legs.br, "#d-body", "#d-ear"], { rotate: 0, y: 0 });

  const flip = wrap.querySelector(".dog-j");
  function place() { wrap.style.transform = `translateX(${x}px)`; flip.style.transform = `scaleX(${dir})`; }
  function trail() {
    const p = document.createElement("span");
    p.className = "pawprint";
    p.style.left = (x + (dir > 0 ? 18 : 60)) + "px";
    p.style.transform = `rotate(${dir > 0 ? 90 : -90}deg)`;
    document.body.appendChild(p);
    animate(p, { opacity: [0.75, 0], duration: 2600, ease: "inQuad", onComplete: () => p.remove() });
  }

  function run(to, speed) {
    return new Promise((done) => {
      wag.pause(); go();
      const dist = Math.abs(to - x), dur = (dist / speed) * 1000;
      let step = 0;
      const o = { v: x };
      running = animate(o, {
        v: to, duration: dur, ease: "linear",
        onUpdate: () => { x = o.v; place(); if (++step % 14 === 0) trail(); },
        onComplete: () => { stop(); resetLegs(); running = null; done(); },
      });
    });
  }
  function sit(ms, talk) {
    return new Promise((done) => {
      wag.play();
      if (talk) {
        bubble.textContent = talk; bubble.hidden = false;
        animate(bubble, { opacity: [0, 1], y: [8, 0], scale: [0.8, 1], duration: 400, ease: "outBack" });
      }
      setTimeout(() => { wag.pause(); bubble.hidden = true; done(); }, ms);
    });
  }
  const lines = RU ? ["Гав! Забронируй мне номер 🐾", "Тут гуляют трижды в день!", "А звёзды говорят: вкусняшка близко", "Мяу? Нет, я пёс."]
    : ["Гав! Забронюй мені номер 🐾", "Тут гуляють тричі на день!", "А зірки кажуть: смаколик близько", "Мяу? Ні, я пес."];
  async function loop() {
    await new Promise((r) => setTimeout(r, 1500));
    while (true) {
      dir = Math.random() < 0.5 ? 1 : -1;
      x = dir > 0 ? -140 : W() + 40; place(); wrap.style.opacity = 1;
      const speed = small ? 170 : 240;
      if (Math.random() < 0.6) {
        const mid = W() * utils.random(0.3, 0.65, 2);
        await run(mid, speed);
        await sit(3200, utils.randomPick(lines));
      }
      await run(dir > 0 ? W() + 40 : -140, speed);
      wrap.style.opacity = 0;
      await new Promise((r) => setTimeout(r, utils.random(...(small ? DOG_PAUSE_PHONE : DOG_PAUSE_DESKTOP))));
    }
  }
  wrap.addEventListener("click", () => {
    animate(svg, { y: [0, -26, 0], duration: 500, ease: "outQuad" });
    if (window.__openBooking) setTimeout(() => window.__openBooking(), 350);
  });
  document.addEventListener("visibilitychange", () => { if (document.hidden && running) running.pause(); else if (running) running.play(); });
  loop();
}


/* ---------- more life ---------- */
function extras() {
  if (reduce) return;
  // hero paw chain: paws appear one after another
  const chain = document.querySelector(".hero-paws");
  if (chain) animate(chain, { clipPath: ["inset(0 100% 0 0)", "inset(0 0% 0 0)"], duration: 2200, delay: 300, ease: "steps(12)" });
  // hero facts pop in like badges
  mAnimate(".hero-facts li", { opacity: [0, 1], scale: [0.6, 1] }, { delay: mStagger(0.12, { startDelay: 0.9 }), type: "spring", stiffness: 300, damping: 14 });
  // headings: words rise one by one
  document.querySelectorAll("main h2").forEach((h) => {
    if (h.querySelector("*")) return;
    h.innerHTML = h.textContent.trim().split(/\s+/).map((w) => `<span class="w"><span>${w}</span></span>`).join(" ");
    inView(h, () => { mAnimate(h.querySelectorAll(".w > span"), { y: ["110%", "0%"] }, { delay: mStagger(0.07), duration: 0.7, ease: [0.2, 0.8, 0.2, 1] }); }, { margin: "0px 0px -10% 0px" });
  });
  // floating paws and hearts rising in the hero background
  const hero = document.querySelector(".hero");
  if (hero) {
    const layer = document.createElement("div"); layer.className = "floaters"; layer.setAttribute("aria-hidden", "true");
    hero.prepend(layer);
    const spawn = () => {
      if (document.hidden) return;
      const f = document.createElement("span");
      f.className = Math.random() < 0.3 ? "fl heart" : "fl paw";
      f.style.left = utils.random(2, 55) + "%";
      layer.appendChild(f);
      const sz = utils.random(14, 30);
      f.style.width = f.style.height = sz + "px";
      animate(f, { y: [0, -utils.random(260, 520)], x: utils.random(-40, 40), rotate: utils.random(-40, 40), opacity: [0, 0.55, 0],
        duration: utils.random(5000, 8000), ease: "outSine", onComplete: () => f.remove() });
    };
    setInterval(spawn, 1100);
  }
  // a cat peeks over the footer edge and blinks
  const cat = document.querySelector(".cat-peek");
  if (cat) {
    inView(cat.parentElement, () => {
      animate(cat, { y: [60, 0], duration: 900, ease: "outBack" });
      animate(cat.querySelectorAll(".eye"), { scaleY: [1, 0.1, 1], duration: 260, delay: 2400, loopDelay: 3200, loop: true, ease: "inOutSine" });
      animate(cat.querySelector(".ctail"), { rotate: [-12, 14], duration: 1400, loop: true, alternate: true, ease: "inOutSine" });
    });
  }
  // price rows light up one after another when the table appears
  inView(".price", (t) => { mAnimate(t.querySelectorAll("tr"), { opacity: [0, 1], x: [-20, 0] }, { delay: mStagger(0.1), duration: 0.5 }); });
}

/* ---------- spotlight that follows the cursor on cards ---------- */
function spotlight() {
  if (!matchMedia("(hover: hover)").matches) return;
  document.querySelectorAll(".why-list li,.svc,.person,.steps li,.o-list li,.post,.tiers,.c-book").forEach((el) => {
    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", (e.clientX - r.left) + "px");
      el.style.setProperty("--my", (e.clientY - r.top) + "px");
    });
  });
}

booking(); header(); motionFx(); animeFx(); dog(); extras(); spotlight();
