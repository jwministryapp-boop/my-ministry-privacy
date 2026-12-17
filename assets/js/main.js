function copyWalletText(id, btn) {
  var el = document.getElementById(id);
  if (!el) return;
  var copiedLabel = btn.getAttribute('data-copied') || 'Copied!';
  navigator.clipboard.writeText((el.textContent || el.innerText).trim()).then(function() {
    var old = btn.innerText;
    btn.innerText = copiedLabel;
    setTimeout(function() { btn.innerText = old; }, 2000);
  });
}

function toggleWalletQR(qrId) {
  var el = document.getElementById(qrId);
  if (el) el.classList.toggle('open');
}

function toggleLangDropdown(e) {
  e.stopPropagation();
  var dd = document.getElementById('lang-dropdown');
  if (dd) dd.classList.toggle('open');
}

function toggleMobileMenu() {
  var drawer = document.getElementById('mobile-drawer');
  var iconOpen = document.getElementById('burger-icon-open');
  var iconClose = document.getElementById('burger-icon-close');
  if (!drawer) return;
  var isOpen = drawer.classList.toggle('open');
  if (iconOpen && iconClose) {
    iconOpen.style.display = isOpen ? 'none' : 'block';
    iconClose.style.display = isOpen ? 'block' : 'none';
  }
}

function closeMobileMenu() {
  var drawer = document.getElementById('mobile-drawer');
  var iconOpen = document.getElementById('burger-icon-open');
  var iconClose = document.getElementById('burger-icon-close');
  if (drawer) drawer.classList.remove('open');
  if (iconOpen && iconClose) {
    iconOpen.style.display = 'block';
    iconClose.style.display = 'none';
  }
}

function filterScreenshots(mode, btn) {
  document.querySelectorAll('.filter-btn').forEach(function(b) {
    b.classList.remove('active');
  });
  btn.classList.add('active');

  document.querySelectorAll('.shot-card').forEach(function(card) {
    var theme = card.getAttribute('data-theme-shot');
    if (mode === 'ipad') {
      card.style.display = (theme === 'ipad') ? 'flex' : 'none';
    } else if (mode === 'duo') {
      card.style.display = (theme === 'duo') ? 'flex' : 'none';
    } else if (mode === 'all') {
      card.style.display = (theme === 'ipad' || theme === 'duo') ? 'none' : 'flex';
    } else {
      card.style.display = (theme === mode) ? 'flex' : 'none';
    }
  });
}

function switchScreenshotLanguage(folderName, displayLangName, badgeEl) {
  var prefix = document.body.getAttribute('data-prefix') || '.';
  var encodedFolder = encodeURIComponent(folderName);

  document.querySelectorAll('img[data-shot-file]').forEach(function(img) {
    var file = img.getAttribute('data-shot-file');
    img.onerror = function() {
      this.onerror = null;
      this.src = prefix + '/screenshots/English/' + file;
    };
    img.src = prefix + '/screenshots/' + encodedFolder + '/' + file;
  });

  var ind = document.getElementById('active-shot-lang-name');
  if (ind) ind.innerText = displayLangName;

  document.querySelectorAll('.loc-badge').forEach(function(b) {
    b.classList.remove('active-shot-lang');
  });
  if (badgeEl) badgeEl.classList.add('active-shot-lang');

  var screensSec = document.getElementById('screens');
  if (screensSec && badgeEl) {
    screensSec.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('.lang-pill').forEach(function(el) {
    el.addEventListener('click', function() {
      try { sessionStorage.setItem('jw_lang_selected', '1'); } catch(e) {}
    });
  });

  document.addEventListener('click', function() {
    var dd = document.getElementById('lang-dropdown');
    if (dd) dd.classList.remove('open');
  });

  // Показываем нижнюю мобильную плашку только после прокрутки первого экрана (360px)
  var stickyBar = document.querySelector('.sticky-mobile-bar');
  if (stickyBar) {
    window.addEventListener('scroll', function() {
      if (window.scrollY > 360) {
        stickyBar.classList.add('visible');
      } else {
        stickyBar.classList.remove('visible');
      }
    }, { passive: true });
  }
});

