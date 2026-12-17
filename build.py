#!/usr/bin/env python3
from datetime import date
import os
import re
import json
from urllib.parse import quote

BASE = os.path.dirname(os.path.abspath(__file__))
SVG_ICONS = {"timer": "<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"12\" cy=\"13\" r=\"8\"/><path d=\"M12 9v4l2.5 2.5\"/><path d=\"M9 2h6\"/></svg>", "book": "<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 19.5A2.5 2.5 0 0 1 6.5 17H20\"/><path d=\"M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z\"/></svg>", "chart": "<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M18 20V10\"/><path d=\"M12 20V4\"/><path d=\"M6 20v-6\"/></svg>", "calendar": "<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><rect x=\"3\" y=\"4\" width=\"18\" height=\"18\" rx=\"3\"/><line x1=\"16\" y1=\"2\" x2=\"16\" y2=\"6\"/><line x1=\"8\" y1=\"2\" x2=\"8\" y2=\"6\"/><line x1=\"3\" y1=\"10\" x2=\"21\" y2=\"10\"/></svg>", "map": "<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><polygon points=\"1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6\"/><line x1=\"8\" y1=\"2\" x2=\"8\" y2=\"18\"/><line x1=\"16\" y1=\"6\" x2=\"16\" y2=\"22\"/></svg>", "shield": "<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z\"/><path d=\"M9 12l2 2 4-4\"/></svg>"}
FEATURE_ICON_KEYS = ["timer", "book", "chart", "calendar", "map", "shield"]


with open(os.path.join(BASE, "config.json"), "r", encoding="utf-8") as f:
    CFG = json.load(f)

with open(os.path.join(BASE, "templates/page.html"), "r", encoding="utf-8") as f:
    TEMPLATE = f.read()

LANGS = {}
for code in CFG["supported_langs"]:
    with open(os.path.join(BASE, f"locales/{code}.json"), "r", encoding="utf-8") as f:
        LANGS[code] = json.load(f)

# Проверяем наличие скриншотов в папке screenshots/iPad
IPAD_DIR = os.path.join(BASE, "screenshots", "iPad")
IPAD_FILES = []
if os.path.isdir(IPAD_DIR):
    IPAD_FILES = sorted([
        fn for fn in os.listdir(IPAD_DIR)
        if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    ])


# Проверяем наличие скриншотов в папке screenshots/Duo (iPhone Duo)
DUO_DIR = os.path.join(BASE, "screenshots", "Duo")
DUO_FILES = []
if os.path.isdir(DUO_DIR):
    DUO_FILES = sorted([
        fn for fn in os.listdir(DUO_DIR)
        if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    ])


def get_ga_script():
    ga_id = CFG.get("ga_measurement_id", "").strip()
    if not ga_id or "XXXX" in ga_id:
        return ""
    if ga_id.startswith("GTM-"):
        return f"""<!-- Google Tag Manager -->
  <script>
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({{'gtm.start': new Date().getTime(), event: 'gtm.js'}});
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
  </script>
  <script async src="https://www.googletagmanager.com/gtm.js?id={ga_id}"></script>"""
    return f"""<!-- Google Analytics 4 -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{ga_id}');
  </script>"""


def build_clean_v23_sections(code, d, prefix):
    ui = d.get("v23_ui", LANGS["en"].get("v23_ui", {}))
    sec_hm = f"""<section id="service-year-heatmap">
      <div class="container">
        <div class="heatmap-card">
          <div class="heatmap-top">
            <div>
              <span class="heatmap-kicker">{ui.get("hm_kicker", "")}</span>
              <h2>{ui.get("hm_title", "")}</h2>
              <p>{ui.get("hm_sub", "")}</p>
            </div>
            <div class="heatmap-stats">
              <div class="hm-pill"><strong>{ui.get("hm_s1_v", "604 h")}</strong><span>{ui.get("hm_s1_l", "")}</span></div>
              <div class="hm-pill"><strong>{ui.get("hm_s2_v", "231")}</strong><span>{ui.get("hm_s2_l", "")}</span></div>
              <div class="hm-pill"><strong>{ui.get("hm_s3_v", "+4.0 h")}</strong><span>{ui.get("hm_s3_l", "")}</span></div>
            </div>
          </div>
          <div class="heatmap-scroll">
            <div class="heatmap-grid" id="jw-heatmap-grid" aria-label="365-day activity heatmap"></div>
          </div>
          <div class="heatmap-footer">
            <span class="heatmap-readout" id="jw-heatmap-readout">{ui.get("hm_hint", "")}</span>
            <span class="heatmap-legend">{ui.get("hm_less", "Less")} <i style="background:#ECE8F4"></i><i style="background:#D7C6EB"></i><i style="background:#B18BD9"></i><i style="background:#8A56C2"></i><i style="background:#5B2E8A"></i> {ui.get("hm_more", "More")}</span>
          </div>
        </div>
      </div>
    </section>"""

    sec_cta = f"""<section id="final-cta">
      <div class="container">
        <div class="final-cta-card">
          <div class="final-cta-left">
            <div class="final-cta-brand">
              <img src="{prefix}/assets/logo.png" alt="JW Ministry" width="52" height="52" loading="lazy" />
              <strong>JW Ministry v{CFG["version"]}</strong>
            </div>
            <h2>{ui.get("cta_h2", "")}</h2>
            <p>{ui.get("cta_p", "")}</p>
            <div class="cta-row">
              <div class="store-badges-row store-badges-center"><a href="{CFG["app_store_url"]}" class="store-badge" target="_blank" rel="noopener"><svg class="sb-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M15.97 6.33c.64-.78 1.08-1.86.96-2.94-.93.04-2.06.62-2.72 1.4-.58.68-1.1 1.78-.96 2.84 1.04.08 2.08-.52 2.72-1.3z"/></svg><span class="sb-text"><span class="sb-sub">Download on the</span><span class="sb-main">App Store</span></span></a><a href="{CFG["google_play_url"]}" class="store-badge" target="_blank" rel="noopener"><svg class="sb-icon" viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M3.61 1.814L13.793 12 3.61 22.186a1.2 1.2 0 0 1-.61-1.04V2.854c0-.44.23-.84.61-1.04z"/><path fill="#34A853" d="M17.24 8.553L13.793 12 3.61 1.814c.36-.2.8-.2 1.18.02l12.45 6.719z"/><path fill="#FBBC04" d="M20.43 10.275c.76.41.76 1.5 0 1.91l-3.19 1.722L13.793 12l3.447-3.447 3.19 1.722z"/><path fill="#EA4335" d="M17.24 15.447L4.79 22.166c-.38.22-.82.22-1.18.02L13.793 12l3.447 3.447z"/></svg><span class="sb-text"><span class="sb-sub">GET IT ON</span><span class="sb-main">Google Play</span></span></a></div>
            </div>
            <div class="final-cta-meta">{ui.get("cta_meta", "")}</div>
          </div>
          <div class="final-cta-qr">
            <img src="{prefix}/assets/img/qr-appstore.png" alt="QR App Store JW Ministry" width="120" height="120" loading="lazy" />
            <span>{ui.get("cta_qr_lbl", "")}</span>
          </div>
        </div>
      </div>
    </section>"""
    return sec_hm, sec_cta

def build_apple_and_reviews(code, d):
    ui = d.get("v23_ui", LANGS["en"].get("v23_ui", {}))
    b_cards_html = "".join([
        f'<article class="ab-card {span}"><div><span class="ab-kicker">{kicker}</span><div class="ab-big-num">{num}</div></div><div><h3>{title}</h3><p>{desc}</p></div></article>'
        for span, num, kicker, title, desc in ui.get("bento_cards", [])
    ])
    sec_apple = f"""<section id="apple-highlights">
      <div class="container">
        <div class="sec-head">
          <h2>{ui.get("bento_head_t", "")}</h2>
          <p>{ui.get("bento_head_s", "")}</p>
        </div>
        <div class="apple-bento-grid">{b_cards_html}</div>
      </div>
    </section>"""

    def make_cards(lst):
        return "".join([
            f'<article class="rev-pro-card"><div><div class="rev-pro-stars" aria-label="5 out of 5 stars">★★★★★</div><div class="rev-pro-title">{t}</div><p class="rev-pro-body">{b}</p></div><div class="rev-pro-meta">{a}</div></article>'
            for t, b, a in lst
        ])

    r1_html = make_cards(ui.get("rev_row1", []))
    r2_html = make_cards(ui.get("rev_row2", []))
    pause_lbl = ui.get("pause_lbl", "❚❚ Pause motion")
    play_lbl = ui.get("play_lbl", "▶ Resume motion")
    marquee_html = f"""<div class="reviews-marquee-wrap" id="reviews-marquee-wrap">
          <div class="marquee-bar">
            <button class="marquee-pause-btn" type="button" data-pause="{pause_lbl}" data-play="{play_lbl}" onclick="toggleReviewsMarquee(this)" aria-pressed="false">{pause_lbl}</button>
          </div>
          <div class="marquee-rows">
            <div class="marquee-row">
              <div class="marquee-track">{r1_html}{r1_html}</div>
            </div>
            <div class="marquee-row reverse">
              <div class="marquee-track">{r2_html}{r2_html}</div>
            </div>
          </div>
        </div>"""
    return sec_apple, marquee_html

