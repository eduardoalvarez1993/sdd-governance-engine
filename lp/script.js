/* ─────────────────────────────────────────────
   SDD Engine — Landing Page Scripts
────────────────────────────────────────────── */

/* ── Hero Validation Graph ───────────────────
   Canvas-based animated pipeline visualization
──────────────────────────────────────────── */
class ValidationGraph {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.dpr = window.devicePixelRatio || 1;
    this.particles = [];
    this.frame = 0;
    this.nodes = this.buildNodes();
    this.edges = this.buildEdges();
    this.nodeStates = {};
    this.nodes.forEach(n => { this.nodeStates[n.id] = { visible: 0, pulse: 0 }; });
    this.resize();
    window.addEventListener('resize', () => this.resize());
    this.scheduleActivation();
    this.loop();
  }

  buildNodes() {
    return [
      {
        id: 'spec',
        label: 'payment-api.sdd.yaml',
        sublabel: 'spec_type: api · strict',
        x: 0.12, y: 0.14,
        type: 'input',
        w: 190, h: 46,
      },
      {
        id: 'parser',
        label: 'Parser',
        sublabel: 'YAML → IR',
        x: 0.12, y: 0.36,
        type: 'engine',
        w: 130, h: 42,
      },
      {
        id: 'normalizer',
        label: 'Normalizer',
        sublabel: 'schemas · rules · deps',
        x: 0.44, y: 0.36,
        type: 'engine',
        w: 150, h: 42,
      },
      {
        id: 'rules',
        label: 'Rule Engine',
        sublabel: '47 active rules',
        x: 0.76, y: 0.36,
        type: 'engine',
        w: 140, h: 42,
      },
      {
        id: 'crossval',
        label: 'Cross Validator',
        sublabel: 'dependency graph',
        x: 0.76, y: 0.60,
        type: 'engine',
        w: 140, h: 42,
      },
      {
        id: 'f1',
        label: '● HIGH',
        sublabel: 'required_field_not_declared',
        x: 0.28, y: 0.68,
        type: 'finding-high',
        w: 190, h: 42,
      },
      {
        id: 'f2',
        label: '● MEDIUM',
        sublabel: 'ambiguous_contract_behavior',
        x: 0.55, y: 0.82,
        type: 'finding-med',
        w: 200, h: 42,
      },
      {
        id: 'gate',
        label: 'GATE · BLOCKED',
        sublabel: '2 blocking findings',
        x: 0.85, y: 0.82,
        type: 'gate',
        w: 160, h: 46,
      },
    ];
  }

  buildEdges() {
    return [
      { from: 'spec',      to: 'parser',    delay: 60 },
      { from: 'parser',    to: 'normalizer', delay: 90 },
      { from: 'normalizer',to: 'rules',     delay: 120 },
      { from: 'rules',     to: 'crossval',  delay: 150 },
      { from: 'rules',     to: 'f1',        delay: 180 },
      { from: 'crossval',  to: 'f2',        delay: 210 },
      { from: 'f1',        to: 'gate',      delay: 240 },
      { from: 'f2',        to: 'gate',      delay: 260 },
    ];
  }

  scheduleActivation() {
    const order = ['spec','parser','normalizer','rules','crossval','f1','f2','gate'];
    order.forEach((id, i) => {
      setTimeout(() => {
        this.nodeStates[id].visible = 1;
        this.nodeStates[id].pulse = 1;
        setTimeout(() => { this.nodeStates[id].pulse = 0; }, 600);
      }, 300 + i * 280);
    });
  }

  resize() {
    const rect = this.canvas.getBoundingClientRect();
    this.w = rect.width;
    this.h = rect.height;
    this.canvas.width  = this.w * this.dpr;
    this.canvas.height = this.h * this.dpr;
    this.ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
  }

  nodePos(id) {
    const n = this.nodes.find(x => x.id === id);
    return { x: n.x * this.w, y: n.y * this.h };
  }

  drawEdge(e) {
    const s = this.nodeStates[e.from];
    const alpha = s ? Math.min(s.visible * 0.6, 0.35) : 0;
    if (alpha <= 0) return;

    const f = this.nodePos(e.from);
    const t = this.nodePos(e.to);
    const ctx = this.ctx;

    ctx.save();
    ctx.beginPath();
    ctx.setLineDash([3, 7]);
    ctx.lineWidth = 1;
    ctx.strokeStyle = `rgba(78,126,248,${alpha})`;

    const mx = (f.x + t.x) / 2;
    const my = (f.y + t.y) / 2;

    ctx.moveTo(f.x, f.y);
    ctx.quadraticCurveTo(mx, f.y, t.x, t.y);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }

  drawNode(n) {
    const state = this.nodeStates[n.id];
    const alpha = state ? Math.min(state.visible, 1) : 0;
    if (alpha <= 0) return;

    const cx = n.x * this.w;
    const cy = n.y * this.h;
    const hw = n.w / 2;
    const hh = n.h / 2;
    const ctx = this.ctx;

    ctx.save();
    ctx.globalAlpha = alpha;

    const r = 6;
    const x0 = cx - hw, y0 = cy - hh;

    ctx.beginPath();
    ctx.roundRect(x0, y0, n.w, n.h, r);

    let fillColor, strokeColor;

    if (n.type === 'gate') {
      fillColor   = 'rgba(224,84,84,0.1)';
      strokeColor = 'rgba(224,84,84,0.4)';
    } else if (n.type === 'finding-high') {
      fillColor   = 'rgba(224,84,84,0.07)';
      strokeColor = 'rgba(224,84,84,0.3)';
    } else if (n.type === 'finding-med') {
      fillColor   = 'rgba(212,160,32,0.07)';
      strokeColor = 'rgba(212,160,32,0.3)';
    } else if (n.type === 'input') {
      fillColor   = 'rgba(78,126,248,0.07)';
      strokeColor = 'rgba(78,126,248,0.3)';
    } else {
      fillColor   = 'rgba(20,20,26,0.92)';
      strokeColor = 'rgba(50,50,60,0.8)';
    }

    if (state.pulse) {
      ctx.shadowColor = strokeColor;
      ctx.shadowBlur = 12;
    }

    ctx.fillStyle = fillColor;
    ctx.fill();
    ctx.lineWidth = 1;
    ctx.strokeStyle = strokeColor;
    ctx.stroke();
    ctx.shadowBlur = 0;

    let labelColor;
    if (n.type === 'gate')          labelColor = '#f07070';
    else if (n.type === 'finding-high') labelColor = '#f09090';
    else if (n.type === 'finding-med')  labelColor = '#d4b040';
    else if (n.type === 'input')        labelColor = '#7baaf7';
    else                                labelColor = '#d0d0e0';

    ctx.font = `500 11px "JetBrains Mono", monospace`;
    ctx.fillStyle = labelColor;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    const hasSubLabel = !!n.sublabel;
    const labelY = hasSubLabel ? cy - 7 : cy;
    ctx.fillText(n.label, cx, labelY);

    if (hasSubLabel) {
      ctx.font = `400 9.5px "JetBrains Mono", monospace`;
      ctx.fillStyle = 'rgba(100,100,120,0.75)';
      ctx.fillText(n.sublabel, cx, cy + 9);
    }

    ctx.restore();
  }

  spawnParticle() {
    const activeEdges = this.edges.filter(e => {
      return this.nodeStates[e.from] && this.nodeStates[e.from].visible > 0.5;
    });
    if (!activeEdges.length) return;
    const e = activeEdges[Math.floor(Math.random() * activeEdges.length)];
    this.particles.push({ from: e.from, to: e.to, t: 0, speed: 0.004 + Math.random() * 0.004 });
  }

  drawParticle(p) {
    const f = this.nodePos(p.from);
    const t = this.nodePos(p.to);

    const mx = (f.x + t.x) / 2;
    const my = (f.y + t.y) / 2;

    const t1 = p.t;
    const t2 = p.t;
    const ix = (1-t1)*(1-t1)*f.x + 2*(1-t1)*t1*mx + t1*t1*t.x;
    const iy = (1-t2)*(1-t2)*f.y + 2*(1-t2)*t2*f.y + t2*t2*t.y;

    this.ctx.beginPath();
    this.ctx.arc(ix, iy, 2.5, 0, Math.PI * 2);
    this.ctx.fillStyle = 'rgba(78,126,248,0.85)';
    this.ctx.fill();
  }

  loop() {
    this.frame++;
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.w, this.h);

    this.edges.forEach(e => this.drawEdge(e));

    if (this.frame % 45 === 0) this.spawnParticle();
    this.particles = this.particles.filter(p => {
      p.t += p.speed;
      if (p.t < 1) { this.drawParticle(p); return true; }
      return false;
    });

    this.nodes.forEach(n => this.drawNode(n));

    Object.keys(this.nodeStates).forEach(id => {
      const s = this.nodeStates[id];
      if (s.visible > 0 && s.visible < 1) s.visible = Math.min(s.visible + 0.04, 1);
    });

    requestAnimationFrame(() => this.loop());
  }
}

