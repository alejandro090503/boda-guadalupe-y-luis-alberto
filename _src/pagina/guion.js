(function(){
  'use strict';
  var D = document, RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $(s, c){ return (c || D).querySelector(s); } function $$(s, c){ return [].slice.call((c || D).querySelectorAll(s)); }

  /* ── sobre: toque → video (termina en blanco) → invitación ── */
  var sobre = $('#sobre'), vid = $('#sobreVid'), blanco = $('#blanco'), abierto = false, listo = false;
  function lista(){
    if (listo) return; listo = true;
    blanco.style.transition = 'none'; blanco.style.opacity = 1; sobre.style.display = 'none'; try { vid.pause(); } catch (e) {}
    window.scrollTo(0, 0); D.body.classList.add('lista'); D.documentElement.style.overflow = '';
    requestAnimationFrame(function(){ requestAnimationFrame(function(){ blanco.style.transition = ''; blanco.style.opacity = 0; }); });
    setTimeout(function(){ blanco.remove(); sobre.remove(); }, 2200);
    observa(); if (window.__startAutoScroll) window.__startAutoScroll();
  }
  function abre(){
    if (abierto) return; abierto = true;
    if (RM) return lista();
    vid.muted = true; var p; try { p = vid.play(); } catch (e) { return lista(); }
    var arranca = function(){ sobre.classList.add('abre'); };
    if (!vid.paused && vid.readyState > 2) arranca(); else vid.addEventListener('playing', arranca, { once: true });
    if (p && p.catch) p.catch(lista);
    vid.addEventListener('ended', lista); vid.addEventListener('error', lista);
    vid.addEventListener('timeupdate', function(){ if (vid.currentTime > 7.35) lista(); });
    setTimeout(function(){ if (vid.currentTime < .2) lista(); }, 3500); setTimeout(lista, 11000);
  }
  D.documentElement.style.overflow = 'hidden';
  sobre.addEventListener('click', abre); sobre.addEventListener('keydown', function(e){ if (e.key === 'Enter' || e.key === ' ') abre(); });

  /* ── apariciones ── */
  function observa(){
    if (!('IntersectionObserver' in window)) { $$('.r,.tri').forEach(function(e){ e.classList.add('ya'); }); return; }
    var io = new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting) { e.target.classList.add('ya'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -9% 0px', threshold: .06 });
    $$('.r').forEach(function(e){ io.observe(e); });
    var it = new IntersectionObserver(function(es){ if (es[0].isIntersecting) { es[0].target.classList.add('ya'); it.disconnect(); } }, { threshold: .42 }); it.observe($('#tri'));
  }

  /* ── polvo de estrellas bajo el horizonte ── */
  $$('.hz canvas').forEach(function(cv){
    var g = cv.getContext('2d'), k = Math.min(2, devicePixelRatio || 1), W, H, P = [], on = false;
    function mide(){ W = cv.clientWidth; H = cv.clientHeight; cv.width = W * k; cv.height = H * k; g.setTransform(k, 0, 0, k, 0, 0); P = [];
      for (var i = 0, n = Math.round(W * H / 260); i < n; i++) P.push({ x: Math.random() * W, y: Math.pow(Math.random(), 1.6) * H, r: Math.random() * 1.05 + .2, f: Math.random() * 6.3, s: .5 + Math.random() * 2.4, a: (Math.random() - .5) * .08, b: -(.02 + Math.random() * .07), z: Math.random() < .3 }); }
    function pinta(t){ g.clearRect(0, 0, W, H);
      P.forEach(function(p){ if (!RM) { p.x += p.a; p.y += p.b; if (p.y < -2) { p.y = H; p.x = Math.random() * W; } }
        var a = .5 + .5 * Math.sin(t / 1000 * p.s + p.f); a *= a; g.globalAlpha = a; g.fillStyle = p.z ? '#B9CCF0' : '#F6F8FC'; g.beginPath(); g.arc(p.x, p.y, p.r, 0, 6.3); g.fill();
        if (p.r > 1.05 && a > .75) { g.globalAlpha = (a - .75) * 2.4; g.fillRect(p.x - 3.2, p.y - .25, 6.4, .5); g.fillRect(p.x - .25, p.y - 3.2, .5, 6.4); } });
      if (on && !RM) requestAnimationFrame(pinta); }
    mide(); addEventListener('resize', mide);
    new IntersectionObserver(function(es){ var v = es[0].isIntersecting; if (v && !on) { on = true; requestAnimationFrame(pinta); } else if (!v) on = false; }).observe(cv);
  });

  /* ── cuenta regresiva (98): arco + estrella en la punta ── */
  var META = new Date('2027-08-07T20:00:00-06:00').getTime(), C = 2 * Math.PI * 57, ant = {};
  function pon(id, v, f){
    var e = $('#an-' + id); if (!e) return; f = Math.max(0, Math.min(1, f));
    if (ant[id] !== v) { $('strong', e).textContent = String(v).padStart(2, '0'); ant[id] = v; }
    $('.a', e).style.strokeDashoffset = C * (1 - f); var g = Math.round(f * 360); if (e._g !== undefined) { while (g > e._g + 180) g -= 360; while (g < e._g - 180) g += 360; } e._g = g; $('.e', e).style.transform = 'rotate(' + g + 'deg)';
  }
  function cuenta(){ var d = Math.max(0, META - Date.now()), s = Math.floor(d / 1000); pon('d', Math.floor(s / 86400), s / 86400 / 365); pon('h', Math.floor(s / 3600) % 24, (s / 3600 % 24) / 24); pon('m', Math.floor(s / 60) % 60, (s / 60 % 60) / 60); pon('s', s % 60, (s % 60) / 60); }
  cuenta(); setInterval(cuenta, 1000);

  /* ── itinerario (73): la luz baja con el scroll y enciende cada momento ── */
  var it = $('#it'), pasos = it ? $$('li', it) : [], pend = 0;
  function luz(){ pend = 0; var r = it.getBoundingClientRect(); if (r.bottom < -80 || r.top > innerHeight + 80) return; var q = innerHeight * .62; it.style.setProperty('--av', Math.max(0, Math.min(1, (q - r.top - 12) / (r.height - 52))).toFixed(4));
    pasos.forEach(function(p){ var b = p.getBoundingClientRect(); p.classList.toggle('on', b.top + b.height / 2 < q + 2); }); }
  if (it) { addEventListener('scroll', function(){ if (!pend) pend = requestAnimationFrame(luz); }, { passive: true }); luz(); }

  /* ── álbum: se abre el día de la boda ── */
  var al = $('#albumCaja');
  if (al && Date.now() < new Date(al.dataset.fecha + 'T00:00:00-06:00').getTime()) al.classList.add('bloq');
  else if (al) $('#albumNota').hidden = true;

  /* ── menú ── */
  var m = $('#menu'), nb = $('#navBtn'); if (!m) return;
  function menu(v){ m.classList.toggle('on', v); nb.setAttribute('aria-expanded', v); }
  nb.addEventListener('click', function(){ menu(true); }); $('button', m).addEventListener('click', function(){ menu(false); });
  addEventListener('keydown', function(e){ if (e.key === 'Escape') menu(false); });
  $$('a', m).forEach(function(a){ a.addEventListener('click', function(e){ e.preventDefault(); menu(false); $(a.getAttribute('href')).scrollIntoView({ behavior: RM ? 'auto' : 'smooth' }); }); });
})();