function switchChangelogTab(ver, btn) {
  document.querySelectorAll('.cl-tab').forEach(function(b) {
    b.classList.remove('active');
    b.setAttribute('aria-selected', 'false');
  });
  if (btn) {
    btn.classList.add('active');
    btn.setAttribute('aria-selected', 'true');
  }
  document.querySelectorAll('[data-cl-panel]').forEach(function(panel) {
    panel.style.display = (panel.getAttribute('data-cl-panel') === ver) ? 'grid' : 'none';
  });
}


document.addEventListener('DOMContentLoaded', function() {
  var grid = document.getElementById('jw-heatmap-grid');
  var readout = document.getElementById('jw-heatmap-readout');
  if (grid && readout) {
    var isRu = (document.documentElement.lang || '').toLowerCase().indexOf('ru') === 0;
    var months = isRu
      ? ['сен','окт','ноя','дек','янв','фев','мар','апр','май','июн','июл','авг']
      : ['Sep','Oct','Nov','Dec','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug'];
    var hrsMap = [0, 0.5, 1.5, 2.5, 4.0];
    var seed = 42;
    function nextRand() {
      seed = (seed * 1664525 + 1013904223) % 4294967296;
      return seed / 4294967296;
    }
    var frag = document.createDocumentFragment();
    for (var i = 0; i < 364; i++) {
      var r = nextRand();
      var lvl = r < 0.36 ? 0 : (r < 0.56 ? 1 : (r < 0.78 ? 2 : (r < 0.92 ? 3 : 4)));
      var mIdx = Math.min(11, Math.floor(i / 30.4));
      var dayNum = (i % 30) + 1;
      var hVal = hrsMap[lvl];
      var cell = document.createElement('div');
      cell.className = 'hm-cell';
      cell.setAttribute('data-lvl', String(lvl));
      var label = isRu
        ? (dayNum + ' ' + months[mIdx] + ' — ' + (hVal ? hVal + ' ч служения' : 'выходной'))
        : (months[mIdx] + ' ' + dayNum + ' — ' + (hVal ? hVal + ' h field service' : 'rest day'));
      cell.setAttribute('title', label);
      (function(txt) {
        cell.addEventListener('mouseenter', function() { readout.innerText = txt; });
        cell.addEventListener('click', function() { readout.innerText = txt; });
      })(label);
      frag.appendChild(cell);
    }
    grid.appendChild(frag);
  }
});

function toggleReviewsMarquee(btn) {
  var wrap = document.getElementById('reviews-marquee-wrap');
  if (!wrap) return;
  var isPaused = wrap.classList.toggle('paused');
  if (btn) {
    btn.setAttribute('aria-pressed', isPaused ? 'true' : 'false');
    var pauseTxt = btn.getAttribute('data-pause') || '❚❚ Pause';
    var playTxt = btn.getAttribute('data-play') || '▶ Resume';
    btn.innerText = isPaused ? playTxt : pauseTxt;
  }
}

document.addEventListener('DOMContentLoaded', function() {
  if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }
  var groups = document.querySelectorAll('.apple-bento-grid, .feat-grid, .seo-grid, .shots-grid, .faq-list, .heatmap-card, .final-cta-card');
  var io = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (!entry.isIntersecting) return;
      var items = entry.target.querySelectorAll('.stagger-item');
      if (items.length) {
        items.forEach(function(el, idx) {
          el.style.transitionDelay = Math.min(idx * 70, 420) + 'ms';
          el.classList.add('revealed');
        });
      } else if (entry.target.classList.contains('stagger-item')) {
        entry.target.classList.add('revealed');
      }
      io.unobserve(entry.target);
    });
  }, { threshold: 0.08, rootMargin: '0px 0px -30px 0px' });

  groups.forEach(function(g) {
    var children = g.querySelectorAll(':scope > article, :scope > .feat-card, :scope > .ab-card, :scope > details');
    if (children.length) {
      children.forEach(function(ch) { ch.classList.add('stagger-item'); });
    } else {
      g.classList.add('stagger-item');
    }
    io.observe(g);
  });
});

function toggleSpotlightTags(btn) {
  var drawer = document.getElementById('sp-tags-drawer');
  if (!drawer) return;
  var isOpen = drawer.classList.toggle('open');
  if (btn) btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
}

