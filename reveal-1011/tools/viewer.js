// Weird Cats head-follow viewer. Each .wc element: data-strip, data-hx, data-hy (head centre, 0-1 of the tile).
// Strip = 9 frames: 0 front, 1 up, 2 up-right, 3 right, 4 down-right, 5 down, 6 down-left, 7 left, 8 up-left.
(function () {
  var cats = [].slice.call(document.querySelectorAll('.wc'));
  cats.forEach(function (el) {
    el.style.backgroundImage = 'url(' + el.dataset.strip + ')';
    el._f = 0; set(el, 0);
  });
  function set(el, f) { if (el._f === f && el._init) return; el._init = 1; el._f = f; el.style.backgroundPosition = (f * 12.5) + '% 0'; }
  var idle;
  function look(x, y) {
    cats.forEach(function (el) {
      var r = el.getBoundingClientRect();
      var cx = r.left + r.width * +el.dataset.hx, cy = r.top + r.height * +el.dataset.hy;
      var dx = x - cx, dy = y - cy, d = Math.sqrt(dx * dx + dy * dy);
      var dead = Math.max(36, r.width * 0.09);
      if (d < dead) { set(el, 0); return; }
      var a = (Math.atan2(dx, -dy) * 180 / Math.PI + 360) % 360;
      if (el._f > 0) {                               // hysteresis: stay until clearly in the next sector
        var c = (el._f - 1) * 45, off = Math.abs(((a - c + 540) % 360) - 180);
        if (off < 30) return;
      }
      set(el, 1 + Math.round(a / 45) % 8);
    });
    clearTimeout(idle);
    idle = setTimeout(function () { cats.forEach(function (el) { set(el, 0); }); }, 2600);
  }
  addEventListener('pointermove', function (e) { look(e.clientX, e.clientY); }, { passive: true });
  addEventListener('pointerdown', function (e) { look(e.clientX, e.clientY); }, { passive: true });
  addEventListener('touchmove', function (e) { var t = e.touches[0]; if (t) look(t.clientX, t.clientY); }, { passive: true });
  document.addEventListener('pointerleave', function () { cats.forEach(function (el) { set(el, 0); }); });
})();
