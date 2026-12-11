/* Constructora Aragón — interacción y movimiento */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasGsap = typeof window.gsap !== 'undefined';
  var root = document.documentElement;
  if (!reduce && hasGsap) root.classList.add('js-anim');

  /* ---------- Correo: Gmail web en computador, app de correo en celular ---------- */
  if (!/Android|iPhone|iPad|iPod/i.test(navigator.userAgent)) {
    document.querySelectorAll('a[href^="mailto:"]').forEach(function (a) {
      var to = a.getAttribute('href').replace('mailto:', '').split('?')[0];
      a.href = 'https://mail.google.com/mail/?view=cm&fs=1&to=' + encodeURIComponent(to) + '&su=' + encodeURIComponent('Cotización Constructora Aragón');
      a.target = '_blank'; a.rel = 'noopener';
    });
  }

  /* ---------- Menú móvil ---------- */
  var mb = document.querySelector('.menu-btn');
  if (mb) mb.addEventListener('click', function () {
    var open = document.body.classList.toggle('menu-abierto');
    mb.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  document.querySelectorAll('.hdr nav a').forEach(function (a) {
    a.addEventListener('click', function () { document.body.classList.remove('menu-abierto'); });
  });

  /* ---------- Header: claro sobre hero, sólido al bajar, se oculta al bajar ---------- */
  var hdr = document.querySelector('.hdr');
  var lastY = 0;
  function onScroll() {
    var y = window.scrollY || 0;
    if (hdr) {
      hdr.classList.toggle('hdr--solido', y > 80);
      hdr.classList.toggle('hdr--oculto', y > 400 && y > lastY && !document.body.classList.contains('menu-abierto'));
    }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- Antes / después ---------- */
  document.querySelectorAll('.ad').forEach(function (el) {
    var btn = el.querySelector('.ad__tirador');
    function set(p) { p = Math.max(2, Math.min(98, p)); el.style.setProperty('--pos', p + '%'); if (btn) btn.setAttribute('aria-valuenow', Math.round(p)); }
    function fromEvent(e) { var r = el.getBoundingClientRect(); var x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left; set(x / r.width * 100); }
    var drag = false;
    el.addEventListener('pointerdown', function (e) { drag = true; el.setPointerCapture(e.pointerId); fromEvent(e); });
    el.addEventListener('pointermove', function (e) { if (drag) fromEvent(e); });
    el.addEventListener('pointerup', function () { drag = false; });
    el.addEventListener('pointercancel', function () { drag = false; });
    if (btn) btn.addEventListener('keydown', function (e) {
      var v = parseFloat(getComputedStyle(el).getPropertyValue('--pos')) || 50;
      if (e.key === 'ArrowLeft') { set(v - 5); e.preventDefault(); }
      if (e.key === 'ArrowRight') { set(v + 5); e.preventDefault(); }
    });
    set(50);
    if (!reduce && hasGsap && window.ScrollTrigger) {
      var o = { p: 82 };
      gsap.to(o, { p: 38, duration: 1.6, ease: 'power3.inOut', onUpdate: function () { set(o.p); },
        scrollTrigger: { trigger: el, start: 'top 70%', once: true } });
    }
  });

  /* ---------- Servicios: vista previa fija ---------- */
  document.querySelectorAll('.servpanel').forEach(function (p) {
    var imgs = p.querySelectorAll('.servprev img');
    var links = p.querySelectorAll('.servlist a');
    function act(i) {
      imgs.forEach(function (im, k) { im.classList.toggle('on', k === i); });
      links.forEach(function (a, k) { a.classList.toggle('on', k === i); });
    }
    links.forEach(function (a, i) {
      a.addEventListener('mouseenter', function () { act(i); });
      a.addEventListener('focus', function () { act(i); });
    });
    if (links.length) links[0].classList.add('on');
  });

  /* ---------- Servicios por comuna (pestañas) ---------- */
  document.querySelectorAll('.matriz').forEach(function (m) {
    var tabs = m.querySelectorAll('[role=tab]');
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () {
        tabs.forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on); document.getElementById(x.getAttribute('aria-controls')).hidden = !on; });
        if (window.ScrollTrigger) ScrollTrigger.refresh();
      });
      t.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowDown' || e.key === 'ArrowRight' ? 1 : e.key === 'ArrowUp' || e.key === 'ArrowLeft' ? -1 : 0;
        if (n) { e.preventDefault(); var k = (i + n + tabs.length) % tabs.length; tabs[k].focus(); tabs[k].click(); }
      });
    });
  });

  /* ---------- Filtros de proyectos ---------- */
  var filtros = document.querySelector('.filtros');
  if (filtros) filtros.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    filtros.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    var k = b.dataset.kind;
    document.querySelectorAll('.grid-p .pcard').forEach(function (c) { c.hidden = !(k === 'todos' || c.dataset.kind === k); });
    if (window.ScrollTrigger) ScrollTrigger.refresh();
  });

  /* ---------- Formulario: copia por correo (FormSubmit) + WhatsApp ---------- */
  document.querySelectorAll('form[data-wa]').forEach(function (f) {
    var err = f.querySelector('.form__error');
    var ok = f.querySelector('.form__ok');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = new FormData(f);
      if (d.get('_honey')) return;
      var nombre = (d.get('nombre') || '').trim();
      var tel = (d.get('telefono') || '').trim();
      var correo = (d.get('correo') || '').trim();
      if (!nombre || (!tel && !correo)) {
        if (err) { err.textContent = 'Escribe tu nombre y un teléfono o correo para poder responderte.'; err.classList.add('on'); }
        return;
      }
      if (err) err.classList.remove('on');
      var datos = { 'Nombre': nombre, 'Empresa': d.get('empresa'), 'Tipo de proyecto': d.getAll('tipo').join(', '), 'Comuna': d.get('comuna'), 'Teléfono': tel, 'Correo': correo, 'Mensaje': d.get('mensaje'), 'Página': location.href };
      var lineas = ['Hola Constructora Aragón, quiero solicitar una cotización.', ''];
      Object.keys(datos).forEach(function (k) { if (k !== 'Página' && datos[k] && String(datos[k]).trim()) lineas.push(k + ': ' + String(datos[k]).trim()); });
      var porWA = !(e.submitter && e.submitter.dataset.via === 'correo');
      // WhatsApp se abre primero (dentro del clic) para que el navegador no lo bloquee
      if (porWA) window.open('https://wa.me/' + f.dataset.wa + '?text=' + encodeURIComponent(lineas.join('\n')), '_blank', 'noopener');
      // Copia automática al correo de la empresa
      var payload = { _subject: 'Nueva solicitud de cotización: ' + nombre + (datos['Comuna'] ? ' (' + datos['Comuna'] + ')' : ''), _template: 'table', _captcha: 'false' };
      Object.keys(datos).forEach(function (k) { if (datos[k]) payload[k] = String(datos[k]); });
      if (correo) payload._replyto = correo;
      var btns = f.querySelectorAll('button[type=submit]');
      btns.forEach(function (b) { b.disabled = true; });
      fetch('https://formsubmit.co/ajax/' + f.dataset.mail, { method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(payload) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function () {
          if (ok) { ok.textContent = porWA ? 'Listo. También enviamos una copia de tu solicitud a nuestro correo.' : 'Listo, recibimos tu solicitud. Te contactaremos pronto.'; ok.classList.add('on'); }
          if (!porWA) f.reset();
        })
        .catch(function () {
          if (!porWA && err) { err.innerHTML = 'No pudimos enviar el formulario. Escríbenos por WhatsApp al +56 9 8411 8639 o a ' + f.dataset.mail + '.'; err.classList.add('on'); }
        })
        .finally(function () { btns.forEach(function (b) { b.disabled = false; }); });
    });
  });

  /* ---------- Servicios por comuna (pestañas) ---------- */
  document.querySelectorAll('.matriz').forEach(function (m) {
    var tabs = m.querySelectorAll('[role=tab]');
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () {
        tabs.forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on); document.getElementById(x.getAttribute('aria-controls')).hidden = !on; });
        if (window.ScrollTrigger) ScrollTrigger.refresh();
      });
      t.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowDown' || e.key === 'ArrowRight' ? 1 : e.key === 'ArrowUp' || e.key === 'ArrowLeft' ? -1 : 0;
        if (n) { e.preventDefault(); var k = (i + n + tabs.length) % tabs.length; tabs[k].focus(); tabs[k].click(); }
      });
    });
  });

  /* ---------- Filtros de proyectos ---------- */
  var filtros = document.querySelector('.filtros');
  if (filtros) filtros.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    filtros.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    var k = b.dataset.kind;
    document.querySelectorAll('.grid-p .pcard').forEach(function (c) { c.hidden = !(k === 'todos' || c.dataset.kind === k); });
    if (window.ScrollTrigger) ScrollTrigger.refresh();
  });

  /* ---------- Formulario: arma el mensaje y lo abre en WhatsApp ---------- */
  document.querySelectorAll('form[data-wa]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var err = f.querySelector('.form__error');
      var d = new FormData(f);
      var nombre = (d.get('nombre') || '').trim();
      var tel = (d.get('telefono') || '').trim();
      var correo = (d.get('correo') || '').trim();
      if (!nombre || (!tel && !correo)) {
        if (err) { err.textContent = 'Escribe tu nombre y un teléfono o correo para poder responderte.'; err.classList.add('on'); }
        return;
      }
      if (err) err.classList.remove('on');
      var lineas = ['Hola Constructora Aragón, quiero solicitar una cotización.', ''];
      var campos = [['Nombre', nombre], ['Empresa', d.get('empresa')], ['Tipo de proyecto', d.getAll('tipo').join(', ')], ['Comuna', d.get('comuna')], ['Teléfono', tel], ['Correo', correo], ['Mensaje', d.get('mensaje')]];
      campos.forEach(function (c) { if (c[1] && String(c[1]).trim()) lineas.push(c[0] + ': ' + String(c[1]).trim()); });
      var txt = encodeURIComponent(lineas.join('\n'));
      if (e.submitter && e.submitter.dataset.via === 'correo') {
        window.location.href = 'mailto:' + f.dataset.mail + '?subject=' + encodeURIComponent('Solicitud de cotización — ' + nombre) + '&body=' + txt;
      } else {
        window.open('https://wa.me/' + f.dataset.wa + '?text=' + txt, '_blank', 'noopener');
      }
    });
  });

  if (reduce || !hasGsap) return;

  /* ---------- Scroll suave ---------- */
  gsap.registerPlugin(ScrollTrigger);
  if (window.Lenis) {
    var lenis = new Lenis({ duration: 1.15, smoothWheel: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) { var t = document.querySelector(a.getAttribute('href')); if (t) { e.preventDefault(); lenis.scrollTo(t, { offset: -70 }); } });
    });
  }

  /* ---------- Entrada del hero ---------- */
  var tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
  var tiles = gsap.utils.toArray('.hero__tile');
  if (tiles.length) {
    tl.to(tiles, { clipPath: 'inset(0% 0 0 0)', duration: 1.5, stagger: .12, ease: 'expo.inOut' })
      .to('.hero__tile img', { scale: 1, duration: 2.4, stagger: .12 }, '<');
    tiles.forEach(function (t) {
      gsap.to(t.querySelector('img'), { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    });
  }
  var heroRise = gsap.utils.toArray('.hero [data-rise]>span, .phero [data-rise]>span');
  if (heroRise.length) tl.to(heroRise, { y: 0, duration: 1.2, stagger: .09 }, tiles.length ? '-=1.0' : 0);
  var heroFade = gsap.utils.toArray('.hero [data-fade], .phero [data-fade], .banda [data-fade]');
  if (heroFade.length) tl.to(heroFade, { opacity: 1, y: 0, duration: 1, stagger: .08 }, '-=.8');
  var heroCota = gsap.utils.toArray('.hero .cota__linea i, .phero .cota__linea i');
  if (heroCota.length) tl.to(heroCota, { scaleX: 1, duration: 1.3, ease: 'power3.inOut' }, '-=.9');

  /* ---------- Revelados al hacer scroll ---------- */
  gsap.utils.toArray('[data-rise]').forEach(function (el) {
    if (el.closest('.hero, .phero')) return;
    gsap.to(el.querySelectorAll(':scope>span'), { y: 0, duration: 1.1, ease: 'expo.out', stagger: .08, scrollTrigger: { trigger: el, start: 'top 88%' } });
  });
  gsap.utils.toArray('[data-fade]').forEach(function (el) {
    if (el.closest('.hero, .phero')) return;
    gsap.to(el, { opacity: 1, y: 0, duration: 1, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 90%' } });
  });
  gsap.utils.toArray('.cota__linea i').forEach(function (el) {
    if (el.closest('.hero, .phero')) return;
    gsap.to(el, { scaleX: 1, duration: 1.4, ease: 'power3.inOut', scrollTrigger: { trigger: el, start: 'top 92%' } });
  });
  gsap.utils.toArray('[data-parallax]').forEach(function (el) {
    gsap.fromTo(el, { yPercent: -7 }, { yPercent: 7, ease: 'none', scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } });
  });
  gsap.utils.toArray('[data-reveal]').forEach(function (el, i) {
    var st = { trigger: el.parentElement, start: 'top 78%' };
    gsap.to(el, { clipPath: 'inset(0 0 0% 0)', duration: 1.4, ease: 'expo.inOut', delay: i % 2 * .18, scrollTrigger: st });
    gsap.to(el.querySelector('img'), { scale: 1, duration: 2, ease: 'expo.out', delay: i % 2 * .18, scrollTrigger: st });
  });
  gsap.utils.toArray('.pasos__linea i').forEach(function (el) {
    gsap.to(el, { scaleX: 1, duration: 1.8, ease: 'power3.inOut', scrollTrigger: { trigger: el, start: 'top 85%' } });
  });
  gsap.utils.toArray('.mos').forEach(function (el, i) {
    gsap.from(el, { opacity: 0, y: 50, duration: 1.1, ease: 'expo.out', delay: (i % 4) * .07, scrollTrigger: { trigger: el, start: 'top 95%' } });
  });
  gsap.utils.toArray('.servlist li').forEach(function (li, i) {
    gsap.from(li, { opacity: 0, y: 30, duration: .9, ease: 'power3.out', delay: (i % 4) * .05, scrollTrigger: { trigger: li, start: 'top 94%' } });
  });

  /* ---------- Proyectos destacados en recorrido horizontal ---------- */
  var mm = gsap.matchMedia();
  mm.add('(min-width: 901px)', function () {
    var h = document.querySelector('.horiz');
    if (!h) return;
    var pista = h.querySelector('.horiz__pista');
    var dist = function () { return pista.scrollWidth - window.innerWidth; };
    gsap.to(pista, { x: function () { return -dist(); }, ease: 'none',
      scrollTrigger: { trigger: h, start: 'top top', end: function () { return '+=' + dist(); }, pin: true, scrub: 1, invalidateOnRefresh: true } });
  });

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
