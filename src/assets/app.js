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
  function menu(open) {
    document.body.classList.toggle('menu-abierto', open);
    if (!mb) return;
    mb.setAttribute('aria-expanded', open ? 'true' : 'false');
    mb.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
    document.querySelectorAll('body > .sr, main, .cta, .ftr, .wa').forEach(function (x) { x.inert = open; });
    if (window.__lenis) window.__lenis[open ? 'stop' : 'start']();
  }
  if (mb) mb.addEventListener('click', function () { menu(!document.body.classList.contains('menu-abierto')); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && document.body.classList.contains('menu-abierto')) { menu(false); if (mb) mb.focus(); }
  });
  window.matchMedia('(min-width: 981px)').addEventListener('change', function (m) { if (m.matches) menu(false); });
  document.querySelectorAll('.hdr nav a').forEach(function (a) {
    a.addEventListener('click', function () { menu(false); });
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

  /* ---------- WhatsApp flotante: fuera cuando ya hay un botón para cotizar en pantalla ---------- */
  var flot = document.querySelector('.wa');
  if (flot && 'IntersectionObserver' in window) {
    var aLaVista = new Set();
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { aLaVista[x.isIntersecting ? 'add' : 'delete'](x.target); });
      flot.classList.toggle('wa--fuera', aLaVista.size > 0);
      flot.classList.toggle('wa--form', Array.from(aLaVista).some(function (x) { return x.matches('.form'); }));
    });
    document.querySelectorAll('.hero .btns, .phero .btns, .form, .cta .btns').forEach(function (x) { io.observe(x); });
  }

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
    var cont = m.querySelector('.matriz__tabs'), sel = m.querySelector('[aria-selected=true]');
    if (cont && sel && cont.scrollWidth > cont.clientWidth) cont.scrollLeft = sel.offsetLeft - cont.offsetLeft - 16;
    tabs.forEach(function (x) { x.tabIndex = x.getAttribute('aria-selected') === 'true' ? 0 : -1; });
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () {
        tabs.forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute('aria-controls')).hidden = !on; });
        if (window.ScrollTrigger) ScrollTrigger.refresh();
      });
      t.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowDown' || e.key === 'ArrowRight' ? 1 : e.key === 'ArrowUp' || e.key === 'ArrowLeft' ? -1 : 0;
        var k = e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : n ? (i + n + tabs.length) % tabs.length : -1;
        if (k > -1) { e.preventDefault(); tabs[k].focus(); tabs[k].click(); }
      });
    });
  });

  /* ---------- Filtros de proyectos ---------- */
  var filtros = document.querySelector('.filtros');
  if (filtros) {
    var filtrar = function (b) {
      var k = b.dataset.kind, n = 0;
      filtros.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      document.querySelectorAll('.grid-p .pcard').forEach(function (c) { c.hidden = !(k === 'todos' || c.dataset.kind === k); if (!c.hidden) n++; });
      if (window.ScrollTrigger) ScrollTrigger.refresh();
      return n;
    };
    filtros.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      var n = filtrar(b), k = b.dataset.kind;
      document.getElementById('filtro-estado').textContent = n + (n === 1 ? ' proyecto' : ' proyectos');
      // El filtro queda en la dirección: al volver desde un proyecto se mantiene
      history.replaceState(history.state, '', k === 'todos' ? location.pathname : '?tipo=' + encodeURIComponent(k));
    });
    var tipo = new URLSearchParams(location.search).get('tipo');
    filtros.querySelectorAll('button').forEach(function (b) { if (tipo && b.dataset.kind === tipo) filtrar(b); });
  }

  /* ---------- Formulario: copia por correo (FormSubmit) + WhatsApp ---------- */
  document.querySelectorAll('form[data-wa]').forEach(function (f) {
    var err = f.querySelector('.form__error');
    var ok = f.querySelector('.form__ok');
    var pieErr = err && err.nextElementSibling;
    function limpiar() {
      f.querySelectorAll('[aria-invalid]').forEach(function (x) {
        x.removeAttribute('aria-invalid');
        var d = (x.getAttribute('aria-describedby') || '').split(' ').filter(function (i) { return i && i !== err.id; }).join(' ');
        if (d) x.setAttribute('aria-describedby', d); else x.removeAttribute('aria-describedby');
      });
      if (err) { err.classList.remove('on'); f.insertBefore(err, pieErr); }
    }
    // El aviso aparece junto al campo que hay que corregir y se va al empezar a escribir
    function falta(campo, texto) {
      campo.setAttribute('aria-invalid', 'true');
      campo.setAttribute('aria-describedby', ((campo.getAttribute('aria-describedby') || '') + ' ' + err.id).trim());
      campo.parentNode.appendChild(err);
      err.textContent = texto; err.classList.add('on');
      campo.focus();
    }
    f.addEventListener('input', function (e) { if (e.target.getAttribute('aria-invalid')) limpiar(); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = new FormData(f);
      if (d.get('_honey')) return;
      var nombre = (d.get('nombre') || '').trim();
      var tel = (d.get('telefono') || '').trim();
      var correo = (d.get('correo') || '').trim();
      var porWA = !(e.submitter && e.submitter.dataset.via === 'correo');
      limpiar();
      if (ok) ok.classList.remove('on');
      // Por WhatsApp basta el nombre: el chat ya muestra el número del cliente
      if (!nombre) return falta(f.elements.nombre, 'Escribe tu nombre para poder responderte.');
      if (tel && tel.replace(/\D/g, '').length < 8) return falta(f.elements.telefono, 'Revisa el teléfono: faltan dígitos. Ejemplo: +56 9 1234 5678.');
      if (correo && !f.elements.correo.checkValidity()) return falta(f.elements.correo, 'Revisa el correo. Ejemplo: nombre@gmail.com.');
      if (!porWA && !tel && !correo) return falta(f.elements.telefono, 'Déjanos un teléfono o un correo para poder responderte.');
      var datos = { 'Nombre': nombre, 'Empresa': d.get('empresa'), 'Tipo de proyecto': d.getAll('tipo').join(', '), 'Comuna': d.get('comuna'), 'Teléfono': tel, 'Correo': correo, 'Mensaje': d.get('mensaje'), 'Página': location.href };
      var lineas = ['Hola Constructora Aragón, quiero solicitar una cotización.', ''];
      Object.keys(datos).forEach(function (k) { if (k !== 'Página' && datos[k] && String(datos[k]).trim()) lineas.push(k + ': ' + String(datos[k]).trim()); });
      // WhatsApp se abre primero (dentro del clic) para que el navegador no lo bloquee
      if (porWA) {
        var chat = 'https://wa.me/' + f.dataset.wa + '?text=' + encodeURIComponent(lineas.join('\n'));
        window.open(chat, '_blank', 'noopener');
        if (ok) { ok.innerHTML = 'Tu solicitud quedó lista en WhatsApp: solo falta que presiones enviar en el chat. <a href="' + chat + '" target="_blank" rel="noopener">¿No se abrió? Ábrelo aquí</a>.'; ok.classList.add('on'); }
      }
      // Copia automática al correo de la empresa
      var payload = { _subject: '🏗️ Nueva cotización: ' + nombre + (datos['Comuna'] ? ' – ' + datos['Comuna'] : '') + (datos['Tipo de proyecto'] ? ' – ' + datos['Tipo de proyecto'] : ''), _template: 'table', _captcha: 'false' };
      Object.keys(datos).forEach(function (k) { if (datos[k] && String(datos[k]).trim()) payload[k] = String(datos[k]).trim(); });
      var dig = tel.replace(/\D/g, '');
      if (dig.length === 9 && dig.charAt(0) === '9') dig = '56' + dig;
      if (dig.length >= 11) payload['Responder por WhatsApp'] = 'https://wa.me/' + dig + '?text=' + encodeURIComponent('Hola ' + nombre + ', te escribimos de Constructora Aragón por tu solicitud de cotización.');
      if (!tel && !correo) payload['Contacto'] = 'No dejó teléfono ni correo. Responde en el chat de WhatsApp.';
      payload['Enviado por'] = porWA ? 'Botón WhatsApp (el cliente abrió el chat)' : 'Botón correo';
      if (correo) {
        payload._replyto = correo;
        payload.email = correo;
        payload._autoresponse = 'Hola ' + nombre + ', recibimos tu solicitud de cotización en Constructora Aragón. Te contactaremos a la brevedad. Si quieres adelantar, escríbenos por WhatsApp al +56 9 8411 8639 y envíanos fotos del lugar. — Constructora Aragón · constructoraaragon.cl';
      }
      var envio = fetch('https://formsubmit.co/ajax/' + (f.dataset.fs || f.dataset.mail), { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(payload), signal: (window.AbortSignal && AbortSignal.timeout) ? AbortSignal.timeout(12000) : undefined })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok || String(j.success) === 'false') throw new Error(j.message || r.status); return j; }); });
      if (porWA) { envio.catch(function () {}); return; }
      var btn = e.submitter, txtBtn = btn ? btn.innerHTML : '';
      if (btn) { btn.disabled = true; btn.classList.add('btn--cargando'); btn.innerHTML = '<span>Enviando…</span>'; }
      envio.then(function () {
        var panel = document.createElement('div');
        panel.className = 'form__exito'; panel.setAttribute('role', 'status'); panel.tabIndex = -1;
        panel.innerHTML = '<span class="form__check" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12.5l4.5 4.5L19 7"/></svg></span>' +
          '<h3>¡Solicitud enviada!</h3><p>Gracias, ' + nombre.replace(/[<>&]/g, '') + '. Recibimos tus datos y te contactaremos a la brevedad.' + (correo ? ' Te enviamos una confirmación a tu correo.' : '') + '</p>' +
          '<div class="btns"><a class="btn btn--rojo" href="https://wa.me/' + f.dataset.wa + '" target="_blank" rel="noopener"><span>Adelantar por WhatsApp</span></a><button type="button" class="btn btn--linea"><span>Enviar otra solicitud</span></button></div>';
        f.hidden = true; f.parentNode.insertBefore(panel, f.nextSibling); panel.focus();
        panel.querySelector('button').addEventListener('click', function () { panel.remove(); f.reset(); f.hidden = false; });
      }).catch(function (x) {
        if (err) { err.innerHTML = 'No se pudo enviar la solicitud. Escríbenos por WhatsApp al <a href="https://wa.me/' + f.dataset.wa + '" target="_blank" rel="noopener">+56 9 8411 8639</a> o a ' + f.dataset.mail + '.'; err.classList.add('on'); }
      }).finally(function () { if (btn) { btn.disabled = false; btn.classList.remove('btn--cargando'); btn.innerHTML = txtBtn; } });
    });
  });


  if (reduce || !hasGsap || !window.ScrollTrigger) return;

  /* ---------- Scroll suave ---------- */
  gsap.registerPlugin(ScrollTrigger);
  if (window.Lenis) {
    var lenis = new Lenis({ duration: 1.15, smoothWheel: true });
    window.__lenis = lenis;
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var h = a.getAttribute('href'), t = h.length > 1 && document.querySelector(h);
        if (!t) return;
        e.preventDefault(); lenis.scrollTo(t, { offset: -70 });
        if (!t.hasAttribute('tabindex')) t.tabIndex = -1;
        t.focus({ preventScroll: true });
      });
    });
  }

  /* La entrada de la portada y las cabeceras va en CSS (site.css); aquí solo el desplazamiento de la foto */
  gsap.utils.toArray('.hero__tile img').forEach(function (im) {
    gsap.to(im, { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  });

  /* ---------- Revelados al hacer scroll ---------- */
  gsap.utils.toArray('[data-rise]').forEach(function (el) {
    if (el.closest('.hero, .phero')) return;
    gsap.to(el.querySelectorAll('.mask>span'), { y: 0, duration: 1.1, ease: 'expo.out', stagger: .08, scrollTrigger: { trigger: el, start: 'top 88%' } });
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