def get_pillar_infographic(idx, code):
    ui = LANGS.get(code, LANGS["en"]).get("v23_ui", LANGS["en"].get("v23_ui", {}))
    if idx == 0:
        return f"""<div class="pi-viz pi-bars">
            <div class="pi-row"><span>{ui.get("pi_lbl1", "Actual: 50 h / 50 h")}</span><strong>100%</strong></div>
            <div class="pi-track"><div class="pi-fill" style="--w:94%"></div></div>
            <div class="pi-row"><span>{ui.get("pi_lbl2", "Service Year: 604 / 600 h")}</span><strong>{ui.get("pi_plus", "+4 h")}</strong></div>
            <div class="pi-track"><div class="pi-fill pi-fill-soft" style="--w:100%"></div></div>
          </div>"""
    if idx == 1:
        return f"""<div class="pi-viz pi-aux">
            <div class="pi-chips"><span class="pi-chip">{ui.get("pi_b1", "15 h")}</span><span class="pi-chip active">{ui.get("pi_b2", "30 h")}</span></div>
            <div class="pi-notif"><span class="pi-dot"></span><span>{ui.get("pi_rem", "1st · 20:00 — Submit Report")}</span></div>
          </div>"""
    if idx == 2:
        return f"""<div class="pi-viz pi-terr">
            <div class="pi-terr-head"><span>{ui.get("pi_terr", "Territory A-8 · Building 1")}</span><strong>12 / 16</strong></div>
            <div class="pi-apts">
              <i class="a-ok"></i><i class="a-ok"></i><i class="a-nh"></i><i class="a-ok"></i>
              <i class="a-rv"></i><i class="a-ok"></i><i class="a-nh"></i><i class="a-ok"></i>
            </div>
          </div>"""
    return f"""<div class="pi-viz pi-study">
        <div class="pi-study-top"><strong>{ui.get("pi_study_b", "Enjoy Life Forever!")}</strong><span>{ui.get("pi_study_t", "Lesson 24 · Section 3")}</span></div>
        <div class="pi-track"><div class="pi-fill" style="--w:68%"></div></div>
      </div>"""