document.addEventListener('DOMContentLoaded', function() {
  var qEl = document.getElementById('sp-live-query');
  var drawer = document.getElementById('sp-tags-drawer');
  if (!qEl || !drawer) return;
  var tags = Array.prototype.map.call(drawer.querySelectorAll('.seo-tag'), function(el) {
    return (el.textContent || el.innerText || '').trim();
  }).filter(Boolean);
  if (!tags.length) return;
  qEl.textContent = tags[0];
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var idx = 0;
  setInterval(function() {
    idx = (idx + 1) % tags.length;
    qEl.style.opacity = '0';
    setTimeout(function() {
      qEl.textContent = tags[idx];
      qEl.style.opacity = '1';
    }, 220);
  }, 3000);
});

/* === Live Dynamic Island Timer + Spotlight Glow + Hero Scroll Choreography === */
var _diSeconds = 0;
var _diInterval = null;

function _renderDemoTime() {
  var el = document.getElementById('di-time');
  if (!el) return;
  var h = String(Math.floor(_diSeconds / 3600)).padStart(2, '0');
  var m = String(Math.floor((_diSeconds % 3600) / 60)).padStart(2, '0');
  var s = String(_diSeconds % 60).padStart(2, '0');
  el.textContent = h + ':' + m + ':' + s;
}

function toggleDemoTimer() {
  var box = document.getElementById('live-island-demo');
  var btn = document.getElementById('di-toggle');
  if (_diInterval) {
    clearInterval(_diInterval);
    _diInterval = null;
    if (box) box.classList.remove('running');
    if (btn) btn.textContent = '▶';
  } else {
    if (box) box.classList.add('running');
    if (btn) btn.textContent = '❚❚';
    _diInterval = setInterval(function() {
      _diSeconds += 1;
      _renderDemoTime();
    }, 1000);
  }
}

function addDemoMinutes(mins) {
  _diSeconds += mins * 60;
  _renderDemoTime();
}

function resetDemoTimer() {
  if (_diInterval) {
    clearInterval(_diInterval);
    _diInterval = null;
  }
  _diSeconds = 0;
  _renderDemoTime();
  var box = document.getElementById('live-island-demo');
  var btn = document.getElementById('di-toggle');
  if (box) box.classList.remove('running');
  if (btn) btn.textContent = '▶';
}

document.addEventListener('DOMContentLoaded', function() {
  // Mouse-following spotlight glow on Bento & Feature cards
  document.querySelectorAll('.ab-card, .feat-card').forEach(function(card) {
    card.addEventListener('mousemove', function(e) {
      var rect = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - rect.left) + 'px');
      card.style.setProperty('--my', (e.clientY - rect.top) + 'px');
    }, { passive: true });
  });

  // Subtle Scroll-Driven Choreography on Hero Phones
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var phones = document.querySelectorAll('.hero-phones .hero-phone');
    if (phones.length === 3) {
      var ticking = false;
      window.addEventListener('scroll', function() {
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(function() {
          var y = Math.min(window.scrollY, 420);
          var ratio = y / 420;
          phones[0].style.transform = 'translate3d(' + (-ratio * 14).toFixed(1) + 'px, ' + (ratio * 10).toFixed(1) + 'px, 0)';
          phones[1].style.transform = 'scale(1.05) translate3d(0, ' + (-ratio * 14).toFixed(1) + 'px, 0)';
          phones[2].style.transform = 'translate3d(' + (ratio * 14).toFixed(1) + 'px, ' + (ratio * 10).toFixed(1) + 'px, 0)';
          ticking = false;
        });
      }, { passive: true });
    }
  }
});

function filterLangMenu(q) {
  var term = (q || '').toLowerCase().trim();
  document.querySelectorAll('#lang-dropdown .lang-pill').forEach(function(a) {
    var txt = (a.textContent || a.innerText || '').toLowerCase();
    a.style.display = (!term || txt.indexOf(term) !== -1) ? 'flex' : 'none';
  });
}

function updateOledCompare(val) {
  var overlay = document.getElementById('oled-img-overlay');
  var handle = document.getElementById('oled-handle');
  if (overlay) overlay.style.clipPath = 'inset(0 0 0 ' + val + '%)';
  if (handle) handle.style.left = val + '%';
}

