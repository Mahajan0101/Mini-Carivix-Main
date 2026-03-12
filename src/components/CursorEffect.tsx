import { useEffect, useRef } from 'react';

// ─── Theme-aware colours ────────────────────────────────────────────────────
const DARK_COLORS = [
  '#14b8a6', '#0ea5e9', '#2dd4bf', '#38bdf8',
  '#5eead4', '#7dd3fc', '#06b6d4', '#22d3ee',
  '#99f6e4', '#bae6fd', '#0d9488', '#0284c7',
];
// Intense, vibrant CARIVIX-branded tones for light backgrounds
const LIGHT_COLORS = [
  '#0d9488', '#0284c7', '#0891b2', '#2563eb',
  '#059669', '#4f46e5', '#10b981', '#3b82f6',
  '#14b8a6', '#0ea5e9', '#06b6d4', '#4338ca',
];

// ─── Formation builders ─────────────────────────────────────────────────────
type FormationName = 'innerRing' | 'outerRing' | 'hexGrid' | 'nestedRings' | 'filledOrbit' | 'doubleOrbit' | 'constellation' | 'vortex';

function buildFormation(name: FormationName, count: number, vw: number, vh: number): Array<{ angle: number; radius: number }> {
  // Quarter to half the viewport — spread far
  const near  = Math.min(vw, vh) * 0.18;   // ~130px on 720px height
  const mid   = Math.min(vw, vh) * 0.32;
  const far   = Math.min(vw, vh) * 0.46;
  const max   = Math.min(vw, vh) * 0.55;   // ~400px on 720px height => nearly half screen

  const pts: Array<{ angle: number; radius: number }> = [];
  for (let i = 0; i < count; i++) {
    const t = i / count;
    switch (name) {
      case 'innerRing':
        pts.push({ angle: t * Math.PI * 2, radius: near + Math.random() * (mid - near) * 0.4 });
        break;
      case 'outerRing':
        pts.push({ angle: t * Math.PI * 2, radius: far + Math.random() * (max - far) });
        break;
      case 'nestedRings': {
        const ring = i % 3;
        const radius = [near, mid, far][ring] + Math.random() * 20;
        pts.push({ angle: (i / (count / 3)) * Math.PI * 2, radius });
        break;
      }
      case 'hexGrid': {
        const ring = Math.floor(i / (count / 4));
        const sides = 6;
        const angle = (i / count) * Math.PI * 2;
        const radius = near + ring * (max - near) / 3;
        const snap = Math.round(angle / (Math.PI * 2 / sides)) * (Math.PI * 2 / sides);
        pts.push({ angle: snap + (angle - snap) * 0.2, radius: radius + Math.random() * 15 });
        break;
      }
      case 'filledOrbit': {
        // A solid-ish disk/ring
        const radius = near + Math.random() * (far - near);
        pts.push({ angle: Math.random() * Math.PI * 2, radius });
        break;
      }
      case 'doubleOrbit': {
        const angle = t * Math.PI * 2;
        const radius = i < count / 2 ? mid : far;
        pts.push({ angle, radius: radius + Math.sin(angle * 4) * 30 });
        break;
      }
      case 'constellation': {
        // Clusters of dots
        const cluster = Math.floor(i / (count / 8));
        const clusterAngle = (cluster / 8) * Math.PI * 2;
        const clusterRadius = mid + (cluster % 2) * (far - mid);
        pts.push({ 
          angle: clusterAngle + (Math.random() - 0.5) * 0.5, 
          radius: clusterRadius + (Math.random() - 0.5) * 60 
        });
        break;
      }
      case 'vortex': {
        const angle = t * Math.PI * 10;
        const radius = near + Math.pow(t, 0.5) * (max - near);
        pts.push({ angle, radius });
        break;
      }
    }
  }
  return pts;
}

const FORMATION_SEQUENCE: FormationName[] = [
  'nestedRings', 'hexGrid', 'filledOrbit', 'innerRing', 'doubleOrbit', 'vortex', 'constellation', 'outerRing'
];
const FORMATION_DURATION = 3.5; // seconds between formation switches
const TOTAL = 400;

// ─── Shape drawing ──────────────────────────────────────────────────────────
const SHAPES = ['star4', 'star5', 'star6', 'diamond', 'triangle', 'square', 'cross', 'pentagon', 'circle'] as const;
type Shape = typeof SHAPES[number];