def build_ultra_ui_sections(code, d, prefix):
    is_ru = (code == "ru")
    sf = d.get("shot_folder", "English")
    base_img = f"{prefix}/screenshots/{sf}" if prefix else f"screenshots/{sf}"

    if is_ru:
        st_kicker = "СКРОЛЛ-ТУР ПО ПРИЛОЖЕНИЮ"
        st_title = "Всё служение — в одном касании"
        st_steps = [
            ("01 · Таймер и Live Activities", "Запускайте служение прямо с экрана блокировки", "Live Activities и Dynamic Island считают минуты с точностью до секунды, а кнопки + / − позволяют мгновенно поправить время.", f"{base_img}/1.jpg"),
            ("02 · Календарь пионера", "Умная цель 15, 30, 50 или 100 часов", "Приложение само распределяет норму по дням, учитывает часы в зачёт и показывает ваш запас на весь служебный год.", f"{base_img}/2.jpg"),
            ("03 · Ежемесячный отчёт", "Готовый отчёт в одно касание", "Автоматический подсчёт часов, минут и часов в зачёт с мягким напоминанием 1-го числа месяца.", f"{base_img}/3.jpg"),
            ("04 · Участки и дома", "Многоквартирные дома без бумажных записок", "Создавайте подъезды за пару секунд, отмечайте квартиры и получайте напоминание за 2 недели до сдачи участка.", f"{base_img}/4.jpg"),
            ("05 · Повторные посещения", "Вся история бесед всегда под рукой", "Сохраняйте адреса, заметки и темы прошлых разговоров — всё хранится локально и работает 100% офлайн.", f"{base_img}/5.jpg"),
            ("06 · Чтение Библии", "66 книг и 6 маршрутов, включая «За год»", "Отмечайте прочитанные главы, следите за духовными привычками и открывайте нужный стих прямо в JW Library.", f"{base_img}/6.jpg"),
            ("07 · OLED Тёмная тема", "Комфорт для глаз днём и вечером", "Настоящий чёрный цвет для OLED-экранов iPhone экономит заряд батареи и выглядит безупречно.", f"{base_img}/7.jpg"),
            ("08 · Статистика и цели", "Вся картина служебного года", "Тепловая карта активности за 365 дней, «Духовный сад» и наглядный темп выполнения годовой нормы.", f"{base_img}/8.jpg"),
        ]
        lab_kicker = "ПОПРОБУЙТЕ ПРЯМО СЕЙЧАС"
        lab_title = "Интерактивные фишки v2.3"
        lab_sub = "Понажимайте на элементы ниже — точно так же легко и приятно всё работает на iPhone."
        g_tag = "НОВОЕ В v2.3"
        g_title = "Духовный сад"
        g_desc = "Отметьте дела на сегодня и посмотрите, как оживает ваш прогресс:"
        g_tasks = ["Стих на день", "Чтение Библии", "Служение"]
        g_done = "Сад расцвёл! 100% на сегодня"
        g_hint = "Отметьте задачи выше"
        a_tag = "ГЕНЕРАТОР ДОМОВ"
        a_title = "Участки без бумаги"
        a_desc = "Подвигайте ползунки и нажмите на любую квартиру, чтобы сменить статус:"
        a_ent = "Подъезды"
        a_flr = "Этажи"
        a_leg = ["Не было дома", "Беседа", "Повторный визит"]
        vs_kicker = "ДО И ПОСЛЕ"
        vs_title = "Бумажный блокнот vs JW Ministry"
        vs_btn_old = "Раньше (Блокнот)"
        vs_btn_new = "JW Ministry"
        vs_old_items = [
            ("Записки в кармане", "Легко потерять адрес или забыть, на каком уроке остановились"),
            ("Подсчёт на калькуляторе", "В конце месяца приходится складывать минуты вручную"),
            ("Забытый отчёт", "Вспоминаете про отчёт только после напоминания"),
            ("Нет общей картины", "Сложно понять, успеваете ли выполнить годовую норму пионера")
        ]
        vs_new_items = [
            ("Всё в iPhone и iPad", "Участки, визиты и изучающие всегда под рукой — даже без интернета"),
            ("Отчёт в 1 касание", "Автоматический подсчёт часов, минут и часов в зачёт"),
            ("Умные напоминания", "Мягкое уведомление 1-го числа — отчёт готов за 2 секунды"),
            ("Тепловая карта 365 дней", "Наглядный прогресс служебного года и прогноз темпа")
        ]
    else:
        st_kicker = "INTERACTIVE WALKTHROUGH"
        st_title = "Your entire ministry, one tap away"
        st_steps = [
            ("01 · Timer & Live Activities", "Track service right from the Lock Screen", "Live Activities and Dynamic Island keep your time accurate, while instant + / − buttons let you adjust minutes effortlessly.", f"{base_img}/1.jpg"),
            ("02 · Pioneer Calendar", "Smart 15, 30, 50 or 100-hour goals", "Automatically paces your daily target, tracks credit hours, and shows your exact surplus for the service year.", f"{base_img}/2.jpg"),
            ("03 · Monthly Report", "Ready to share in one tap", "Automatic totals for hours, minutes, and credit hours with a gentle 1st-of-month reminder.", f"{base_img}/3.jpg"),
            ("04 · Territories & Buildings", "Apartment grids without paper notes", "Generate multi-story buildings in seconds, track doors, and get reminded 2 weeks before a territory is due.", f"{base_img}/4.jpg"),
            ("05 · Return Visits & Studies", "Every conversation right at your fingertips", "Keep addresses, notes, and study lessons organized — stored privately on your device, 100% offline.", f"{base_img}/5.jpg"),
            ("06 · Bible Reading", "66 books & 6 plans including 1-Year", "Check off chapters, build daily spiritual habits, and jump straight to the verse in JW Library.", f"{base_img}/6.jpg"),
            ("07 · True OLED Dark Mode", "Easy on the eyes, day and night", "Pure black OLED design saves battery and feels completely native to iOS.", f"{base_img}/7.jpg"),
            ("08 · Service Year Stats", "Your entire year at a glance", "365-day activity heatmap, Spiritual Garden, and clear pacing toward your annual pioneer goal.", f"{base_img}/8.jpg"),
        ]
        lab_kicker = "TRY IT LIVE"
        lab_title = "Interactive v2.3 Playground"
        lab_sub = "Tap and slide below — experience how effortless JW Ministry feels on iPhone."
        g_tag = "NEW IN v2.3"
        g_title = "Spiritual Garden"
        g_desc = "Check off today's habits and watch your garden bloom:"
        g_tasks = ["Daily Text", "Bible Reading", "Ministry"]
        g_done = "Full bloom! 100% completed today"
        g_hint = "Check off tasks above"
        a_tag = "BUILDING GENERATOR"
        a_title = "Paperless Territories"
        a_desc = "Drag the sliders and tap any apartment to cycle its status:"
        a_ent = "Entrances"
        a_flr = "Floors"
        a_leg = ["Not at home", "Conversation", "Return visit"]
        vs_kicker = "BEFORE & AFTER"
        vs_title = "Paper Notebook vs JW Ministry"
        vs_btn_old = "Before (Paper)"
        vs_btn_new = "JW Ministry"
        vs_old_items = [
            ("Scattered sticky notes", "Easy to misplace an address or forget the last study lesson"),
            ("Manual calculator math", "Adding up hours and minutes by hand at month-end"),
            ("Last-minute reports", "Remembering to send your report only after a reminder"),
            ("No yearly overview", "Hard to tell if you are on pace for your pioneer goal")
        ]
        vs_new_items = [
            ("Everything on iPhone & iPad", "Territories, return visits, and studies always with you — 100% offline"),
            ("1-tap monthly report", "Automatic totals for hours, minutes, and credit hours"),
            ("Gentle reminders", "Smart 1st-of-month alert — share your report in 2 seconds"),
            ("365-day activity heatmap", "Crystal-clear service year pace and visual streaks")
        ]

    sf = d.get("shot_folder", "English")
    base_img = f"{prefix}/screenshots/{sf}" if prefix else f"screenshots/{sf}"

    # Берём оригинальные переведённые подписи из d["shots"] (работает на всех 62 языках)
    raw_shots = d.get("shots") or LANGS["en"].get("shots") or []
    st_steps = []
    for idx, item in enumerate(raw_shots, 1):
        num = f"{idx:02d}"
        if isinstance(item, dict):
            fn = item.get("file") or item.get("img") or f"{idx}.jpg"
            title = item.get("title") or item.get("t") or item.get("alt") or f"Screen {idx}"
            desc = item.get("desc") or item.get("d") or item.get("caption") or ""
            cat = item.get("cat") or item.get("tag") or ""
            img_src = fn if ("/" in str(fn)) else f"{base_img}/{fn}"
        elif isinstance(item, (list, tuple)):
            fn = item[0] if len(item) > 0 else f"{idx}.jpg"
            title = item[1] if len(item) > 1 else f"Screen {idx}"
            desc = item[2] if len(item) > 2 else ""
            cat = item[3] if len(item) > 3 else ""
            img_src = fn if ("/" in str(fn)) else f"{base_img}/{fn}"
        else:
            continue
        if img_src.startswith("screenshots/") and prefix:
            img_src = f"{prefix}/{img_src}"
        kicker = f"{num} · {cat}" if cat else num
        st_steps.append((kicker, title, desc, img_src))

    steps_html = ""
    imgs_html = ""
    for i, (k, t, desc, img_src) in enumerate(st_steps):
        act = " active" if i == 0 else ""
        steps_html += f'''
        <div class="story-step{act}" data-step="{i}">
          <span class="story-kicker">{k}</span>
          <h3>{t}</h3>
          <p>{desc}</p>
        </div>'''
        imgs_html += f'<img src="{img_src}" alt="{t}" class="story-screen{act}" data-screen="{i}" loading="lazy" />'

    sec_story = f'''<div class="story-grid" id="screens-story-tour">
      <div class="story-mobile-nav">
        <button type="button" class="story-nav-btn" onclick="stepStoryMobile(-1)" aria-label="Previous">‹</button>
        <span class="story-nav-counter" id="story-nav-counter">1 / {len(st_steps)}</span>
        <button type="button" class="story-nav-btn" onclick="stepStoryMobile(1)" aria-label="Next">›</button>
      </div>
      <div class="story-steps">{steps_html}</div>
      <div class="story-sticky-col">
        <div class="story-iphone-frame">
          <div class="story-notch"></div>
          <div class="story-screen-wrap">{imgs_html}</div>
        </div>
      </div>
    </div>'''

    ui_u = d.get("ultra_ui") or LANGS["en"].get("ultra_ui") or {}
    lab_kicker = ui_u.get("lab_kicker", lab_kicker)
    lab_title = ui_u.get("lab_title", lab_title)
    lab_sub = ui_u.get("lab_sub", lab_sub)
    g_tag = ui_u.get("g_tag", g_tag)
    g_title = ui_u.get("g_title", g_title)
    g_desc = ui_u.get("g_desc", g_desc)
    g_tasks = [ui_u.get("g_t1", g_tasks[0]), ui_u.get("g_t2", g_tasks[1]), ui_u.get("g_t3", g_tasks[2])]
    g_done = ui_u.get("g_done", g_done)
    g_hint = ui_u.get("g_hint", g_hint)
    a_tag = ui_u.get("a_tag", a_tag)
    a_title = ui_u.get("a_title", a_title)
    a_desc = ui_u.get("a_desc", a_desc)
    a_ent = ui_u.get("a_ent", a_ent)
    a_flr = ui_u.get("a_flr", a_flr)
    a_leg = [ui_u.get("a_l1", a_leg[0]), ui_u.get("a_l2", a_leg[1]), ui_u.get("a_l3", a_leg[2])]
    vs_kicker = ui_u.get("vs_kicker", vs_kicker)
    vs_title = ui_u.get("vs_title", vs_title)

    tasks_html = ""
    for i, t in enumerate(g_tasks):
        tasks_html += f'''
        <label class="garden-task">
          <input type="checkbox" class="garden-cb" data-idx="{i}" onchange="updateGardenUI()" />
          <span class="garden-check"></span>
          <span class="garden-lbl">{t}</span>
        </label>'''

    # Автоматически находим колонки JW Ministry и Бумажные записи в comp_headers/comp_rows
    comp_rows = d.get("comp_rows") or LANGS["en"].get("comp_rows") or []
    comp_headers = d.get("comp_headers") or LANGS["en"].get("comp_headers") or []
    if comp_rows and comp_headers:
        jw_idx = None
        for ci, h in enumerate(comp_headers):
            if "jw" in str(h).lower() or "ministry" in str(h).lower():
                jw_idx = ci
                break
        if jw_idx is None:
            jw_idx = len(comp_headers) - 1
        # Выбираем колонку для сравнения (предпочитаем последнюю не-JW колонку, обычно "Бумажные записи")
        other_idxs = [ci for ci in range(1, len(comp_headers)) if ci != jw_idx]
        old_idx = other_idxs[-1] if other_idxs else (1 if jw_idx != 1 else 2)

        vs_btn_new = str(comp_headers[jw_idx])
        vs_btn_old = str(comp_headers[old_idx])
        vs_new_items = []
        vs_old_items = []
        for row in comp_rows:
            if isinstance(row, (list, tuple)) and len(row) > max(jw_idx, old_idx):
                vs_new_items.append((str(row[0]), str(row[jw_idx])))
                vs_old_items.append((str(row[0]), str(row[old_idx])))
    old_cards = "".join(f'<div class="vs-item vs-old-item"><strong>{t}</strong><span>{d_}</span></div>' for t, d_ in vs_old_items)
    new_cards = "".join(f'<div class="vs-item vs-new-item"><strong>{t}</strong><span>{d_}</span></div>' for t, d_ in vs_new_items)

    sec_lab = f'''<section id="interactive-lab" class="lab-sec">
  <div class="container">
    <div class="sec-head">
      <div class="hm-kicker">{lab_kicker}</div>
      <h2>{lab_title}</h2>
      <p class="sec-sub">{lab_sub}</p>
    </div>

    <div class="lab-grid">
      <!-- 3. Живой Духовный сад -->
      <div class="lab-card garden-card">
        <span class="lab-badge">{g_tag}</span>
        <h3>{g_title}</h3>
        <p class="lab-desc">{g_desc}</p>
        <div class="garden-stage">
          <svg class="garden-svg" viewBox="0 0 160 160" width="148" height="148" aria-hidden="true">
            <circle cx="80" cy="80" r="68" fill="none" stroke="#ECE8F4" stroke-width="8"/>
            <circle id="garden-ring" cx="80" cy="80" r="68" fill="none" stroke="#6C418F" stroke-width="8"
              stroke-linecap="round" stroke-dasharray="427.2" stroke-dashoffset="427.2" transform="rotate(-90 80 80)"/>
            <g class="garden-plant" id="garden-plant">
              <path class="g-stem" d="M80 124 Q80 96 80 68" fill="none" stroke="#4D8B55" stroke-width="4" stroke-linecap="round"/>
              <path class="g-leaf g-leaf-1" d="M80 106 Q56 98 54 84 Q70 84 80 100" fill="#6BBF73"/>
              <path class="g-leaf g-leaf-2" d="M80 94 Q104 86 106 72 Q90 72 80 88" fill="#52A35B"/>
              <g class="g-bloom">
                <circle cx="80" cy="58" r="11" fill="#A982D6"/>
                <circle cx="69" cy="64" r="9" fill="#8A56B8"/>
                <circle cx="91" cy="64" r="9" fill="#8A56B8"/>
                <circle cx="80" cy="64" r="6" fill="#FFD166"/>
              </g>
            </g>
          </svg>
          <div class="garden-status" id="garden-status" data-done="{g_done}" data-hint="{g_hint}">{g_hint}</div>
        </div>
        <div class="garden-tasks">{tasks_html}</div>
      </div>

      <!-- 4. Интерактивный генератор многоквартирного дома -->
      <div class="lab-card apt-card">
        <span class="lab-badge">{a_tag}</span>
        <h3>{a_title}</h3>
        <p class="lab-desc">{a_desc}</p>
        <div class="apt-controls">
          <div class="apt-ctrl">
            <label>{a_ent}: <strong id="apt-ent-val">2</strong></label>
            <input type="range" id="apt-ent" min="1" max="3" value="2" oninput="renderAptDemo()" />
          </div>
          <div class="apt-ctrl">
            <label>{a_flr}: <strong id="apt-flr-val">4</strong></label>
            <input type="range" id="apt-flr" min="2" max="5" value="4" oninput="renderAptDemo()" />
          </div>
        </div>
        <div class="apt-demo-grid" id="apt-demo-grid"></div>
        <div class="apt-legend">
          <span><i class="lg-dot st-0"></i>{a_leg[0]}</span>
          <span><i class="lg-dot st-1"></i>{a_leg[1]}</span>
          <span><i class="lg-dot st-2"></i>{a_leg[2]}</span>
        </div>
      </div>
    </div>

    <!-- 10. Переключатель Бумажный блокнот vs JW Ministry -->
    <div class="vs-card" id="vs-toggle-card" data-mode="new">
      <div class="vs-head">
        <div>
          <div class="hm-kicker">{vs_kicker}</div>
          <h3>{vs_title}</h3>
        </div>
        <div class="vs-switch" role="tablist">
          <button type="button" class="vs-btn" data-vs="old" onclick="setVsMode('old')">{vs_btn_old}</button>
          <button type="button" class="vs-btn active" data-vs="new" onclick="setVsMode('new')">{vs_btn_new}</button>
        </div>
      </div>
      <div class="vs-body">
        <div class="vs-panel vs-panel-old">{old_cards}</div>
        <div class="vs-panel vs-panel-new active">{new_cards}</div>
      </div>
    </div>
  </div>
</section>'''

    return sec_story, sec_lab