document.addEventListener('DOMContentLoaded', function() {
  var bar = document.getElementById('read-progress-bar');
  if (bar) {
    window.addEventListener('scroll', function() {
      var doc = document.documentElement;
      var maxScroll = (doc.scrollHeight - doc.clientHeight) || 1;
      var pct = Math.min(100, Math.max(0, (window.scrollY / maxScroll) * 100));
      bar.style.width = pct.toFixed(1) + '%';
    }, { passive: true });
  }
});

/* === ULTRA UI PACK JS === */
function updateGardenUI() {
  const cbs = document.querySelectorAll('.garden-cb');
  if (!cbs.length) return;
  let checked = 0;
  cbs.forEach(cb => { if (cb.checked) checked++; });
  const ring = document.getElementById('garden-ring');
  const plant = document.getElementById('garden-plant');
  const status = document.getElementById('garden-status');
  const circ = 427.2;
  if (ring) ring.style.strokeDashoffset = String(circ - (circ * checked / cbs.length));
  if (plant) {
    plant.classList.remove('lvl-1', 'lvl-2', 'lvl-3');
    if (checked > 0) plant.classList.add('lvl-' + checked);
  }
  if (status) {
    status.textContent = checked === cbs.length ? status.dataset.done : (checked + ' / ' + cbs.length);
    if (checked === 0) status.textContent = status.dataset.hint;
  }
}

function renderAptDemo() {
  const entEl = document.getElementById('apt-ent');
  const flrEl = document.getElementById('apt-flr');
  const grid = document.getElementById('apt-demo-grid');
  if (!entEl || !flrEl || !grid) return;
  const ent = parseInt(entEl.value, 10);
  const flr = parseInt(flrEl.value, 10);
  const ev = document.getElementById('apt-ent-val');
  const fv = document.getElementById('apt-flr-val');
  if (ev) ev.textContent = ent;
  if (fv) fv.textContent = flr;
  const total = ent * flr * 2;
  grid.innerHTML = '';
  for (let i = 1; i <= total; i++) {
    const btn = document.createElement('button');
    btn.type = 'button';
    const st = (i % 7 === 0) ? 2 : ((i % 3 === 0) ? 1 : 0);
    btn.className = 'apt-cell st-' + st;
    btn.dataset.st = String(st);
    btn.textContent = String(i);
    btn.onclick = function() {
      const next = (parseInt(this.dataset.st, 10) + 1) % 3;
      this.dataset.st = String(next);
      this.className = 'apt-cell st-' + next;
    };
    grid.appendChild(btn);
  }
}

function setVsMode(mode) {
  const card = document.getElementById('vs-toggle-card');
  if (!card) return;
  card.querySelectorAll('.vs-btn').forEach(b => b.classList.toggle('active', b.dataset.vs === mode));
  const oldP = card.querySelector('.vs-panel-old');
  const newP = card.querySelector('.vs-panel-new');
  if (oldP) oldP.classList.toggle('active', mode === 'old');
  if (newP) newP.classList.toggle('active', mode === 'new');
}

document.addEventListener('DOMContentLoaded', function() {
  renderAptDemo();

  // #6 Sticky iPhone Scroll Storytelling
  const steps = document.querySelectorAll('.story-step');
  const screens = document.querySelectorAll('.story-screen');
  function activateStep(idx) {
    steps.forEach(s => s.classList.toggle('active', Number(s.dataset.step) === idx));
    screens.forEach(sc => sc.classList.toggle('active', Number(sc.dataset.screen) === idx));
  }
  steps.forEach(s => s.addEventListener('click', () => activateStep(Number(s.dataset.step))));
  if (steps.length && 'IntersectionObserver' in window) {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (e.isIntersecting) activateStep(Number(e.target.dataset.step));
      });
    }, { rootMargin: '-38% 0px -38% 0px', threshold: 0.1 });
    steps.forEach(s => obs.observe(s));
  }

  // #7 Magnetic Buttons (desktop hover only)
  if (window.matchMedia('(hover: hover)').matches && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.querySelectorAll('.btn-primary, .btn-secondary').forEach(btn => {
      btn.addEventListener('mousemove', function(e) {
        const r = this.getBoundingClientRect();
        const dx = (e.clientX - (r.left + r.width / 2)) * 0.14;
        const dy = (e.clientY - (r.top + r.height / 2)) * 0.18;
        this.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
      });
      btn.addEventListener('mouseleave', function() {
        this.style.transform = '';
      });
    });
  }
});