function drawStar(ctx: CanvasRenderingContext2D, cx: number, cy: number, r: number, pts: number, morph: number) {
  const inner = r * (0.35 + morph * 0.25);
  const step = Math.PI / pts;
  ctx.beginPath();
  for (let i = 0; i < pts * 2; i++) {
    const rad = i % 2 === 0 ? r : inner;
    const ang = i * step - Math.PI / 2;
    if (i === 0) ctx.moveTo(cx + rad * Math.cos(ang), cy + rad * Math.sin(ang));
    else ctx.lineTo(cx + rad * Math.cos(ang), cy + rad * Math.sin(ang));
  }
  ctx.closePath();
}

function drawShape(ctx: CanvasRenderingContext2D, x: number, y: number, size: number, shape: Shape, morph: number) {
  ctx.beginPath();
  switch (shape) {
    case 'star4': drawStar(ctx, x, y, size, 4, morph); break;
    case 'star5': drawStar(ctx, x, y, size, 5, morph); break;
    case 'star6': drawStar(ctx, x, y, size, 6, morph); break;
    case 'diamond': {
      const h = size * (1.4 + morph * 0.8);
      ctx.moveTo(x, y - h); ctx.lineTo(x + size, y); ctx.lineTo(x, y + h); ctx.lineTo(x - size, y); ctx.closePath(); break;
    }
    case 'triangle': {
      const h = size * (1.5 + morph * 0.5);
      ctx.moveTo(x, y - h); ctx.lineTo(x + size, y + h * 0.6); ctx.lineTo(x - size, y + h * 0.6); ctx.closePath(); break;
    }
    case 'square': { const s = size * (1 + morph * 0.4); ctx.rect(x - s, y - s, s * 2, s * 2); break; }
    case 'cross': {
      const arm = size * 1.2, w = size * (0.35 + morph * 0.2);
      ctx.rect(x - w, y - arm, w * 2, arm * 2); ctx.rect(x - arm, y - w, arm * 2, w * 2); break;
    }
    case 'pentagon': {
      const r = size * (1 + morph * 0.3);
      for (let k = 0; k < 5; k++) {
        const a = (k / 5) * Math.PI * 2 - Math.PI / 2;
        if (k === 0) ctx.moveTo(x + r * Math.cos(a), y + r * Math.sin(a));
        else ctx.lineTo(x + r * Math.cos(a), y + r * Math.sin(a));
      }
      ctx.closePath(); break;
    }
    default: ctx.arc(x, y, size * (0.9 + morph * 0.2), 0, Math.PI * 2);
  }
}

// ─── Particle ───────────────────────────────────────────────────────────────
interface Particle {
  x: number; y: number;
  ease: number;
  size: number;
  color: string;
  alpha: number;
  shape: Shape;
  // current offset (what it's lerping toward)
  offsetAngle: number;
  offsetRadius: number;
  // target offset (new formation destination)
  targetAngle: number;
  targetRadius: number;
  // formation lerp speed
  formEase: number;
  phase: number; phaseSpeed: number;
}

interface CursorEffectProps {
  disabled?: boolean;
}