def render(code, d, is_root=False):
    prefix = "." if is_root else ".."
    base_url = CFG["base_url"]
    canonical = f"{base_url}/" if (is_root or code == "en") else f"{base_url}/{code}/"

    hreflangs = [f'<link rel="alternate" hreflang="x-default" href="{base_url}/" />']
    for lc in CFG["supported_langs"]:
        h_url = f"{base_url}/" if lc == "en" else f"{base_url}/{lc}/"
        hreflangs.append(f'<link rel="alternate" hreflang="{lc}" href="{h_url}" />')

    pills = []
    for lc, ld in LANGS.items():
        act = "active" if lc == code else ""
        pills.append(f'<a href="{prefix}/{lc}/index.html" class="lang-pill {act}"><span>{ld["flag"]}</span> {ld["name"]}</a>')

    shot_folder = d["shot_folder"]
    if not os.path.isdir(os.path.join(BASE, "screenshots", shot_folder)):
        shot_folder = "English"
    enc_folder = quote(shot_folder)

    shots_html, schema_shots = [], []
    for fname, stitle, sdesc in d["shots"]:
        src = f"{prefix}/screenshots/{enc_folder}/{fname}"
        schema_shots.append(f"{base_url}/screenshots/{enc_folder}/{fname}")
        t_attr = 'data-theme-shot="dark"' if fname in ("7.jpg", "8.jpg") else 'data-theme-shot="light"'
        shots_html.append(f"""<article class="shot-card" {t_attr}>
          <div class="iphone-frame"><img data-shot-file="{fname}" src="{src}" onerror="this.onerror=null;this.src='{prefix}/screenshots/English/{fname}';" alt="{stitle} — JW Ministry" loading="lazy" width="320" height="690" /></div>
          <div class="shot-meta"><h3>{stitle}</h3><p>{sdesc}</p></div>
        </article>""")

    # iPad screenshots
    ipad_btn_html = ""
    ipad_shots_html = []
    if IPAD_FILES:
        ipad_lbl = d.get("filter_ipad", "iPad")
        ipad_btn_html = f'<button class="filter-btn" onclick="filterScreenshots(\'ipad\', this)">{ipad_lbl} ({len(IPAD_FILES)})</button>'
        shot_lookup = {fn: (st, sd) for fn, st, sd in d["shots"]}
        for idx, ifile in enumerate(IPAD_FILES, 1):
            isrc = f"{prefix}/screenshots/iPad/{quote(ifile)}"
            schema_shots.append(f"{base_url}/screenshots/iPad/{quote(ifile)}")
            ititle, idesc = shot_lookup.get(ifile, (f"iPad — #{idx}", "JW Ministry — iPadOS"))
            ipad_shots_html.append(f"""<article class="shot-card ipad-card" data-theme-shot="ipad">
              <div class="ipad-frame"><img src="{isrc}" alt="{ititle} — iPad" loading="lazy" /></div>
              <div class="shot-meta"><h3>iPad • {ititle}</h3><p>{idesc}</p></div>
            </article>""")


    # iPhone Duo screenshots
    duo_btn_html = ""
    duo_shots_html = []
    if DUO_FILES:
        duo_lbl = d.get("filter_duo", "iPhone Duo")
        duo_btn_html = f'<button class="filter-btn" onclick="filterScreenshots(\'duo\', this)">{duo_lbl} ({len(DUO_FILES)})</button>'
        for idx, dfile in enumerate(DUO_FILES, 1):
            dsrc = f"{prefix}/screenshots/Duo/{quote(dfile)}"
            schema_shots.append(f"{base_url}/screenshots/Duo/{quote(dfile)}")
            duo_shots_html.append(f"""<article class="shot-card duo-card" data-theme-shot="duo">
              <div class="duo-frame"><img src="{dsrc}" alt="iPhone Duo — #{idx} — JW Ministry" loading="lazy" /></div>
              <div class="shot-meta"><h3>iPhone Duo • #{idx}</h3><p>JW Ministry — Adaptive Foldable Layout</p></div>
            </article>""")

    f_badges = d.get("feature_badges", [])
    feats_html = []
    for idx, feat_item in enumerate(d["features"]):
        ft, fd = feat_item[-2], feat_item[-1]
        svg_ic = SVG_ICONS[FEATURE_ICON_KEYS[idx % len(FEATURE_ICON_KEYS)]]
        kicker = f_badges[idx] if idx < len(f_badges) else ""
        feats_html.append(f'''<div class="feat-card">
          <div class="feat-top">
            <div class="feat-icon">{svg_ic}</div>
            <span class="feat-kicker">{kicker}</span>
          </div>
          <h3>{ft}</h3>
          <p>{fd}</p>
        </div>''')

    p_badges = d.get("pillar_badges", [])
    p_checks = d.get("pillar_Checklists", [])
    check_svg = '<svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M16.704 4.153a.75.75 0 01.143 1.052l-8 10.5a.75.75 0 01-1.127.075l-4.5-4.5a.75.75 0 011.06-1.06l3.894 3.893 7.48-9.817a.75.75 0 011.05-.143z" clip-rule="evenodd"/></svg>'
    seo_pillars_html = []
    for idx, (pt, pd) in enumerate(d.get("seo_pillars", [])):
        pkicker = p_badges[idx] if idx < len(p_badges) else ""
        c_items = p_checks[idx] if idx < len(p_checks) else []
        li_html = "".join([f"<li>{check_svg}<span>{ci}</span></li>" for ci in c_items])
        ul_block = f'<ul class="pillar-list">{li_html}</ul>' if li_html else ""
        viz_block = get_pillar_infographic(idx, code)
        seo_pillars_html.append(f'''<article class="seo-card">
          <span class="pillar-kicker">{pkicker}</span>
          <h3>{pt}</h3>
          {viz_block}
          <p>{pd}</p>
          {ul_block}
        </article>''')
    seo_tags_html = [f'<span class="seo-tag">{tg}</span>' for tg in d.get("seo_tags", [])]

    # Interactive 35 Language Badges
    badges_html = []
    for disp_name, folder_name in CFG.get("lang_folder_map", []):
        active_cls = "active-shot-lang" if folder_name == shot_folder else ""
        safe_folder = folder_name.replace("'", "\\'")
        safe_disp = disp_name.replace("'", "\\'")
        badges_html.append(
            f'<span class="loc-badge {active_cls}" onclick="switchScreenshotLanguage(\'{safe_folder}\', \'{safe_disp}\', this)" title="Preview {disp_name} screenshots">{disp_name}</span>'
        )

    # Comparison Table
    headers = d.get("comp_headers", ["Feature", "Paper", "Old Apps", "JW Ministry 1.8"])
    rows = d.get("comp_rows", [])
    th_cells = "".join([f'<th class="{"highlight-col" if i==3 else ""}">{h}</th>' for i, h in enumerate(headers)])
    tr_list = []
    for r in rows:
        tds = "".join([f'<td class="{"highlight-col" if i==3 else ""}">{c}</td>' for i, c in enumerate(r)])
        tr_list.append(f"<tr>{tds}</tr>")
    comp_table_html = f'<table class="comp-table"><thead><tr>{th_cells}</tr></thead><tbody>{"".join(tr_list)}</tbody></table>'

    faqs_html = [f'<details class="faq-item"><summary>{q}</summary><p>{a}</p></details>' for q, a in d["faqs"]]
    reviews_html = [f'<article class="review-card"><div class="review-stars" aria-label="5 out of 5 stars">★★★★★</div><p class="review-text">“{rt}”</p><div class="review-author">{ra}</div></article>' for ra, rt in d.get("reviews", [])]
    wn_items_23_html = [f"<li>{item}</li>" for item in d.get("wn_items_23", d.get("wn_items", []))]
    wn_items_html = [f"<li>{item}</li>" for item in d.get("wn_items", [])]
    sec_hm, sec_cta = build_clean_v23_sections(code, d, prefix)
    sec_story, sec_lab = build_ultra_ui_sections(code, d, prefix)
    sec_apple, marquee_html = build_apple_and_reviews(code, d)
    wn_items_18_html = [f"<li>{item}</li>" for item in d.get("wn_items_18", [])]

    schema = [
        {
            "@context": "https://schema.org",
            "@type": "MobileApplication",
            "name": "JW Ministry",
            "operatingSystem": "iOS 16.0 or later, iPadOS 16.0 or later, Android",
            "applicationCategory": "LifestyleApplication",
            "url": canonical,
            "downloadUrl": [CFG["app_store_url"], CFG.get("google_play_url", "")],
            "inLanguage": CFG["supported_langs"],
            "description": d["description"],
            "softwareVersion": CFG["version"],
            "screenshot": schema_shots,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.9", "bestRating": "5", "ratingCount": "100"}
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faqs"]]
        },
        {
            "@context": "https://schema.org",
            "@type": "HowTo",
            "name": d.get("howto_name", "How to Track Field Service Hours"),
            "step": [
                {"@type": "HowToStep", "position": idx, "name": st_name, "text": st_txt}
                for idx, (st_name, st_txt) in enumerate(d.get("howto_steps", []), 1)
            ]
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "JW Ministry", "item": f"{base_url}/"},
                {"@type": "ListItem", "position": 2, "name": d["name"], "item": canonical}
            ]
        }
    ]

    redirect_js = ""
    if is_root:
        redirect_js = """<script>(function(){try{var ua=(navigator.userAgent||'').toLowerCase();if(/bot|google|yandex|bing|duckduck|baidu|slurp|crawler|spider|applebot|facebook|embedly|quora|pinterest|slack|vkshare|telegram|whatsapp/i.test(ua)||navigator.webdriver)return;if(sessionStorage.getItem('jw_lang_selected'))return;var l=(navigator.language||'en').toLowerCase(),t=null;var map={'uk':'uk','ru':'ru','be':'ru','es':'es','de':'de','pt':'pt','fr':'fr','it':'it','pl':'pl','ja':'ja','ko':'ko','zh':'zh','nl':'nl','ro':'ro','cs':'cs','sk':'sk','hu':'hu','el':'el','tr':'tr','id':'id','th':'th','hi':'hi','da':'da','sv':'sv','nb':'nb','no':'nb','nn':'nb','fi':'fi','hr':'hr'};var p2=l.slice(0,2);if(map[p2]&&map[p2]!=='en')t=map[p2];if(t){sessionStorage.setItem('jw_lang_selected','1');window.location.replace('./'+t+'/index.html');}}catch(e){}})();</script>"""

    replacements = {
        "{{PREFIX}}": prefix,
        "{{HTML_DIR}}": d.get("dir", "ltr"),
        "{{CANONICAL_URL}}": canonical,
        "{{HREFLANG_TAGS}}": "\n  ".join(hreflangs),
        "{{LANG_PILLS}}": "\n        ".join(pills),
        "{{JSON_LD}}": json.dumps(schema, ensure_ascii=False, indent=2),
        "{{AUTO_REDIRECT_SCRIPT}}": redirect_js,
        "{{OG_IMAGE_URL}}": f"{base_url}/screenshots/{enc_folder}/1.jpg",
        "{{HERO_IMG_LEFT}}": f"{prefix}/screenshots/{enc_folder}/4.jpg",
        "{{HERO_IMG_CENTER}}": f"{prefix}/screenshots/{enc_folder}/1.jpg",
        "{{HERO_IMG_RIGHT}}": f"{prefix}/screenshots/{enc_folder}/3.jpg",
        "{{SHOTS_GRID}}": "\n          ".join(shots_html),
        "{{IPAD_FILTER_BTN}}": ipad_btn_html,
        "{{IPAD_SHOTS_GRID}}": "\n          ".join(ipad_shots_html),
        "{{DUO_FILTER_BTN}}": duo_btn_html,
        "{{DUO_SHOTS_GRID}}": "\n          ".join(duo_shots_html),
        "{{FEATURES_GRID}}": "\n          ".join(feats_html),
        "{{COMPARISON_TABLE}}": comp_table_html,
        "{{SEO_PILLARS_GRID}}": "\n          ".join(seo_pillars_html),
        "{{SEO_TAGS_CLOUD}}": "\n            ".join(seo_tags_html),
        "{{LANG_BADGES}}": "\n            ".join(badges_html),
        "{{FAQ_LIST}}": "\n          ".join(faqs_html),
        "{{REVIEWS_GRID}}": "\n          ".join(reviews_html),
        "{{WN_TITLE_23}}": d.get("wn_title_23", d.get("wn_title", "What's New in Version 2.3")),
        "{{WN_LIST_ITEMS_23}}": "\n            ".join(wn_items_23_html),
        "{{WN_LIST_ITEMS}}": "\n            ".join(wn_items_html),
        "{{SECTION_HEATMAP_SPOTLIGHT}}": sec_hm,
        "{{SECTION_FINAL_CTA}}": sec_cta,
        "{{SECTION_STORY_IPHONE}}": "",
        "{{SCREENS_STORY_HTML}}": sec_story,
        "{{SECTION_INTERACTIVE_LAB}}": sec_lab,
        "{{SECTION_APPLE_BENTO}}": sec_apple,
        "{{REVIEWS_MARQUEE_HTML}}": marquee_html,
        "{{WN_LIST_ITEMS_18}}": "\n            ".join(wn_items_18_html),
        "{{GA_SCRIPT}}": get_ga_script(),
        "{{APP_STORE_ID}}": CFG["app_store_id"],
        "{{APP_STORE_URL}}": CFG["app_store_url"],
        "{{GOOGLE_PLAY_ID}}": CFG.get("google_play_id", ""),
        "{{GOOGLE_PLAY_URL}}": CFG.get("google_play_url", ""),
        "{{CTA_GOOGLE_PLAY}}": d.get("cta_google_play", "Google Play"),
        "{{RATING_TEXT}}": d.get("rating_text", "<strong>4.9</strong> from 100+ ratings on App Store & Google Play"),
        "{{SUPPORT_RATE_TITLE}}": d.get("support_rate_title", "The best way to support the app"),
        "{{SUPPORT_RATE_DESC}}": d.get("support_rate_desc", "Leave a 5-star rating in the App Store or Google Play."), 
        "{{SUPPORT_DEV_DESC}}": d.get("support_dev_desc", "If you would like to help cover the annual developer account subscription fee, please email:"),
        "{{SUPPORT_EMAIL_BTN}}": d.get("support_email_btn", "Send an Email"),
        "{{APP_STORE_URL_ENCODED}}": quote(CFG["app_store_url"], safe=""),
        "{{BOOSTY_URL}}": CFG["boosty_url"],
        "{{PATREON_URL}}": CFG["patreon_url"],
        "{{USDT_TRC20}}": CFG["usdt_trc20"],
        "{{TON_ADDRESS}}": CFG["ton_address"],
        "{{OTHER_PAY_TITLE}}": d.get("v23_ui", {}).get("other_pay_title", "Other payment methods (Crypto · 0% fee)"),
        "{{CONTACT_EMAIL}}": CFG["contact_email"],
        "{{GITHUB_ISSUES_URL}}": CFG["github_issues_url"]
    }
    for k, v in d.items():
        if isinstance(v, str):
            replacements["{{" + k.upper() + "}}"] = v

    html = TEMPLATE
    for k, v in replacements.items():
        html = html.replace(k, v)
    if "<body" in html:
        head_part, body_part = html.split("<body", 1)
        body_part = body_part.replace("JW Ministry", "JW&nbsp;Ministry")
        html = head_part + "<body" + body_part
    return html

