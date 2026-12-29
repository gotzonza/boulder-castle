// The castle's face, the crowd that climbs him and the tide that rises with the page. No libraries, nothing is saved, nothing is sent.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), rnd = (a, b) => a + Math.random() * (b - a);

  // ---------------------------------------------------------------- his face. The numbers are those of the game:
  // upper lid, cheek, slope, pupil, brow height, brow turn, mouth open, smile, width, tongue, teeth, stretch
  const MOOD = {
    calm: [.55, .08, 0, .42, 0, 0, .06, .45, .72, 0, 0, 0], sly: [.12, .3, -.12, .4, -.1, -.12, .08, .85, .8, 0, 0, -.02],
    aim: [.32, .25, -.38, .38, -.2, -.36, .16, .6, .85, 0, 1, -.05], laugh: [.35, .95, 0, .44, .25, .12, .85, 1, 1, 0, 1, .06],
    wow: [1.1, 0, 0, .27, .55, .08, .72, -.1, .5, 0, 0, .1], worry: [.75, 0, .3, .34, .15, .34, .12, -.6, .7, 0, 0, .02],
    fear: [1.1, 0, .2, .2, .42, .5, .62, -.75, .95, 0, 1, .08], phew: [-.3, .2, .3, .42, .1, .3, .3, .3, .4, 0, 0, -.07]
  };
  class Face {
    constructor(svg) {
      const q = s => svg.querySelector(s), all = s => [...svg.querySelectorAll(s)];
      Object.assign(this, { svg, head: q('.head'), balls: all('.ball'), iris: all('.iris'), pupils: all('.pupil'), glints: all('.glint'), lids: all('.lid'), cheeks: all('.cheek'), brows: all('.brow'), lips: all('.lips'), teeth: q('.teeth'), tongue: q('.tongue') });
      this.now = [...MOOD.worry]; this.v = this.now.map(() => 0); this.mood = 'worry'; this.until = 0; this.gx = 0; this.gy = .1; this.see = null; this.blink = 2; this.t = Math.random() * 9; this.seen = true;
      new IntersectionObserver(e => { this.seen = e[0].isIntersecting; }).observe(svg);
    }
    say(m, s) { this.said = m; this.until = this.t + s; }
    step(dt) {
      this.t += dt; const m = this.t < this.until ? this.said : this.mood, to = MOOD[m], n = this.now;
      const d = Math.min(dt, .034);
      for (let k = 0; k < 12; k++) { this.v[k] += ((to[k] - n[k]) * 260 - this.v[k] * (k === 11 ? 11 : 19)) * d; n[k] += this.v[k] * d; }   // springs: every change goes a little too far
      this.blink -= dt; const shut = this.blink < 0 && m !== 'fear'; if (this.blink < -.11) this.blink = rnd(1.6, 4.5);
      let x = Math.sin(this.t * .7) * .3, y = .12;
      if (this.see) { const b = this.svg.getBoundingClientRect(), vb = this.svg.viewBox.baseVal, k = b.width / vb.width; const dx = this.see[0] - (b.left + (1100 - vb.x) * k), dy = this.see[1] - (b.top + (870 - vb.y) * k), l = Math.max(Math.hypot(dx, dy), 90); x = dx / l * .62; y = dy / l * .55; }
      this.gx += (x - this.gx) * Math.min(dt * 13, 1); this.gy += (y - this.gy) * Math.min(dt * 13, 1);
      this.draw(shut, m === 'fear' ? 2.5 : 0, m === 'laugh' || m === 'fear' ? .1 * Math.sin(this.t * 26) : 0);
    }
    draw(shut = false, shake = 0, chatter = 0) {
      const [open, cheek, slope, pupil, by, bt, mo, smile, wide, , teeth, tall] = this.now, r = Math.max(pupil, .1) * 74;
      for (let k = 0; k < 2; k++) {
        const s = k ? 1 : -1;
        this.balls[k].setAttribute('transform', `translate(${this.gx * 52 + rnd(-shake, shake)} ${this.gy * 52 + rnd(-shake, shake)})`);
        this.iris[k].setAttribute('r', r); this.pupils[k].setAttribute('r', r * .66); this.glints[k].setAttribute('r', r * .24); this.glints[k].setAttribute('cx', -r * .28); this.glints[k].setAttribute('cy', -r * .3);
        const y = -(shut ? -.95 : open) * 74, t = slope * 60;      // above 0 the outer end falls: sad; below, angry
        this.lids[k].setAttribute('d', `M-80-100H80V${y + (s > 0 ? t : -t)}Q0 ${y - 16}-80 ${y + (s > 0 ? -t : t)}Z`);
        const c = 82 - clamp(cheek, 0, 1) * 78; this.cheeks[k].setAttribute('d', `M-80 100H80V${c + 10}Q0 ${c - 22}-80 ${c + 10}Z`);
        this.brows[k].setAttribute('transform', `translate(${1100 + s * 92} ${771 - by * 58}) rotate(${s * bt * 57})`);
      }
      const w = clamp(wide, .2, 1) * 106, o = Math.max(mo + chatter, 0) * 118, e = -smile * 26, a = smile * 26 - o * .45, b = a + o * 1.75 + 5;
      const d = `M${-w} ${e}Q0 ${a * 1.5 - e * .5} ${w} ${e}Q${w * .8} ${b * 1.25} 0 ${b}Q${-w * .8} ${b * 1.25}${-w} ${e}Z`;
      for (const l of this.lips) l.setAttribute('d', d);
      const top = a * .75 + e * .25; this.teeth.setAttribute('d', teeth > .5 && o > 12 ? `M-120-90H120V${top + Math.min(o * .42, 26)}H-120Z` : 'M0 0'); this.tongue.setAttribute('cy', b + 14); this.tongue.setAttribute('rx', w * .55);
      this.head.setAttribute('transform', `translate(1100 1194) rotate(${this.gx * 3.4}) scale(${1 - tall * .7} ${1 + tall}) translate(-1100 -1194)`);
    }
  }
  const faces = [...document.querySelectorAll('[data-castle]')].map(s => new Face(s));
  if (!faces.length) return;

  // ---------------------------------------------------------------- the tide of the page
  const tide = document.querySelector('.tide'), foot = document.querySelector('footer');
  let end = 1, asked = false;
  const rise = () => {
    asked = false; if (!tide) return;
    const h = innerHeight, all = document.documentElement.scrollHeight - h, y = scrollY, tall = tide.offsetHeight;
    const up = clamp((y - h * .55) / Math.max(all - h * .9, 1), 0, 1), arrived = foot.getBoundingClientRect().top < h - tall * .45;
    tide.classList.toggle('home', arrived);      // at the end it stays there, over the footer
    if (arrived) { tide.style.setProperty('--foot', foot.offsetHeight - tall * .62 + 'px'); tide.style.setProperty('--t', '0px'); }
    else tide.style.setProperty('--t', y < h * .5 ? '110%' : 100 - (12 + up * 20) + '%');
    tide.style.setProperty('--x', (still.matches ? 0 : -y * .12) + 'px');
  };
  document.body.style.position = 'relative';
  const ask = () => { if (!asked) { asked = true; requestAnimationFrame(rise); } };
  if (tide) { addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); rise(); }

  // ---------------------------------------------------------------- the crowd
  const box = document.getElementById('crowd'), stage = document.getElementById('stage'), me = faces[0];
  let crowd = null;
  if (box) {
    const g = box.getContext('2d'), pic = n => { const i = new Image(); i.src = box.dataset.img + n + '.webp'; return i; };
    const sheet = pic('bugs'), rocks = [pic('arm-boulder'), pic('arm-boulder'), pic('arm-cow'), pic('arm-boulder'), pic('arm-bomb')];
    const BITS = ['#7a4fd0', '#f6e7c8', '#ffcf3a', '#c9502f', '#8a55ea'];
    let W = 0, H = 0, cw = 0, cx = 0, floor = 0, z = 0, slots = [], bugs = [], bits = [], shot = [], idle = 0, thrown = 0, seen = true;

    const lay = () => {
      const s = stage.getBoundingClientRect(), c = me.svg.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
      W = s.width; H = s.height; box.width = W * dpr; box.height = H * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0);
      cw = c.width; cx = c.left - s.left + cw / 2; floor = c.bottom - s.top - cw * .012; z = cw * .108; slots = [];
      const dx = z * .5, dy = z * .4, half = cw * .4;
      for (let x = -half, i = 0; x <= half; x += dx, i++) {
        const tall = cw * .36 * Math.pow(Math.cos(x / half * Math.PI / 2), .8) + dy;
        for (let y = 0; y < tall; y += dy) slots.push({ x: cx + x + (Math.round(y / dy) % 2) * dx * .5 + rnd(-4, 4), y: y + rnd(-3, 3), o: y + Math.abs(x) * .22 + rnd(0, dy * 2) });
      }
      slots.sort((a, b) => a.o - b.o);
      while (bugs.length < slots.length) bugs.push(born(bugs.length, true));
      bugs.length = slots.length; bugs.forEach((b, i) => { b.s = slots[i]; if (still.matches) { b.x = b.s.x; b.h = b.s.y; b.m = 2; } });
      if (still.matches) paint();
    };
    // m: 0 runs, 1 climbs, 2 holds on, 3 flies
    const born = (i, first) => { const side = Math.random() < .5 ? -1 : 1; return { x: side < 0 ? rnd(-220, -50) - (first ? i * 5 : 0) : W + rnd(50, 220) + (first ? i * 5 : 0), h: rnd(-6, 4), m: 0, p: Math.random() * 9, v: rnd(.24, .36), look: Math.random() < .2 ? (Math.random() * 3 | 0) : 3 + (Math.random() * 3 | 0), a: 0, s: slots[i] }; };

    const toss = (x, y) => {
      const t = rocks[thrown++ % rocks.length]; shot.push({ i: t, x0: cx, y0: floor - cw * .47, x, y, t: 0 }); idle = 0; me.say('aim', .35);
      if (still.matches) { hit(x, y); shot = []; bugs.forEach((b, i) => { if (b.m === 3) { b.m = 2; b.gone = true; } }); paint(); me.now = [...MOOD.laugh]; me.draw(); }
    };
    const hit = (x, y) => {
      const r = z * 1.75; let n = 0;
      for (const b of bugs) { const dx = b.x - x, dy = floor - b.h - z * .35 - y, l = Math.hypot(dx, dy); if (b.m < 3 && l < r) { const k = 1.25 - l / r * .7; b.m = 3; b.vx = (dx / (l + 8) * 1.0 + rnd(-.35, .35)) * cw * k; b.vy = rnd(.75, 1.5) * cw * k * .9; b.va = rnd(-11, 11); b.look = 6 + (Math.random() * 2 | 0); n++; } }
      for (const b of bugs) if (b.m === 2 && Math.abs(b.x - x) < r && floor - b.h < y) b.m = 1;      // what was on top comes down
      if (!still.matches) for (let k = 0; k < 16 + n; k++) bits.push({ x, y, vx: rnd(-.6, .6) * cw, vy: rnd(.1, .9) * cw, a: rnd(0, 6), va: rnd(-9, 9), t: rnd(.6, 1.3), c: BITS[k % 5], w: rnd(5, 13) });
      if (n > 5) me.say('laugh', 1.1); else if (n) me.say('sly', .8); else me.say('worry', .8);
    };

    const step = dt => {
      const v = cw * dt; idle += dt; let up = 0;
      for (const b of bugs) {
        b.p += dt;
        if (b.m === 0) { const d = b.s.x - b.x; b.x += Math.sign(d) * Math.min(Math.abs(d), v * b.v); b.h = Math.abs(Math.sin(b.p * 11)) * z * .08; if (Math.abs(d) < 2) b.m = 1; }
        else if (b.m === 1) { const d = b.s.y - b.h; b.h += clamp(d, -v * 1.1, v * .2); if (Math.abs(d) < 1) b.m = 2; }
        else if (b.m === 2) up++;
        else { b.x += b.vx * dt; b.h += b.vy * dt; b.vy -= cw * 3 * dt; b.a += b.va * dt; if (b.h < -z * 2.5) { Object.assign(b, born(0, false), { s: b.s }); } }
      }
      for (const s of shot) { s.t += dt / .42; if (s.t >= 1) hit(s.x, s.y); } shot = shot.filter(s => s.t < 1);
      for (const b of bits) { b.x += b.vx * dt; b.y -= b.vy * dt; b.vy -= cw * 2 * dt; b.vx *= .985; b.a += b.va * dt; b.t -= dt; } bits = bits.filter(b => b.t > 0);
      const full = up / bugs.length; me.mood = full > .72 ? 'fear' : full > .3 ? 'worry' : full > .1 ? 'calm' : 'sly';
      if (idle > 5 && full > .8) toss(cx + rnd(-.14, .14) * cw, floor - rnd(.12, .3) * cw);      // nobody helps: he does it himself
    };
    const put = b => {
      if (b.gone || b.m === 0 && b.x < -z || b.x > W + z) return;
      const j = b.m === 2 ? Math.sin(b.p * 5) * .07 : b.m === 0 ? Math.sin(b.p * 11) * .12 : b.a;
      g.save(); g.translate(b.x, floor - b.h - z * .42); g.rotate(j); g.drawImage(sheet, b.look * 160, 0, 160, 160, -z * .72, -z * .72, z * 1.44, z * 1.44); g.restore();
    };
    const paint = () => {
      g.clearRect(0, 0, W, H); const live = bugs.filter(b => b.m !== 3).sort((a, b) => b.h - a.h); live.forEach(put); bugs.forEach(b => b.m === 3 && put(b));
      for (const s of shot) { const t = s.t, x = s.x0 + (s.x - s.x0) * t, y = s.y0 + (s.y - s.y0) * t - Math.sin(t * Math.PI) * cw * .16, k = z * (1 + Math.sin(t * Math.PI) * .7); g.save(); g.translate(x, y); g.rotate(t * 7); if (s.i.complete && s.i.naturalWidth) { const q = s.i.naturalHeight / s.i.naturalWidth; g.drawImage(s.i, -k / 2, -k * q / 2, k, k * q); } g.restore(); }
      for (const b of bits) { g.save(); g.translate(b.x, b.y); g.rotate(b.a); g.scale(1, Math.cos(b.a * 1.7)); g.fillStyle = b.c; g.fillRect(-b.w / 2, -b.w / 3, b.w, b.w * .66); g.restore(); }
    };

    const aim = e => { if (e.target.closest('a,button,summary,.tongues,.badge')) return; const r = stage.getBoundingClientRect(), y = Math.min(e.clientY - r.top, floor); toss(e.clientX - r.left, y); me.see = [e.clientX, e.clientY]; };
    stage.addEventListener('click', aim);
    document.getElementById('throw').addEventListener('click', () => {
      const top = bugs.filter(b => b.m === 2 && !b.gone).sort((a, b) => b.h - a.h)[0] || bugs.find(b => b.m < 3 && b.x > 0 && b.x < W);
      const r = stage.getBoundingClientRect(), x = top ? top.x : cx, y = top ? floor - top.h : floor; me.see = [r.left + x, r.top + y]; toss(x, y);
    });
    document.querySelector('.keys').hidden = false;
    new IntersectionObserver(e => { seen = e[0].isIntersecting; }).observe(stage);
    let wait; new ResizeObserver(() => { clearTimeout(wait); wait = setTimeout(lay, 60); }).observe(stage);
    sheet.decode().then(() => { lay(); if (still.matches) paint(); }).catch(() => {});
    crowd = dt => { if (seen && slots.length) { step(dt); paint(); } };
  }

  // ---------------------------------------------------------------- the film: silent, and only while it is in sight. Whoever stops it, stops it for good
  const film = document.querySelector('.film video');
  if (film && !still.matches && !navigator.connection?.saveData) {
    let ours = false, theirs = false;
    film.addEventListener('pause', () => { if (!ours && !film.ended) theirs = true; ours = false; });
    film.addEventListener('play', () => { theirs = false; });
    new IntersectionObserver(e => {
      if (e[0].isIntersecting) { if (!theirs && film.paused) film.play().catch(() => {}); }
      else if (!film.paused) { ours = true; film.pause(); }
    }, { threshold: .35 }).observe(film);
  }

  // ---------------------------------------------------------------- the clock
  addEventListener('pointermove', e => { for (const f of faces) f.see = [e.clientX, e.clientY]; }, { passive: true });
  if (faces[1]) faces[1].mood = 'fear';
  document.querySelector('.end')?.addEventListener('click', () => faces[1]?.say('wow', 1));
  const menu = document.querySelector('.tongues');
  if (menu) { addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; }); addEventListener('keydown', e => { if (e.key === 'Escape' && menu.open) { menu.open = false; menu.firstElementChild.focus(); } }); }
  faces.forEach(f => f.draw());
  let was = 0;
  const tick = t => { const dt = Math.min((t - was) / 1000, .05); was = t; if (crowd) crowd(dt); for (const f of faces) if (f.seen) f.step(dt); requestAnimationFrame(tick); };
  if (!still.matches) requestAnimationFrame(tick);
})();
