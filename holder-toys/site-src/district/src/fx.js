// Ambient effects drawn in world space: rain over Neon Alley, fireflies over
// Wild Ruins, rainbow sparks from the fountain, and the click marker.

import { pointInPoly } from './nav.js';

const RAINBOW = ['#ff3b5c', '#ff9b3b', '#ffe53b', '#4dff7a', '#3bc8ff', '#8a5bff'];

export class Effects {
  constructor(world) {
    this.world = world;
    this.rain = [];
    this.flies = [];
    this.sparks = [];
    this.marker = null;
    this.fountainBoost = 0;
  }

  zone(key) {
    return this.world.zones?.find((z) => z.key === key);
  }

  click(x, y, color = '#8ffcff') {
    this.marker = { x, y, t: 0, color };
  }

  update(dt, view) {
    const rainZone = this.zone('rain');
    if (rainZone) {
      const [x0, y0, x1, y1] = bbox(rainZone.points);
      const target = 160;
      while (this.rain.length < target) {
        this.rain.push({ x: x0 + Math.random() * (x1 - x0), y: y0 + Math.random() * (y1 - y0), v: 170 + Math.random() * 90, life: Math.random() });
      }
      for (const drop of this.rain) {
        drop.y += drop.v * dt;
        drop.x -= drop.v * 0.18 * dt;
        drop.life -= dt * 1.2;
        if (drop.life <= 0 || drop.y > y1) {
          drop.x = x0 + Math.random() * (x1 - x0);
          drop.y = y0 + Math.random() * (y1 - y0) * 0.6;
          drop.life = 0.4 + Math.random() * 0.8;
        }
        drop.on = pointInPoly(drop.x, drop.y, rainZone.points);
      }
    }

    const flyZone = this.zone('fireflies');
    if (flyZone) {
      const [x0, y0, x1, y1] = bbox(flyZone.points);
      while (this.flies.length < 46) {
        this.flies.push({ x: x0 + Math.random() * (x1 - x0), y: y0 + Math.random() * (y1 - y0), p: Math.random() * 10, s: 0.4 + Math.random() });
      }
      for (const fly of this.flies) {
        fly.p += dt * fly.s;
        fly.x += Math.cos(fly.p * 1.3) * 6 * dt;
        fly.y += Math.sin(fly.p * 0.9) * 5 * dt;
        fly.on = pointInPoly(fly.x, fly.y, flyZone.points);
      }
    }

    const fountain = this.world.fountain;
    if (fountain) {
      this.fountainBoost = Math.max(0, this.fountainBoost - dt * 0.4);
      const rate = 10 + this.fountainBoost * 60;
      if (Math.random() < rate * dt) {
        this.sparks.push({
          x: fountain.x + (Math.random() - 0.5) * 30,
          y: fountain.y,
          vx: (Math.random() - 0.5) * 20,
          vy: -30 - Math.random() * 40 - this.fountainBoost * 40,
          life: 1,
          color: RAINBOW[(Math.random() * RAINBOW.length) | 0],
        });
      }
    }
    for (const s of this.sparks) {
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      s.vy += 40 * dt;
      s.life -= dt * 0.9;
    }
    this.sparks = this.sparks.filter((s) => s.life > 0);

    if (this.marker) {
      this.marker.t += dt;
      if (this.marker.t > 0.6) this.marker = null;
    }
  }

  drawGround(ctx) {
    if (!this.marker) return;
    const { x, y, t, color } = this.marker;
    const r = Math.max(0, 4 + t * 16);
    ctx.globalAlpha = Math.max(0, 1 - t / 0.6);
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * 0.5, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.globalAlpha = 1;
  }

  drawAir(ctx, time) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = 'rgba(150, 210, 255, 0.35)';
    ctx.lineWidth = 0.8;
    ctx.beginPath();
    for (const d of this.rain) {
      if (!d.on) continue;
      ctx.moveTo(d.x, d.y);
      ctx.lineTo(d.x + 1.6, d.y - 7);
    }
    ctx.stroke();

    for (const f of this.flies) {
      if (!f.on) continue;
      const a = 0.35 + 0.65 * Math.max(0, Math.sin(time * 2 + f.p * 3));
      ctx.fillStyle = `rgba(210, 255, 120, ${a * 0.25})`;
      ctx.fillRect(f.x - 2, f.y - 2, 4, 4);
      ctx.fillStyle = `rgba(240, 255, 170, ${a})`;
      ctx.fillRect(f.x - 0.75, f.y - 0.75, 1.5, 1.5);
    }

    for (const s of this.sparks) {
      ctx.globalAlpha = Math.min(1, s.life * 1.5);
      ctx.fillStyle = s.color;
      ctx.fillRect(s.x - 1, s.y - 1, 2, 2);
    }
    ctx.restore();
  }
}

export function bbox(points) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of points) {
    x0 = Math.min(x0, x); y0 = Math.min(y0, y);
    x1 = Math.max(x1, x); y1 = Math.max(y1, y);
  }
  return [x0, y0, x1, y1];
}