with open(os.path.join(BASE, "index.html"), "w", encoding="utf-8") as f:
    f.write(render("en", LANGS["en"], is_root=True))

for code, data in LANGS.items():
    out_dir = os.path.join(BASE, code)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render(code, data, is_root=False))

print(f"✅ Сборка V2 завершена! Найдено скриншотов iPad: {len(IPAD_FILES)}; подключено интерактивных языковых папок: {len(CFG['lang_folder_map'])}.")


# Генерируем расширенный sitemap.xml с поддержкой Google Images (xmlns:image) и hreflang
base_url = CFG["base_url"]
url_blocks = []
page_entries = [("", LANGS["en"])] + [(c, LANGS[c]) for c in CFG["supported_langs"] if c != "en"]
for sub, ldata in page_entries:
    loc = f"{base_url}/" if sub == "" else f"{base_url}/{sub}/"
    sfolder = quote(ldata["shot_folder"])
    img_tags = []
    for fn, stitle, _ in ldata["shots"]:
        img_url = f"{base_url}/screenshots/{sfolder}/{fn}"
        safe_title = stitle.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        img_tags.append(f"    <image:image>\n      <image:loc>{img_url}</image:loc>\n      <image:title>{safe_title} — JW Ministry</image:title>\n    </image:image>")
    imgs_joined = "\n".join(img_tags)
    prio = "1.0" if sub == "" else "0.95"
    url_blocks.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{date.today().isoformat()}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{prio}</priority>\n{imgs_joined}\n  </url>")