/* ── Intersection Observer: reveal on scroll ── */
function initReveal() {
  const io = new IntersectionObserver(
    entries => entries.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('visible'); io.unobserve(e.target); }
    }),
    { threshold: 0.12 }
  );
  document.querySelectorAll('.fade-up, .pipeline-step').forEach(el => io.observe(el));
}

/* ── Score bars animate on scroll ─────────── */
function initScoreBars() {
  const io = new IntersectionObserver(
    entries => entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.querySelectorAll('.score-fill[data-width]').forEach(bar => {
          const w = bar.getAttribute('data-width');
          setTimeout(() => { bar.style.width = w; }, 100);
        });
        io.unobserve(e.target);
      }
    }),
    { threshold: 0.2 }
  );
  const section = document.querySelector('.readiness');
  if (section) io.observe(section);
}

/* ── Pipeline step stagger ─────────────────── */
function initPipelineStagger() {
  const io = new IntersectionObserver(
    entries => entries.forEach(e => {
      if (e.isIntersecting) {
        const steps = document.querySelectorAll('.pipeline-step');
        steps.forEach((step, i) => {
          setTimeout(() => step.classList.add('visible'), i * 100);
        });
        io.unobserve(e.target);
      }
    }),
    { threshold: 0.05 }
  );
  const section = document.querySelector('.pipeline');
  if (section) io.observe(section);
}

/* ── Nav active section highlight ──────────── */
function initNavHighlight() {
  const links = document.querySelectorAll('.nav-links a[href^="#"]');
  const sections = Array.from(links).map(l => document.querySelector(l.getAttribute('href'))).filter(Boolean);

  const io = new IntersectionObserver(
    entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          links.forEach(l => l.classList.remove('active'));
          const active = document.querySelector(`.nav-links a[href="#${e.target.id}"]`);
          if (active) active.classList.add('active');
        }
      });
    },
    { rootMargin: '-40% 0px -55% 0px' }
  );

  sections.forEach(s => io.observe(s));
}

/* ── Boot ───────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  const canvas = document.getElementById('validation-graph');
  if (canvas) new ValidationGraph(canvas);

  initReveal();
  initScoreBars();
  initPipelineStagger();
  initNavHighlight();
});