/* === Mobile Story Sync & Lang Preview Sync === */
document.addEventListener('DOMContentLoaded', function() {
  // 1. Синхронизация горизонтального скролла карточек на мобильных с экраном iPhone
  const stepsWrap = document.querySelector('#screens .story-steps');
  const steps = document.querySelectorAll('#screens .story-step');
  const screens = document.querySelectorAll('#screens .story-screen');

  function setActiveStory(idx) {
    steps.forEach(s => s.classList.toggle('active', Number(s.dataset.step) === idx));
    screens.forEach(sc => sc.classList.toggle('active', Number(sc.dataset.screen) === idx));
  }

  if (stepsWrap && steps.length) {
    let scrollTimer;
    stepsWrap.addEventListener('scroll', function() {
      if (window.innerWidth > 860) return;
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(function() {
        const wrapRect = stepsWrap.getBoundingClientRect();
        const center = wrapRect.left + wrapRect.width / 2;
        let bestIdx = 0;
        let bestDist = Infinity;
        steps.forEach(s => {
          const r = s.getBoundingClientRect();
          const dist = Math.abs((r.left + r.width / 2) - center);
          if (dist < bestDist) {
            bestDist = dist;
            bestIdx = Number(s.dataset.step);
          }
        });
        setActiveStory(bestIdx);
      }, 60);
    }, { passive: true });

    steps.forEach(s => {
      s.addEventListener('click', function() {
        const idx = Number(this.dataset.step);
        setActiveStory(idx);
        if (window.innerWidth <= 860) {
          this.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
        }
      });
    });
  }

  // 2. Переключение языка скриншотов в блоке "Полная локализация" -> обновляем .story-screen
  document.addEventListener('click', function(e) {
    const btn = e.target.closest('[data-folder], [data-lang-folder], .lang-pill, .lang-btn, .lang-chip');
    if (!btn) return;
    const folder = btn.getAttribute('data-folder') || btn.getAttribute('data-lang-folder');
    if (!folder) return;
    document.querySelectorAll('.story-screen').forEach(img => {
      const src = img.getAttribute('src') || '';
      if (src.includes('/screenshots/') || src.startsWith('screenshots/')) {
        img.setAttribute('src', src.replace(/(screenshots\/)[^\/]+(\/)/, '$1' + folder + '$2'));
      }
    });
  });
});

/* === Mobile Story Arrows & Counter === */
function updateStoryCounter(idx, total) {
  const el = document.getElementById('story-nav-counter');
  if (el) el.textContent = (idx + 1) + ' / ' + total;
}
function stepStoryMobile(delta) {
  const steps = Array.from(document.querySelectorAll('#screens .story-step'));
  if (!steps.length) return;
  let cur = steps.findIndex(s => s.classList.contains('active'));
  if (cur < 0) cur = 0;
  const next = (cur + delta + steps.length) % steps.length;
  steps[next].click();
}
document.addEventListener('DOMContentLoaded', function() {
  const steps = document.querySelectorAll('#screens .story-step');
  if (!steps.length) return;
  const obs = new MutationObserver(function() {
    steps.forEach((s, i) => {
      if (s.classList.contains('active')) updateStoryCounter(i, steps.length);
    });
  });
  steps.forEach(s => obs.observe(s, { attributes: true, attributeFilter: ['class'] }));
});