export default function CursorEffect({ disabled }: CursorEffectProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mouseRef = useRef({ x: window.innerWidth / 2, y: window.innerHeight / 2 });
  const particlesRef = useRef<Particle[]>([]);
  const rafRef = useRef<number>(0);
  const timeRef = useRef(0);
  const formationIdxRef = useRef(0);
  const lastSwitchRef = useRef(0);
  const isDarkRef = useRef(document.documentElement.classList.contains('dark'));

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const resize = () => { canvas.width = window.innerWidth; canvas.height = window.innerHeight; };
    resize();
    window.addEventListener('resize', resize);

    const onMove = (e: MouseEvent) => { mouseRef.current = { x: e.clientX, y: e.clientY }; };
    window.addEventListener('mousemove', onMove);

    // Track theme changes — also update canvas blend mode live
    const themeObserver = new MutationObserver(() => {
      isDarkRef.current = document.documentElement.classList.contains('dark');
      // screen=dark (glowing), normal=light (vibrant solid shapes)
      canvas.style.mixBlendMode = isDarkRef.current ? 'screen' : 'normal';
    });
    themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });

    // Set initial blend mode
    canvas.style.mixBlendMode = isDarkRef.current ? 'screen' : 'normal';

    // ─── Build initial particles ───────────────────────────────────────
    const initialFormation = buildFormation(FORMATION_SEQUENCE[0], TOTAL, window.innerWidth, window.innerHeight);
    particlesRef.current = initialFormation.map((pt, i) => {
      const t = i / TOTAL;
      const colors = isDarkRef.current ? DARK_COLORS : LIGHT_COLORS;
      return {
        x: mouseRef.current.x, y: mouseRef.current.y,
        ease: 0.13 + (1 - t) * 0.12,      // 0.13 – 0.25 (fast)
        size: Math.max(0.8, 4.5 - t * 3.2),
        color: colors[i % colors.length],
        alpha: 0.85 - t * 0.40,
        shape: SHAPES[Math.floor(Math.random() * SHAPES.length)],
        offsetAngle: pt.angle,
        offsetRadius: pt.radius,
        targetAngle: pt.angle,
        targetRadius: pt.radius,
        formEase: 0.04 + Math.random() * 0.04,   // speed at which they migrate to new formation
        phase: Math.random() * Math.PI * 2,
        phaseSpeed: 0.012 + Math.random() * 0.018,   // Slower morphing
      };
    });

    // ─── Formation switcher ────────────────────────────────────────────
    const switchFormation = () => {
      formationIdxRef.current = (formationIdxRef.current + 1) % FORMATION_SEQUENCE.length;
      const newPts = buildFormation(FORMATION_SEQUENCE[formationIdxRef.current], TOTAL, window.innerWidth, window.innerHeight);
      const particles = particlesRef.current;
      const colors = isDarkRef.current ? DARK_COLORS : LIGHT_COLORS;

      // Shuffle which particle goes to which formation slot for organic feel
      const shuffled = [...newPts].sort(() => Math.random() - 0.5);
      particles.forEach((p, i) => {
        p.targetAngle  = shuffled[i].angle;
        p.targetRadius = shuffled[i].radius;
        // Refresh color on switch
        p.color = colors[Math.floor(Math.random() * colors.length)];
      });
    };

    // ─── Render loop ───────────────────────────────────────────────────
    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      timeRef.current += 0.016;

      // Auto-switch formation
      if (timeRef.current - lastSwitchRef.current >= FORMATION_DURATION) {
        switchFormation();
        lastSwitchRef.current = timeRef.current;
      }

      const { x: mx, y: my } = mouseRef.current;

      for (const p of particlesRef.current) {
        // ① Lerp offset toward the new formation target (also breathes radius a bit)
        p.offsetAngle  += (p.targetAngle  - p.offsetAngle)  * p.formEase;
        p.offsetRadius += (p.targetRadius - p.offsetRadius) * p.formEase;

        // ② Add a slow breathing pulse to the radius so stable cloud still moves
        const breathe = Math.sin(timeRef.current * 0.6 + p.phase * 1.5) * 14;

        // ③ World-space target = cursor + formation offset + breathe
        const tx = mx + Math.cos(p.offsetAngle) * (p.offsetRadius + breathe);
        const ty = my + Math.sin(p.offsetAngle) * (p.offsetRadius + breathe);

        // ④ Fast lerp to cursor position
        p.x += (tx - p.x) * p.ease;
        p.y += (ty - p.y) * p.ease;

        // ⑤ Shape morph
        p.phase += p.phaseSpeed;
        const morph = (Math.sin(p.phase) + 1) / 2;

        ctx.save();
        // Light mode: full opacity solid shapes, no glow (multiply blend makes them visible)
        // Dark mode: semi-transparent with glow (screen blend makes them luminous)
        ctx.globalAlpha = isDarkRef.current
          ? p.alpha * (0.75 + morph * 0.25)
          : (p.alpha * 0.8) * (0.8 + morph * 0.2);  // clean vibrant particles in light mode
        ctx.fillStyle = p.color;
        if (isDarkRef.current) {
          ctx.shadowBlur = 10;
          ctx.shadowColor = p.color;
        } else {
          ctx.shadowBlur = 0;  // no glow in light mode — multiply blend handles visibility
        }
        drawShape(ctx, p.x, p.y, p.size, p.shape, morph);
        ctx.fill();
        ctx.restore();
      }

      // Central halo
      const grad = ctx.createRadialGradient(mx, my, 0, mx, my, 28);
      grad.addColorStop(0, isDarkRef.current ? 'rgba(20,184,166,0.20)' : 'rgba(15,118,110,0.25)');
      grad.addColorStop(1, 'rgba(14,165,233,0)');
      ctx.save();
      ctx.beginPath();
      ctx.arc(mx, my, 28, 0, Math.PI * 2);
      ctx.fillStyle = grad;
      ctx.fill();
      ctx.restore();

      rafRef.current = requestAnimationFrame(animate);
    };

    rafRef.current = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(rafRef.current);
      window.removeEventListener('resize', resize);
      window.removeEventListener('mousemove', onMove);
      themeObserver.disconnect();
    };
  }, [disabled]);

  if (disabled) return null;

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 pointer-events-none z-[9999]"
    />
  );
}