today_iso = date.today().isoformat()
url_blocks.append(f"  <url>\n    <loc>{base_url}/pioneer-calculator/</loc>\n    <lastmod>{today_iso}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>")
url_blocks.append(f"  <url>\n    <loc>{base_url}/ru/pioneer-calculator/</loc>\n    <lastmod>{today_iso}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>")
url_blocks.append(f"  <url>\n    <loc>{base_url}/bible-reading-schedule/</loc>\n    <lastmod>{today_iso}</lastmod>\n    <lastmod>{date.today().isoformat()}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.9</priority>\n  </url>")
url_blocks.append(f"  <url>\n    <loc>{base_url}/ru/bible-reading-schedule/</loc>\n    <lastmod>{today_iso}</lastmod>\n    <lastmod>{date.today().isoformat()}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.9</priority>\n  </url>")
url_blocks.append(f"  <url>\n    <loc>{base_url}/privacy-policy.html</loc>\n    <lastmod>{today_iso}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.5</priority>\n  </url>")
# Single English privacy-policy.html only in sitemap

sitemap_content = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(url_blocks) + "\n</urlset>\n"
with open(os.path.join(BASE, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap_content)
print("✅ Расширенный Image Sitemap (sitemap.xml) и llms.txt успешно обновлены!")


# Генерируем локализованные страницы privacy-policy.html для всех 6 языков и корня
with open(os.path.join(BASE, "templates/privacy.html"), "r", encoding="utf-8") as f:
    PRIV_TPL = f.read()

def render_privacy(code, d, is_root=False):
    prefix = "." if is_root else ".."
    base_url = CFG["base_url"]
    p = d["privacy_page"]
    canonical = f"{base_url}/privacy-policy.html" if (is_root or code == "en") else f"{base_url}/{code}/privacy-policy.html"

    hreflangs = [f'<link rel="alternate" hreflang="x-default" href="{base_url}/privacy-policy.html" />']
    for lc in CFG["supported_langs"]:
        hu = f"{base_url}/privacy-policy.html" if lc == "en" else f"{base_url}/{lc}/privacy-policy.html"
        hreflangs.append(f'<link rel="alternate" hreflang="{lc}" href="{hu}" />')

    pills = []
    for lc, ld in LANGS.items():
        act = "active" if lc == code else ""
        pills.append(f'<a href="{prefix}/{lc}/privacy-policy.html" class="lang-pill {act}"><span>{ld["flag"]}</span> {ld["name"]}</a>')

    red_js = ""
    if is_root:
        red_js = """<script>(function(){try{var ua=(navigator.userAgent||'').toLowerCase();if(/bot|google|yandex|bing|duckduck|crawler|spider|applebot/i.test(ua)||navigator.webdriver)return;if(sessionStorage.getItem('jw_priv_lang'))return;var l=(navigator.language||'en').toLowerCase(),t=null;var map={'uk':'uk','ru':'ru','be':'ru','es':'es','de':'de','pt':'pt','fr':'fr','it':'it','pl':'pl','ja':'ja','ko':'ko','zh':'zh','nl':'nl','ro':'ro','cs':'cs','sk':'sk','hu':'hu','el':'el','tr':'tr','id':'id','th':'th','hi':'hi','da':'da','sv':'sv','nb':'nb','no':'nb','nn':'nb','fi':'fi','hr':'hr'};var p2=l.slice(0,2);if(map[p2]&&map[p2]!=='en')t=map[p2];if(t){sessionStorage.setItem('jw_priv_lang','1');window.location.replace('./'+t+'/privacy-policy.html');}}catch(e){}})();</script>"""

    rep = {
        "{{PREFIX}}": prefix,
        "{{HTML_LANG}}": d["html_lang"],
        "{{FLAG}}": d["flag"],
        "{{NAME}}": d["name"],
        "{{P_TITLE}}": p["page_title"],
        "{{P_DESC}}": p["meta_desc"],
        "{{P_CANONICAL}}": canonical,
        "{{P_HREFLANGS}}": "\n  ".join(hreflangs),
        "{{P_LANG_PILLS}}": "\n            ".join(pills),
        "{{P_REDIRECT_JS}}": red_js,
        "{{P_BACK_HOME}}": p["back_home"],
        "{{P_SUP_TITLE}}": p["sup_title"],
        "{{P_SUP_DESC}}": p["sup_desc"],
        "{{P_SUP_ISSUES}}": p["sup_issues"],
        "{{P_SUP_STORE}}": p["sup_store"],
        "{{P_UPDATED}}": p["updated"],
        "{{P_H1}}": p["h1"],
        "{{P_INTRO}}": p["intro"],
        "{{P_S1_T}}": p["s1_t"],
        "{{P_S1_P}}": p["s1_p"],
        "{{P_S1_UL}}": "".join([f"<li>{x}</li>" for x in p["s1_ul"]]),
        "{{P_S2_T}}": p["s2_t"],
        "{{P_S2_UL}}": "".join([f"<li>{x}</li>" for x in p["s2_ul"]]),
        "{{P_S3_T}}": p["s3_t"],
        "{{P_S3_UL}}": "".join([f"<li>{x}</li>" for x in p["s3_ul"]]),
        "{{P_S4_T}}": p["s4_t"],
        "{{P_S4_P}}": p["s4_p"],
        "{{P_S5_T}}": p["s5_t"],
        "{{P_S5_P}}": p["s5_p"],
        "{{CONTACT_EMAIL}}": CFG["contact_email"],
        "{{GITHUB_ISSUES_URL}}": CFG["github_issues_url"],
        "{{APP_STORE_URL}}": CFG["app_store_url"],
        "{{GOOGLE_PLAY_URL}}": CFG.get("google_play_url", ""),
        "{{GA_SCRIPT}}": get_ga_script(),
    }
    html = PRIV_TPL
    for k, v in rep.items():
        html = html.replace(k, v)
    return html

PRIV_REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="robots" content="noindex, follow" />
  <link rel="canonical" href="https://jwministry.org/privacy-policy.html" />
  <meta http-equiv="refresh" content="0; url=https://jwministry.org/privacy-policy.html" />
  <title>Redirecting to Privacy Policy — JW Ministry</title>
  <script>window.location.replace("https://jwministry.org/privacy-policy.html");</script>
</head>
<body>
  <p>Redirecting to <a href="https://jwministry.org/privacy-policy.html">Privacy Policy</a>...</p>
</body>
</html>"""

with open(os.path.join(BASE, "privacy-policy.html"), "w", encoding="utf-8") as f:
    en_priv = render_privacy("en", LANGS["en"], is_root=True)
    en_priv = re.sub(r'<script>\(function\(\)\{try\{var ua=.*?</script>', '', en_priv, flags=re.S)
    f.write(en_priv)

for code in LANGS.keys():
    with open(os.path.join(BASE, code, "privacy-policy.html"), "w", encoding="utf-8") as f:
        f.write(PRIV_REDIRECT_HTML)

print("✅ Политика конфиденциальности и Поддержка сгенерированы на всех 6 языках!")


# Генерируем посадочные страницы «График чтения Библии» для всех 27 языков
with open(os.path.join(BASE, "templates/bible_schedule.html"), "r", encoding="utf-8") as f:
    BIBLE_TPL = f.read()

def render_bible_page(code, d, is_root=False):
    prefix = ".." if is_root else "../.."
    home_link = "../" if is_root else "../"
    priv_link = "../privacy-policy.html"
    canonical = f"{base_url}/bible-reading-schedule/" if (is_root or code == "en") else f"{base_url}/{code}/bible-reading-schedule/"

    hreflangs = [f'<link rel="alternate" hreflang="x-default" href="{base_url}/bible-reading-schedule/" />']
    for lc in CFG["supported_langs"]:
        hu = f"{base_url}/bible-reading-schedule/" if lc == "en" else f"{base_url}/{lc}/bible-reading-schedule/"
        hreflangs.append(f'<link rel="alternate" hreflang="{lc}" href="{hu}" />')

    pills = []
    for lc, ld in LANGS.items():
        act = "active" if lc == code else ""
        href = f"{prefix}/bible-reading-schedule/index.html" if lc == "en" else f"{prefix}/{lc}/bible-reading-schedule/index.html"
        pills.append(f'<a href="{href}" class="lang-pill {act}"><span>{ld["flag"]}</span> {ld["name"]}</a>')

    bp = d.get("bible_page", LANGS["en"]["bible_page"])
    sfolder = d["shot_folder"]
    if not os.path.isdir(os.path.join(BASE, "screenshots", sfolder)):
        sfolder = "English"

    cards = "".join([f'<div class="feat-card"><h3>{rt}</h3><p>{rd}</p></div>' for rt, rd in bp["routes"]])
    html = BIBLE_TPL
    reps = {
        "{{LANG}}": d["html_lang"], "{{PREFIX}}": prefix, "{{HOME_LINK}}": home_link,
        "{{PRIV_LINK}}": priv_link, "{{PRIV_LABEL}}": d.get("footer_privacy", "Privacy Policy"),
        "{{FLAG}}": d["flag"], "{{NAME}}": d["name"],
        "{{CANONICAL}}": canonical, "{{HREFLANGS}}": "\n  ".join(hreflangs),
        "{{LANG_PILLS}}": "\n            ".join(pills),
        "{{BADGE}}": d.get("badge", "JW Ministry 2.0.1"),
        "{{TITLE}}": bp["title"], "{{DESC}}": bp["desc"], "{{H1}}": bp["h1"],
        "{{INTRO}}": bp["intro"], "{{CTA}}": d.get("cta_appstore", "Download on the App Store"),
        "{{BACK_HOME}}": d.get("privacy_page", {}).get("back_home", "Home"),
        "{{ALL_FEATURES}}": d.get("nav_features", "Features"),
        "{{SHOT_FOLDER}}": quote(sfolder),
        "{{SHOT1_T}}": bp["s1_t"], "{{SHOT1_D}}": bp["s1_d"],
        "{{SHOT2_T}}": bp["s2_t"], "{{SHOT2_D}}": bp["s2_d"],
        "{{ROUTES_TITLE}}": bp["routes_title"], "{{ROUTES_CARDS}}": cards,
        "{{APP_STORE_URL}}": CFG["app_store_url"], "{{GA_SCRIPT}}": get_ga_script(),
        "{{GOOGLE_PLAY_URL}}": CFG.get("google_play_url", ""),
    }
    for k, v in reps.items():
        html = html.replace(k, v)
    return html

os.makedirs(os.path.join(BASE, "bible-reading-schedule"), exist_ok=True)
with open(os.path.join(BASE, "bible-reading-schedule", "index.html"), "w", encoding="utf-8") as f:
    f.write(render_bible_page("en", LANGS["en"], is_root=True))

for code, data in LANGS.items():
    out_dir = os.path.join(BASE, code, "bible-reading-schedule")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_bible_page(code, data, is_root=False))

print("✅ Посадочные страницы bible-reading-schedule сгенерированы на всех 27 языках!")


# Генерируем интерактивный Калькулятор часов пионера (EN и RU)
with open(os.path.join(BASE, "templates/pioneer_calc.html"), "r", encoding="utf-8") as f:
    CALC_TPL = f.read()

# === Pioneer Calculator (all supported langs) ===
SITE_URL = CFG.get("site_url", "https://jwministry.org").rstrip("/")
calc_tpl_file = os.path.join(BASE, "templates/pioneer_calc.html")
if os.path.exists(calc_tpl_file):
    with open(calc_tpl_file, "r", encoding="utf-8") as f:
        calc_tpl = f.read()
    for code in CFG["supported_langs"]:
        with open(os.path.join(BASE, f"locales/{code}.json"), "r", encoding="utf-8") as _f:
            d = json.load(_f)
        cp = d.get("calc_page")
        if not cp:
            continue
        is_root = (code == "en")
        out_dir = os.path.join(BASE, "pioneer-calculator" if is_root else f"{code}/pioneer-calculator")
        os.makedirs(out_dir, exist_ok=True)
        asset_prefix = "../" if is_root else "../../"
        canonical = f"{SITE_URL}/pioneer-calculator/" if is_root else f"{SITE_URL}/{code}/pioneer-calculator/"
        home_url = "/" if is_root else f"/{code}/"
        bible_url = "/bible-reading-schedule/" if is_root else f"/{code}/bible-reading-schedule/"
        priv_url = "/privacy-policy.html" if is_root else f"/{code}/privacy-policy.html"
        hreflangs = [f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/pioneer-calculator/">']
        lang_links = []
        for lc in CFG["supported_langs"]:
            with open(os.path.join(BASE, f"locales/{lc}.json"), "r", encoding="utf-8") as _lf:
                ld = json.load(_lf)
            lurl = f"{SITE_URL}/pioneer-calculator/" if lc == "en" else f"{SITE_URL}/{lc}/pioneer-calculator/"
            lhref = "/pioneer-calculator/" if lc == "en" else f"/{lc}/pioneer-calculator/"
            hreflangs.append(f'<link rel="alternate" hreflang="{ld.get("html_lang", lc)}" href="{lurl}">')
            active_style = 'background:#f3ecff;font-weight:700;' if lc == code else ''
            lang_links.append(f'<a href="{lhref}" style="display:flex;align-items:center;gap:10px;text-decoration:none;color:#111827;padding:10px 14px;border-radius:10px;font-size:15px;font-weight:600;white-space:nowrap;{active_style}">{ld.get("flag","")} {ld.get("name", lc)}</a>')
        page_html = calc_tpl
        back_home = "← На главную" if code == "ru" else "← Home"
        opt_custom = "Своя цель" if code == "ru" else "Custom goal"
        lbl_custom = "Своя цель (часов в месяц)" if code == "ru" else "Custom monthly goal (hours)"
        repl = {
            "{{LANG}}": d.get("html_lang", code),
            "{{HTML_LANG}}": d.get("html_lang", code),
            "{{OG_LOCALE}}": d.get("og_locale", "en_US"),
            "{{PREFIX}}": asset_prefix,
            "{{ASSET_PREFIX}}": asset_prefix,
            "{{TITLE}}": cp["title"],
            "{{DESC}}": cp["desc"],
            "{{CANONICAL}}": canonical,
            "{{HREFLANGS}}": "\n  ".join(hreflangs),
            "{{GA_SCRIPT}}": get_ga_script() if "get_ga_script" in globals() else "",
            "{{HOME_LINK}}": home_url,
            "{{HOME_URL}}": home_url,
            "{{BACK_HOME}}": back_home,
            "{{ALT_URL}}": home_url,
            "{{ALT_LABEL}}": "",
            "{{BIBLE_LINK}}": bible_url,
            "{{BIBLE_URL}}": bible_url,
            "{{PRIV_LINK}}": priv_url,
            "{{PRIV_URL}}": priv_url,
            "{{PRIV_LABEL}}": d.get("footer_privacy", "Privacy Policy"),
            "{{APP_STORE_URL}}": CFG.get("app_store_url", "https://apps.apple.com/us/app/jw-ministry/id6756040136"),
            "{{GOOGLE_PLAY_URL}}": CFG.get("google_play_url", ""),
            "{{CURRENT_LANG_LABEL}}": f'{d.get("flag","")} {d.get("name", code)}',
            "{{LANG_LINKS}}": "\n".join(lang_links),
            "{{BADGE}}": f"JW Ministry • v{CFG['version']}",
            "{{H1}}": cp["h1"],
            "{{INTRO}}": cp["intro"],
            "{{LBL_GOAL}}": cp["label_goal"],
            "{{LABEL_GOAL}}": cp["label_goal"],
            "{{OPT_15}}": cp["opt_15"],
            "{{OPT_30}}": cp["opt_30"],
            "{{OPT_50}}": cp["opt_50"],
            "{{OPT_90}}": cp["opt_90"],
            "{{OPT_100}}": cp["opt_100"],
            "{{OPT_CUSTOM}}": opt_custom,
            "{{LBL_CUSTOM}}": lbl_custom,
            "{{LBL_DAYS}}": cp["label_days"],
            "{{LABEL_DAYS}}": cp["label_days"],
            "{{RES_WEEK}}": cp["res_week"],
            "{{RES_DAY}}": cp["res_day"],
            "{{RES_YEAR}}": cp["res_year"],
            "{{UNIT_H}}": cp["unit_h"],
            "{{CTA}}": cp["cta_app"],
            "{{CTA_APP}}": cp["cta_app"],
            "{{BIBLE_BTN}}": cp["cta_bible"],
            "{{CTA_BIBLE}}": cp["cta_bible"],
        }
        for k, v in repl.items():
            page_html = page_html.replace(k, str(v))
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_html)
print(f"✅ Калькулятор пионера сгенерирован на всех {len(CFG['supported_langs'])} языках!")
# === End Pioneer Calculator ===

# === Internal Linking Bar (Tools) ===
for code in CFG["supported_langs"]:
    with open(os.path.join(BASE, f"locales/{code}.json"), "r", encoding="utf-8") as _f:
        _d = json.load(_f)
    _cp = _d.get("calc_page", {})
    _bible_lbl = _cp.get("cta_bible", "Bible Reading Schedule")
    _calc_lbl = _cp.get("h1", "Pioneer Schedule Calculator")
    _bible_href = "/bible-reading-schedule/" if code == "en" else f"/{code}/bible-reading-schedule/"
    _calc_href = "/pioneer-calculator/" if code == "en" else f"/{code}/pioneer-calculator/"
    _idx_path = os.path.join(BASE, "index.html" if code == "en" else f"{code}/index.html")
    if os.path.exists(_idx_path):
        with open(_idx_path, "r", encoding="utf-8") as _hf:
            _html = _hf.read()
        if "jw-tools-bar" not in _html and "<footer" in _html:
            _bar = f"""
  <section class="jw-tools-bar">
    <div class="container">
      <div class="tools-cards-grid">
        <a href="{_bible_href}" class="tool-card">
          <div class="tool-card-ic"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg></div>
          <div class="tool-card-txt">
            <strong>{_bible_lbl}</strong>
            <span>66 / 6</span>
          </div>
          <span class="tool-card-arr">›</span>
        </a>
        <a href="{_calc_href}" class="tool-card">
          <div class="tool-card-ic"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5"/><path d="M9 2h6"/></svg></div>
          <div class="tool-card-txt">
            <strong>{_calc_lbl}</strong>
            <span>15 · 30 · 50 · 600</span>
          </div>
          <span class="tool-card-arr">›</span>
        </a>
      </div>
    </div>
  </section>
"""
            _html = _html.replace("<footer", _bar + "<footer", 1)
            with open(_idx_path, "w", encoding="utf-8") as _hf:
                _hf.write(_html)
print(f"✅ Перелинковка на График чтения и Калькулятор добавлена на все {len(CFG['supported_langs'])} главных страниц!")
# === End Internal Linking Bar ===

# === JWMINISTRY_SITEMAP_ALL_TOOLS ===
def _append_all_tool_urls_to_sitemap():
    from pathlib import Path
    import xml.etree.ElementTree as ET
    sm_path = Path("sitemap.xml")
    if not sm_path.exists():
        return
    sm = sm_path.read_text(encoding="utf-8")
    today = date.today().isoformat()
    base = CFG["base_url"].rstrip("/")
    extra = []
    for lc in CFG["supported_langs"]:
        for slug in ("bible-reading-schedule", "pioneer-calculator"):
            local_file = Path(lc) / slug / "index.html"
            if not local_file.exists():
                continue
            url = f"{base}/{lc}/{slug}/"
            if f"<loc>{url}</loc>" in sm:
                continue
            extra.append(
                f"  <url>\n"
                f"    <loc>{url}</loc>\n"
                f"    <lastmod>{today}</lastmod>\n"
                f"    <changefreq>monthly</changefreq>\n"
                f"    <priority>0.8</priority>\n"
                f"  </url>"
            )
    if extra:
        sm = sm.replace("</urlset>", "\n".join(extra) + "\n</urlset>", 1)
        ET.fromstring(sm)  # проверка валидности XML
        sm_path.write_text(sm, encoding="utf-8")
        print(f"✔ В sitemap.xml добавлено языковых страниц инструментов: {len(extra)}")

_append_all_tool_urls_to_sitemap()