/* === Mobile Swipe + Auto Lang Sync via MutationObserver === */
document.addEventListener('DOMContentLoaded', function() {
  // 1. Свайп пальцем влево/вправо по блоку #screens-story-tour на мобильном
  const tour = document.getElementById('screens-story-tour');
  if (tour) {
    let sx = 0, sy = 0;
    tour.addEventListener('touchstart', function(e) {
      if (e.touches.length === 1) {
        sx = e.touches[0].clientX;
        sy = e.touches[0].clientY;
      }
    }, { passive: true });
    tour.addEventListener('touchend', function(e) {
      if (window.innerWidth > 860 || !e.changedTouches.length) return;
      const dx = e.changedTouches[0].clientX - sx;
      const dy = e.changedTouches[0].clientY - sy;
      if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy)) {
        stepStoryMobile(dx < 0 ? 1 : -1);
      }
    }, { passive: true });
  }

  // 2. Следим за сменой src у картинок в шторке Light/OLED и синхронизируем все .story-screen
  function syncStoryLangFromSrc(src) {
    const m = (src || '').match(/screenshots\/([^\/]+)\//);
    if (!m) return;
    const folder = m[1];
    document.querySelectorAll('.story-screen').forEach(img => {
      const cur = img.getAttribute('src') || '';
      const updated = cur.replace(/(screenshots\/)[^\/]+(\/)/, '$1' + folder + '$2');
      if (updated !== cur) img.setAttribute('src', updated);
    });
  }

  const oledImgs = document.querySelectorAll('#screens img[src*="screenshots/"]:not(.story-screen)');
  if (oledImgs.length && 'MutationObserver' in window) {
    const mo = new MutationObserver(function(muts) {
      muts.forEach(m => {
        if (m.type === 'attributes' && m.attributeName === 'src') {
          syncStoryLangFromSrc(m.target.getAttribute('src'));
        }
      });
    });
    oledImgs.forEach(img => mo.observe(img, { attributes: true, attributeFilter: ['src'] }));
  }
});


/* === JWMINISTRY_MOBILE_MENU_GP_PATCH === */
function toggleMobileMenu() {
  const drawer = document.getElementById('mobile-drawer');
  const backdrop = document.getElementById('mobile-menu-backdrop');
  const iconOpen = document.getElementById('burger-icon-open');
  const iconClose = document.getElementById('burger-icon-close');
  const btn = document.querySelector('.mobile-menu-btn');
  if (!drawer) return;

  const isOpen = drawer.classList.toggle('open');
  if (backdrop) backdrop.classList.toggle('open', isOpen);
  drawer.setAttribute('aria-hidden', String(!isOpen));
  if (btn) btn.setAttribute('aria-expanded', String(isOpen));
  if (iconOpen) iconOpen.style.display = isOpen ? 'none' : 'block';
  if (iconClose) iconClose.style.display = isOpen ? 'block' : 'none';
  document.body.style.overflow = isOpen ? 'hidden' : '';
}

function closeMobileMenu() {
  const drawer = document.getElementById('mobile-drawer');
  const backdrop = document.getElementById('mobile-menu-backdrop');
  const iconOpen = document.getElementById('burger-icon-open');
  const iconClose = document.getElementById('burger-icon-close');
  const btn = document.querySelector('.mobile-menu-btn');
  if (!drawer) return;

  drawer.classList.remove('open');
  if (backdrop) backdrop.classList.remove('open');
  drawer.setAttribute('aria-hidden', 'true');
  if (btn) btn.setAttribute('aria-expanded', 'false');
  if (iconOpen) iconOpen.style.display = 'block';
  if (iconClose) iconClose.style.display = 'none';
  document.body.style.overflow = '';
}

document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') closeMobileMenu();
});

window.addEventListener('resize', function () {
  if (window.innerWidth > 1160) closeMobileMenu();
});

document.addEventListener('DOMContentLoaded', function () {
  const stickyBtn = document.getElementById('sticky-store-btn');
  if (stickyBtn && /Android/i.test(navigator.userAgent)) {
    const androidUrl = stickyBtn.getAttribute('data-android-url');
    if (androidUrl) {
      stickyBtn.href = androidUrl;
      stickyBtn.textContent = '▶ Google Play';
    }
  }
});


/* === JWMINISTRY_QR_SWITCH_JS === */
function switchHeroQR(platform, btn) {
  var img = document.getElementById('hero-qr-img');
  var link = document.getElementById('hero-qr-link');
  var title = document.getElementById('hero-qr-title');
  if (!img || !link) return;
  var isAndroid = platform === 'android';
  img.src = isAndroid ? img.dataset.androidSrc : img.dataset.iosSrc;
  link.href = isAndroid ? img.dataset.androidUrl : img.dataset.iosUrl;
  if (title) title.textContent = isAndroid ? 'QR Google Play' : 'QR App Store';
  var pills = btn && btn.parentElement ? btn.parentElement.querySelectorAll('.qr-pill') : [];
  pills.forEach(function (p) { p.classList.toggle('active', p === btn); });
}
