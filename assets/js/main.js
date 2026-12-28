(function () {
  'use strict';

  /* Every page, French and Dutch. Texts this script shows come from
     data-* attributes in the page, so each page stays in its own language.
     Settings (Google IDs, form key, e-mail) live in assets/js/config.js. */

  var CFG = window.FARCO_CONFIG || {};

  /* ---------- Mobile menu ---------- */
  var nav = document.getElementById('site-nav');
  var menuButton = document.querySelector('.menu-toggle');

  function setMenu(open) {
    if (!nav || !menuButton) return;
    nav.classList.toggle('is-open', open);
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.textContent = open ? menuButton.dataset.close : menuButton.dataset.open;
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (nav && menuButton) {
    menuButton.addEventListener('click', function () { setMenu(!nav.classList.contains('is-open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
    window.addEventListener('resize', function () { if (window.innerWidth > 900) setMenu(false); });
  }

  /* ---------- Footer year ---------- */
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  /* ---------- Homepage: "Quel est votre souci ?" (one case open at a time) ---------- */
  var caseButtons = Array.prototype.slice.call(document.querySelectorAll('.case__button'));
  function openCase(button, keepInView) {
    var wasOpen = button.getAttribute('aria-expanded') === 'true';
    caseButtons.forEach(function (other) {
      var open = other === button && !wasOpen;
      other.setAttribute('aria-expanded', String(open));
      other.closest('.case').classList.toggle('is-active', open);
      var panel = document.getElementById(other.getAttribute('aria-controls'));
      if (panel) panel.hidden = !open;
    });
    if (keepInView && !wasOpen && window.matchMedia('(max-width: 900px)').matches) {
      var top = button.getBoundingClientRect().top + window.scrollY - 80;
      window.scrollTo({ top: top });
    }
  }
  caseButtons.forEach(function (button, i) {
    button.addEventListener('click', function () { openCase(button, true); });
    button.addEventListener('keydown', function (e) {
      var t = null;
      if (e.key === 'ArrowDown') t = caseButtons[(i + 1) % caseButtons.length];
      if (e.key === 'ArrowUp') t = caseButtons[(i - 1 + caseButtons.length) % caseButtons.length];
      if (e.key === 'Home') t = caseButtons[0];
      if (e.key === 'End') t = caseButtons[caseButtons.length - 1];
      if (t) { e.preventDefault(); t.focus(); }
    });
  });

  /* ---------- Photo lightbox ---------- */
  var dialog = document.querySelector('.lightbox');
  var shots = Array.prototype.slice.call(document.querySelectorAll('[data-lightbox]'));
  if (dialog && typeof dialog.showModal === 'function' && shots.length) {
    var dImg = dialog.querySelector('img');
    var dCap = dialog.querySelector('figcaption');
    var current = 0;
    var show = function (i) {
      current = (i + shots.length) % shots.length;
      var b = shots[current];
      var img = b.querySelector('img');
      dImg.src = b.dataset.full || img.currentSrc || img.src;
      dImg.alt = img.alt;
      dCap.textContent = b.dataset.caption || '';
    };
    shots.forEach(function (b, i) { b.addEventListener('click', function () { show(i); dialog.showModal(); }); });
    dialog.addEventListener('click', function (e) {
      if (e.target === dialog || e.target.closest('[data-close]')) dialog.close();
      else if (e.target.closest('[data-prev]')) show(current - 1);
      else if (e.target.closest('[data-next]')) show(current + 1);
    });
    dialog.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(current - 1);
      if (e.key === 'ArrowRight') show(current + 1);
    });
  } else {
    shots.forEach(function (b) { b.style.cursor = 'default'; });
  }

  /* ---------- Videos: play muted while on screen, with a pause button.
     Visitors who prefer reduced motion start paused and press play. ---------- */
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.clip').forEach(function (clip) {
    var video = clip.querySelector('video');
    var toggle = clip.querySelector('.clip__toggle');
    if (!video || !toggle) return;
    var stoppedByVisitor = reduce;
    var label = function () { toggle.textContent = video.paused ? toggle.dataset.play : toggle.dataset.pause; };
    var play = function () { var p = video.play(); if (p && p.catch) p.catch(function () {}); };
    video.addEventListener('play', label);
    video.addEventListener('pause', label);
    toggle.addEventListener('click', function () {
      if (video.paused) { stoppedByVisitor = false; play(); } else { stoppedByVisitor = true; video.pause(); }
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { if (!stoppedByVisitor) play(); } else { video.pause(); }
        });
      }, { threshold: 0.5 }).observe(video);
    }
    label();
  });

  /* ---------- Copy the e-mail address ---------- */
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    var status = btn.closest('dl') ? btn.closest('dl').parentNode.querySelector('.contact__status') : null;
    btn.addEventListener('click', function () {
      var say = function (m) { if (status) { status.textContent = m; setTimeout(function () { status.textContent = ''; }, 2500); } };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(btn.dataset.copy).then(function () { say(btn.dataset.copied); }, function () { say(btn.dataset.failed); });
      } else { say(btn.dataset.failed); }
    });
  });

  /* ---------- Cookie choice (Google Consent Mode) ----------
     The Google tag in <head> starts with everything denied.
     Nothing is measured until the visitor accepts. */
  var CONSENT_KEY = 'farco-consent';
  var banner = document.querySelector('[data-consent-banner]');
  function storedChoice() { try { return localStorage.getItem(CONSENT_KEY); } catch (e) { return null; } }
  function clearGoogleCookies() {
    var host = location.hostname, parts = host.split('.');
    var domains = ['', host, '.' + host];
    if (parts.length > 2) domains.push('.' + parts.slice(-2).join('.'));
    document.cookie.split(';').forEach(function (entry) {
      var name = entry.split('=')[0].trim();
      if (name.indexOf('_ga') !== 0 && name.indexOf('_gcl') !== 0) return;
      domains.forEach(function (d) {
        document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + (d ? '; domain=' + d : '');
      });
    });
  }
  function setChoice(v) {
    try { localStorage.setItem(CONSENT_KEY, v); } catch (e) {}
    if (typeof gtag === 'function') gtag('consent', 'update', { analytics_storage: v, ad_storage: v, ad_user_data: v });
    if (v === 'denied') clearGoogleCookies();
    if (banner) banner.hidden = true;
  }
  if (banner) {
    if (storedChoice() === null) banner.hidden = false;
    banner.addEventListener('click', function (e) {
      var b = e.target.closest('[data-consent]');
      if (b) setChoice(b.dataset.consent);
    });
    document.querySelectorAll('[data-consent-open]').forEach(function (o) {
      o.addEventListener('click', function () {
        banner.hidden = false;
        var first = banner.querySelector('[data-consent]');
        if (first) first.focus();
      });
    });
  }

  /* ---------- Call and e-mail clicks as events and Ads conversions ---------- */
  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('a[href^="tel:"], a[href^="mailto:"]');
    if (!link || typeof gtag !== 'function') return;
    var isPhone = link.getAttribute('href').indexOf('tel:') === 0;
    gtag('event', isPhone ? 'phone_click' : 'email_click', { link_url: link.getAttribute('href') });
    var target = isPhone ? CFG.adsPhoneClick : CFG.adsEmailClick;
    if (target && storedChoice() === 'granted') {
      gtag('event', 'conversion', { send_to: target, value: 1.0, currency: 'EUR' });
    }
  });

  /* ---------- Quote form ----------
     Requests go to FARCO's lead system (leadsUrl in config.js): instant reply,
     alert to the owner, follow-up. If it can't be reached, Web3Forms e-mails the
     request instead. With neither, the visitor's e-mail app opens, filled in. */
  var refMatch = /[?&]r=([A-Fa-f0-9]{6})(?:&|$)/.exec(location.search);

  /* Phone photos are often 3 to 8 MB: send them at 1600 px, which is plenty to judge a roof. */
  function shrink(file) {
    if (!/^image\/(jpeg|png|webp)$/.test(file.type) || file.size < 600000 || !window.createImageBitmap) return Promise.resolve(file);
    return createImageBitmap(file).then(function (bmp) {
      var s = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
      var c = document.createElement('canvas');
      c.width = Math.round(bmp.width * s); c.height = Math.round(bmp.height * s);
      c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
      return new Promise(function (resolve) {
        c.toBlob(function (b) {
          resolve(b ? new File([b], file.name.replace(/\.[^.]+$/, '') + '.jpg', { type: 'image/jpeg' }) : file);
        }, 'image/jpeg', 0.82);
      });
    }).catch(function () { return file; });
  }

  function payload(form) {
    var data = new FormData(form);
    var input = form.querySelector('input[name="photos"]');
    var files = input && input.files ? Array.prototype.slice.call(input.files, 0, 5) : [];
    data.delete('photos');
    return Promise.all(files.map(shrink)).then(function (list) {
      list.forEach(function (f) { data.append('photos', f, f.name); });
      return data;
    });
  }

  document.querySelectorAll('[data-quote-form]').forEach(function (form) {
    var status = form.querySelector('.quote__status');
    var button = form.querySelector('.quote__submit');
    var ref = form.querySelector('input[name="ref"]');
    if (refMatch && ref) ref.value = refMatch[1].toUpperCase();

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.botcheck && form.botcheck.checked) return;
      if (!form.name.value.trim() || !form.phone.value.trim()) {
        status.textContent = form.dataset.invalid;
        return;
      }
      var lead = function () {
        if (typeof gtag === 'function') {
          gtag('event', 'generate_lead', { form_name: 'quote' });
          if (CFG.adsFormSubmit && storedChoice() === 'granted') {
            gtag('event', 'conversion', { send_to: CFG.adsFormSubmit, value: 1.0, currency: 'EUR' });
          }
        }
      };
      var useLeads = !!(CFG.leadsUrl && CFG.leadsKey);

      if (!useLeads && !CFG.web3formsKey) {
        var lines = [
          form.dataset.lName + ': ' + form.name.value,
          form.dataset.lPhone + ': ' + form.phone.value,
          form.dataset.lTown + ': ' + (form.town.value || '-'),
          form.dataset.lIssue + ': ' + (form.issue.value || '-'),
          '',
          form.message.value
        ];
        location.href = 'mailto:' + CFG.email + '?subject=' + encodeURIComponent(form.dataset.subject) +
          '&body=' + encodeURIComponent(lines.join('\n'));
        status.textContent = form.dataset.mailto;
        lead();
        return;
      }

      var viaLeads = function () {
        return payload(form).then(function (data) {
          data.append('key', CFG.leadsKey);
          data.append('page', location.pathname);
          if (/[?&]test=1(?:&|$)/.test(location.search)) data.append('test', '1');
          return fetch(CFG.leadsUrl, { method: 'POST', body: data });
        }).then(function (r) {
          if (!r.ok) throw new Error('lead system ' + r.status);
          return r.json();
        });
      };
      var viaWeb3 = function () {
        if (!CFG.web3formsKey) return Promise.reject(new Error('no backup'));
        var data = new FormData(form);
        ['photos', 'ref', 'lang'].forEach(function (k) { data.delete(k); });
        data.append('access_key', CFG.web3formsKey);
        data.append('subject', form.dataset.subject);
        data.append('from_name', 'Site FARCO Toiture');
        return fetch('https://api.web3forms.com/submit', { method: 'POST', headers: { Accept: 'application/json' }, body: data })
          .then(function (r) { return r.json(); })
          .then(function (d) { if (!d.success) throw new Error(d.message || 'send failed'); });
      };

      button.disabled = true;
      status.textContent = form.dataset.sending;
      (useLeads ? viaLeads().catch(viaWeb3) : viaWeb3())
        .then(function () {
          form.reset();
          status.textContent = form.dataset.success;
          lead();
        })
        .catch(function () { status.textContent = form.dataset.error; })
        .finally(function () { button.disabled = false; });
    });
  });
})();
