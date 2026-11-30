"""
MindVault — интерфейс персонального ассистента памяти.

Эстетика полудрёмы: кремовая бумага, лавандовый туман, румяные облака
и тихий вечерний индиго. Палитра держится строго на пяти тонах
(плюс их полупрозрачные оттенки и градиенты между ними):

    Lavender Mist #8E7CC3 · Blush Petal #F7C1B6 · Almond Cream #FFF4E6
    Sage Whisper  #A7B89A · Dusk Navy   #4C5A7D

Ни белого, ни чёрного, ни «чужих» голубых в интерфейсе нет.
"""

import html

import gradio as gr
import requests

API_URL = "http://127.0.0.1:8080"
USERNAME = "liza"

LAVENDER = "#8E7CC3"
BLUSH = "#F7C1B6"
CREAM = "#FFF4E6"
SAGE = "#A7B89A"
NAVY = "#4C5A7D"

CATEGORIES = [
    ("Все", "all"),
    ("Люди", "person"),
    ("События", "event"),
    ("Предпочтения", "preference"),
    ("Достижения", "achievement"),
    ("Планы", "plan"),
    ("Другое", "other"),
]

# (подпись, глиф, подложка пилюли, цвет текста) — всё из пяти тонов палитры.
# Текст везде Dusk Navy: так читаемость не страдает на любой подложке.
CATEGORY_STYLE = {
    "person":      ("Люди",         "☾", "rgba(142,124,195,0.24)", NAVY),
    "event":       ("События",      "✦", "rgba(247,193,182,0.50)", NAVY),
    "preference":  ("Предпочтения", "❀", "rgba(167,184,154,0.38)", NAVY),
    "achievement": ("Достижения",   "☼", "rgba(76,90,125,0.11)",   NAVY),
    "plan":        ("Планы",        "✧",
                    "linear-gradient(135deg, rgba(142,124,195,0.22), rgba(247,193,182,0.46))", NAVY),
    "other":       ("Другое",       "·", "rgba(167,184,154,0.22)", NAVY),
}


# ─────────────────────────────────────────────────────────────────────
#  Тема Gradio: шкалы оттенков считаются смешиванием палитры
# ─────────────────────────────────────────────────────────────────────

def _mix(a: str, b: str, t: float) -> str:
    """Смешивает два HEX-цвета: t=0 → a, t=1 → b."""
    ra, ga, ba = (int(a[i:i + 2], 16) for i in (1, 3, 5))
    rb, gb, bb = (int(b[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02X}{:02X}{:02X}".format(
        round(ra + (rb - ra) * t),
        round(ga + (gb - ga) * t),
        round(ba + (bb - ba) * t),
    )


def _scale(name, light, mid, deep):
    """11 ступеней c50…c950: light → mid (c500) → deep."""
    up = [_mix(light, mid, t) for t in (0.08, 0.16, 0.28, 0.42, 0.65)]
    down = [_mix(mid, deep, t) for t in (0.25, 0.50, 0.70, 0.85, 1.0)]
    stops = up + [mid] + down
    keys = ["c50", "c100", "c200", "c300", "c400", "c500",
            "c600", "c700", "c800", "c900", "c950"]
    return gr.themes.Color(name=name, **dict(zip(keys, stops)))


LAVENDER_SCALE = _scale("lavender", CREAM, LAVENDER, NAVY)
BLUSH_SCALE = _scale("blush", CREAM, BLUSH, LAVENDER)
NEUTRAL_SCALE = gr.themes.Color(
    name="dusk",
    **dict(zip(
        ["c50", "c100", "c200", "c300", "c400", "c500",
         "c600", "c700", "c800", "c900", "c950"],
        [_mix(CREAM, NAVY, t) for t in (0, .07, .15, .27, .42, .56, .70, .82, .90, .96, 1.0)],
    )),
)

DUSK_POP = _mix(NAVY, LAVENDER, 0.25)  # выпадающие списки в тёмной теме

THEME = gr.themes.Base(
    primary_hue=LAVENDER_SCALE,
    secondary_hue=BLUSH_SCALE,
    neutral_hue=NEUTRAL_SCALE,
    font=(gr.themes.GoogleFont("Manrope"), "ui-sans-serif", "system-ui", "sans-serif"),
    radius_size=gr.themes.sizes.radius_lg,
).set(
    body_background_fill=CREAM,
    body_background_fill_dark=NAVY,
    body_text_color=NAVY,
    body_text_color_dark=CREAM,
    body_text_color_subdued="rgba(76,90,125,0.66)",
    body_text_color_subdued_dark="rgba(255,244,230,0.70)",
    background_fill_primary=CREAM,
    background_fill_primary_dark=NAVY,
    background_fill_secondary="rgba(255,244,230,0.60)",
    background_fill_secondary_dark="rgba(255,244,230,0.07)",
    border_color_primary="rgba(142,124,195,0.24)",
    border_color_primary_dark="rgba(255,244,230,0.18)",
    block_background_fill="transparent",
    block_border_color="rgba(142,124,195,0.16)",
    block_label_background_fill="transparent",
    block_label_text_color="rgba(76,90,125,0.66)",
    block_title_text_color=NAVY,
    block_title_text_color_dark=CREAM,
    input_background_fill="rgba(255,244,230,0.88)",
    input_background_fill_dark="rgba(255,244,230,0.10)",
    input_border_color="rgba(142,124,195,0.28)",
    input_border_color_dark="rgba(255,244,230,0.20)",
    input_placeholder_color="rgba(76,90,125,0.58)",
    input_placeholder_color_dark="rgba(255,244,230,0.60)",
    button_primary_background_fill="linear-gradient(135deg, rgba(142,124,195,0.34), rgba(247,193,182,0.78))",
    button_primary_background_fill_hover="linear-gradient(135deg, rgba(142,124,195,0.46), rgba(247,193,182,0.92))",
    button_primary_text_color=NAVY,
    button_secondary_background_fill="rgba(255,244,230,0.70)",
    button_secondary_text_color=NAVY,
    checkbox_background_color_selected=LAVENDER,
)


# ─────────────────────────────────────────────────────────────────────
#  HTML-вставки
# ─────────────────────────────────────────────────────────────────────

WELCOME_HTML = """
<div class="mv-chat-empty">
    <svg class="mv-empty-moon" viewBox="0 0 64 64" aria-hidden="true">
        <path d="M40 12a22 22 0 1 0 12 38 18 18 0 1 1-12-38z"
              fill="none" stroke="#8E7CC3" stroke-width="1.1" opacity="0.8"/>
        <circle cx="16" cy="18" r="1.3" fill="#A7B89A"/>
        <circle cx="12" cy="34" r="0.9" fill="#F7C1B6"/>
        <circle cx="22" cy="52" r="1.1" fill="#A7B89A" opacity="0.8"/>
    </svg>
    <h3>Здесь начинается тишина</h3>
    <p>Расскажи что-нибудь — о дне, о человеке, о мечте.<br>
    Я сохраню это и вернусь к тебе, когда ты захочешь вспомнить.</p>
</div>
"""

HERO_HTML = """
<div class="mv-hero">
    <svg class="mv-sky" viewBox="0 0 1200 460" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <path class="mv-moon" d="M986 74a52 52 0 1 0 38 88 44 44 0 1 1-38-88z"
              fill="none" stroke="#8E7CC3" stroke-width="1.1" stroke-linecap="round"/>
        <path class="mv-moon-small" d="M168 318a24 24 0 1 0 17 40 20 20 0 1 1-17-40z"
              fill="none" stroke="#A7B89A" stroke-width="1" stroke-linecap="round"/>
        <g class="mv-stars" fill="#4C5A7D">
            <circle class="mv-star" style="--d:0s"    cx="132" cy="96"  r="1.7"/>
            <circle class="mv-star" style="--d:-2.4s" cx="248" cy="188" r="1.2"/>
            <circle class="mv-star" style="--d:-4.8s" cx="384" cy="72"  r="1.5"/>
            <circle class="mv-star" style="--d:-1.2s" cx="512" cy="150" r="1"/>
            <circle class="mv-star" style="--d:-6.1s" cx="700" cy="66"  r="1.6"/>
            <circle class="mv-star" style="--d:-3.3s" cx="836" cy="196" r="1.2"/>
            <circle class="mv-star" style="--d:-7.4s" cx="1092" cy="240" r="1.5"/>
            <circle class="mv-star" style="--d:-5.5s" cx="118" cy="300" r="1.2"/>
            <circle class="mv-star" style="--d:-8.2s" cx="936" cy="330" r="1"/>
            <circle class="mv-star" style="--d:-9.1s" cx="620" cy="360" r="1.3"/>
            <circle class="mv-star" style="--d:-3.9s" cx="300" cy="400" r="1.1"/>
            <circle class="mv-star" style="--d:-6.8s" cx="1010" cy="400" r="1.2"/>
        </g>
        <g class="mv-sparks" fill="none" stroke="#8E7CC3" stroke-width="0.9" stroke-linecap="round">
            <path class="mv-spark" style="--d:-1.5s" d="M318 262v9M313.5 266.5h9"/>
            <path class="mv-spark" style="--d:-5.2s" d="M880 118v7M876.5 121.5h7"/>
            <path class="mv-spark" style="--d:-8.8s" d="M1042 372v8M1038 376h8"/>
            <path class="mv-spark" style="--d:-3.1s" d="M74 150v7M70.5 153.5h7"/>
        </g>
    </svg>
    <div class="mv-veil mv-veil-1"></div>
    <div class="mv-veil mv-veil-2"></div>
    <div class="mv-veil mv-veil-3"></div>
    <div class="mv-hero-inner">
        <span class="mv-eyebrow">☾&nbsp; личный архив воспоминаний</span>
        <h1 class="mv-title">MindVault</h1>
        <p class="mv-subtitle">
            Бережно храни моменты жизни — и возвращайся к ним<br class="mv-br">
            через разговор с тем, кто помнит вместе с тобой.
        </p>
    </div>
</div>
"""


# ─────────────────────────────────────────────────────────────────────
#  Стили
# ─────────────────────────────────────────────────────────────────────

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Manrope:wght@300;400;500;600&display=swap');

/* ── палитра и производные ────────────────────────────────────────── */
:root {
    --lav:   #8E7CC3;   /* Lavender Mist */
    --blush: #F7C1B6;   /* Blush Petal   */
    --cream: #FFF4E6;   /* Almond Cream  */
    --sage:  #A7B89A;   /* Sage Whisper  */
    --navy:  #4C5A7D;   /* Dusk Navy     */

    --ink:       #4C5A7D;
    --ink-soft:  rgba(76, 90, 125, 0.84);
    --ink-faint: rgba(76, 90, 125, 0.66);

    --line:      rgba(142, 124, 195, 0.26);
    --line-soft: rgba(142, 124, 195, 0.15);
    --divider:   rgba(167, 184, 154, 0.55);

    --glass:      rgba(255, 244, 230, 0.58);
    --glass-hi:   rgba(255, 244, 230, 0.82);
    --field:      rgba(255, 244, 230, 0.88);
    --bubble-bot: rgba(255, 244, 230, 0.92);
    --bubble-user: linear-gradient(135deg, rgba(142,124,195,0.26) 0%, rgba(247,193,182,0.52) 100%);
    --pill:       rgba(255, 244, 230, 0.55);
    --pill-on:    linear-gradient(135deg, rgba(142,124,195,0.26) 0%, rgba(247,193,182,0.56) 100%);
    --pop:        #FFF4E6;

    --shadow: 0 26px 64px -40px rgba(142, 124, 195, 0.65);
    --glow:   0 0 52px -12px rgba(247, 193, 182, 0.85);
    --focus:  rgba(142, 124, 195, 0.75);

    --title-grad: linear-gradient(120deg, #4C5A7D 0%, #8E7CC3 100%);
    --serif: 'Cormorant Garamond', 'Iowan Old Style', Georgia, serif;
}

/* сумеречная версия: основа — Dusk Navy, текст — Almond Cream */
.dark, body.dark, html.dark {
    --ink:       #FFF4E6;
    --ink-soft:  rgba(255, 244, 230, 0.88);
    --ink-faint: rgba(255, 244, 230, 0.70);

    --line:      rgba(255, 244, 230, 0.20);
    --line-soft: rgba(255, 244, 230, 0.11);
    --divider:   rgba(167, 184, 154, 0.40);

    --glass:      rgba(255, 244, 230, 0.07);
    --glass-hi:   rgba(255, 244, 230, 0.11);
    --field:      rgba(255, 244, 230, 0.10);
    --bubble-bot: rgba(255, 244, 230, 0.12);
    --bubble-user: linear-gradient(135deg, rgba(142,124,195,0.55) 0%, rgba(247,193,182,0.30) 100%);
    --pill:       rgba(255, 244, 230, 0.07);
    --pill-on:    linear-gradient(135deg, rgba(142,124,195,0.58) 0%, rgba(247,193,182,0.32) 100%);
    --pop:        #5D638F;

    --shadow: 0 26px 64px -40px rgba(142, 124, 195, 0.75);
    --glow:   0 0 52px -12px rgba(247, 193, 182, 0.45);
    --focus:  rgba(247, 193, 182, 0.85);

    --title-grad: linear-gradient(120deg, #FFF4E6 0%, #F7C1B6 100%);
}

/* ── фон: тёплый крем и несколько мягких световых пятен ───────────── */
html, body {
    background:
        radial-gradient(1000px 640px at 8% -10%,  rgba(247,193,182,0.55) 0%, transparent 62%),
        radial-gradient(920px 640px at 96% -6%,   rgba(142,124,195,0.30) 0%, transparent 60%),
        radial-gradient(900px 720px at 50% 116%,  rgba(167,184,154,0.34) 0%, transparent 62%),
        #FFF4E6 !important;
    background-attachment: fixed !important;
}
.dark body, html.dark, body.dark {
    background:
        radial-gradient(1000px 640px at 8% -10%,  rgba(247,193,182,0.24) 0%, transparent 62%),
        radial-gradient(920px 640px at 96% -6%,   rgba(142,124,195,0.46) 0%, transparent 60%),
        radial-gradient(900px 720px at 50% 116%,  rgba(167,184,154,0.20) 0%, transparent 62%),
        #4C5A7D !important;
    background-attachment: fixed !important;
}

.gradio-container {
    max-width: 1160px !important;
    width: 100% !important;
    margin: 0 auto !important;
    padding: 0 22px 64px !important;
    background: transparent !important;
    font-family: 'Manrope', ui-sans-serif, system-ui, sans-serif !important;
    color: var(--ink) !important;
}

footer { display: none !important; }

::selection { background: rgba(247, 193, 182, 0.65); color: #4C5A7D; }

:focus-visible { outline: 2px solid var(--focus) !important; outline-offset: 2px; }

* { scrollbar-width: thin; scrollbar-color: rgba(142,124,195,0.45) transparent; }

/* ── hero ─────────────────────────────────────────────────────────── */
.mv-hero {
    position: relative;
    overflow: hidden;
    margin: 28px 0 26px;
    padding: 68px 48px 62px;
    border-radius: 40px;
    border: 1px solid var(--line);
    background:
        linear-gradient(145deg,
            rgba(255,244,230,0.90) 0%,
            rgba(247,193,182,0.26) 55%,
            rgba(142,124,195,0.18) 100%);
    box-shadow: var(--shadow), var(--glow), inset 0 1px 0 rgba(255,244,230,0.95);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    text-align: center;
}
.dark .mv-hero {
    background:
        linear-gradient(145deg,
            rgba(255,244,230,0.10) 0%,
            rgba(247,193,182,0.10) 55%,
            rgba(142,124,195,0.26) 100%);
    box-shadow: var(--shadow), var(--glow), inset 0 1px 0 rgba(255,244,230,0.14);
}

.mv-hero-inner { position: relative; z-index: 2; }

/* небо: луны, звёзды, искры */
.mv-sky {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1;
}
.mv-moon {
    fill: rgba(247, 193, 182, 0.30);
    filter: drop-shadow(0 0 12px rgba(247, 193, 182, 0.95));
    transform-box: fill-box;
    transform-origin: center;
    animation: mv-float 18s ease-in-out infinite alternate;
}
.mv-moon-small {
    fill: rgba(167, 184, 154, 0.26);
    transform-box: fill-box;
    transform-origin: center;
    animation: mv-float 22s ease-in-out -7s infinite alternate;
}
.mv-star {
    transform-box: fill-box;
    transform-origin: center;
    opacity: 0.3;
    animation: mv-twinkle 10s ease-in-out infinite;
    animation-delay: var(--d, 0s);
}
.mv-star:nth-child(3n)   { fill: #8E7CC3; }
.mv-star:nth-child(4n+1) { fill: #A7B89A; }
.dark .mv-star           { fill: #FFF4E6; }
.dark .mv-star:nth-child(3n) { fill: #F7C1B6; }
.dark .mv-moon-small     { stroke: #A7B89A; }
.dark .mv-moon           { stroke: #F7C1B6; }
.mv-spark {
    opacity: 0.2;
    animation: mv-spark 13s ease-in-out infinite;
    animation-delay: var(--d, 0s);
}
.dark .mv-spark { stroke: #F7C1B6; }

/* лёгкие облака света */
.mv-veil {
    position: absolute;
    border-radius: 50%;
    filter: blur(44px);
    pointer-events: none;
    z-index: 0;
    animation: mv-drift 32s ease-in-out infinite alternate;
}
.mv-veil-1 { width: 360px; height: 360px; top: -130px; left: -90px;
             background: radial-gradient(circle, rgba(247,193,182,0.60) 0%, transparent 68%); }
.mv-veil-2 { width: 400px; height: 400px; bottom: -190px; right: -100px;
             background: radial-gradient(circle, rgba(142,124,195,0.42) 0%, transparent 68%);
             animation-delay: -11s; }
.mv-veil-3 { width: 250px; height: 250px; top: 36%; right: 24%;
             background: radial-gradient(circle, rgba(167,184,154,0.38) 0%, transparent 68%);
             animation-delay: -19s; }

@keyframes mv-drift {
    from { transform: translate3d(0, 0, 0) scale(1); }
    to   { transform: translate3d(26px, -18px, 0) scale(1.1); }
}
@keyframes mv-float {
    from { transform: translateY(0) rotate(-3deg); }
    to   { transform: translateY(-9px) rotate(3deg); }
}
@keyframes mv-twinkle {
    0%, 100% { opacity: 0.22; transform: scale(0.8); }
    50%      { opacity: 0.85; transform: scale(1.2); }
}
@keyframes mv-spark {
    0%, 100% { opacity: 0.14; }
    50%      { opacity: 0.75; }
}
@keyframes mv-breathe {
    0%, 100% { opacity: 0.55; transform: translateY(0); }
    50%      { opacity: 1;    transform: translateY(-5px); }
}

.mv-eyebrow {
    display: inline-block;
    padding: 7px 20px;
    margin-bottom: 24px;
    border-radius: 999px;
    border: 1px solid var(--line);
    background: var(--glass);
    color: var(--ink-soft);
    font-size: 13px;
    letter-spacing: 0.06em;
    font-weight: 500;
}

.mv-title {
    margin: 0;
    font-family: var(--serif);
    font-weight: 300;
    font-size: clamp(54px, 9vw, 96px);
    line-height: 1;
    letter-spacing: 0.005em;
    background: var(--title-grad);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    filter: drop-shadow(0 0 22px rgba(247, 193, 182, 0.75));
}

.mv-subtitle {
    margin: 22px auto 0;
    max-width: 560px;
    color: var(--ink-soft);
    font-family: var(--serif);
    font-style: italic;
    font-weight: 400;
    font-size: 21px;
    line-height: 1.65;
}

/* ── табы ─────────────────────────────────────────────────────────── */
.tabs { border: none !important; background: transparent !important; gap: 0 !important; }

.tab-wrapper {
    display: flex !important;
    justify-content: center !important;
    height: auto !important;
    padding-bottom: 0 !important;
    margin-bottom: 28px !important;
}

.tab-container {
    display: inline-flex !important;
    justify-content: center !important;
    gap: 4px !important;
    width: auto !important;
    height: auto !important;
    overflow: visible !important;
    padding: 6px !important;
    border-radius: 999px !important;
    background: var(--glass) !important;
    border: 1px solid var(--line) !important;
    box-shadow: 0 14px 34px -26px rgba(142, 124, 195, 0.9) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
}
.tab-container:after { display: none !important; }

.tab-container > button {
    height: auto !important;
    padding: 10px 32px !important;
    border: none !important;
    border-radius: 999px !important;
    background: transparent !important;
    color: var(--ink-faint) !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    letter-spacing: 0.01em;
    transition: all 0.6s ease !important;
}
.tab-container > button:hover:not(.selected) {
    color: var(--ink) !important;
    background: var(--glass-hi) !important;
}
.tab-container > button.selected {
    color: var(--ink) !important;
    background: var(--pill-on) !important;
    box-shadow: 0 8px 24px -14px rgba(142, 124, 195, 0.95) !important;
    font-weight: 600 !important;
}
.tab-container > button.selected:after { display: none !important; }

/* ── блоки ────────────────────────────────────────────────────────── */
.block, .form {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

.mv-html-block {
    padding: 0 !important;
    border: none !important;
    background: transparent !important;
    box-shadow: none !important;
    gap: 0 !important;
}
.mv-html-block > * { width: 100%; }

/* ── чат ──────────────────────────────────────────────────────────── */
.mv-chat-wrap .block {
    border-radius: 32px !important;
    overflow: hidden;
    border: 1px solid var(--line) !important;
    background: var(--glass) !important;
    box-shadow: var(--shadow), inset 0 1px 0 rgba(255,244,230,0.55) !important;
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
}

.mv-chat-wrap .bubble-wrap {
    padding: 8px 10px 22px !important;
    background: transparent !important;
}
.mv-chat-wrap .message-row { margin: 0 !important; }
.mv-chat-wrap .message {
    margin: 14px 18px !important;
    width: auto;
}

.mv-chat-wrap .message.user {
    background: var(--bubble-user) !important;
    color: var(--ink) !important;
    border: 1px solid var(--line) !important;
    border-radius: 26px 26px 8px 26px !important;
    box-shadow: 0 12px 32px -22px rgba(142, 124, 195, 0.95) !important;
    padding: 14px 24px !important;
}
.mv-chat-wrap .message.bot {
    background: var(--bubble-bot) !important;
    color: var(--ink) !important;
    border: 1px solid var(--line-soft) !important;
    border-radius: 26px 26px 26px 8px !important;
    box-shadow: 0 12px 32px -26px rgba(142, 124, 195, 0.8) !important;
    padding: 16px 24px !important;
}

.mv-chat-wrap .message .prose,
.mv-chat-wrap .message p {
    line-height: 1.78 !important;
    font-size: 14.5px !important;
    font-weight: 400;
    color: var(--ink) !important;
}
.mv-chat-wrap .message p:first-child { margin-top: 0 !important; }
.mv-chat-wrap .message p:last-child  { margin-bottom: 0 !important; }

.mv-chat-wrap .message code {
    background: rgba(167, 184, 154, 0.30) !important;
    color: var(--ink) !important;
    border-radius: 8px !important;
    padding: 1px 7px !important;
    font-size: 12.5px !important;
}
.mv-chat-wrap .message a { color: var(--ink) !important; text-decoration: underline; text-decoration-color: var(--lav); }

.mv-chat-wrap .message.pending {
    background: var(--bubble-bot) !important;
    border: 1px solid var(--line-soft) !important;
    border-radius: 26px 26px 26px 8px !important;
}

/* пустое состояние чата */
.mv-chat-empty { padding: 64px 30px 44px; text-align: center; }
.mv-empty-moon {
    display: block;
    width: 68px;
    height: 68px;
    margin: 0 auto;
    filter: drop-shadow(0 0 10px rgba(247, 193, 182, 0.9));
    animation: mv-breathe 9s ease-in-out infinite;
}
.mv-chat-empty h3 {
    margin: 22px 0 12px;
    font-family: var(--serif);
    font-weight: 400;
    font-size: 30px;
    color: var(--ink);
}
.mv-chat-empty p {
    margin: 0 auto;
    max-width: 400px;
    color: var(--ink-soft);
    font-size: 14.5px;
    line-height: 1.85;
    font-weight: 400;
}

/* ── поля ввода и кнопки ──────────────────────────────────────────── */
textarea, input[type="text"], input[type="number"] {
    font-family: 'Manrope', sans-serif !important;
}

.mv-input textarea,
.mv-input input {
    background: var(--field) !important;
    border: 1px solid var(--line) !important;
    border-radius: 20px !important;
    padding: 14px 22px !important;
    font-size: 14.5px !important;
    color: var(--ink) !important;
    box-shadow: none !important;
    transition: all 0.5s ease !important;
}
.mv-input .wrap {
    background: var(--field) !important;
    border: 1px solid var(--line) !important;
    border-radius: 20px !important;
    box-shadow: none !important;
}
.mv-input .wrap input { border: none !important; background: transparent !important; }
.mv-input textarea:focus,
.mv-input input:focus,
.mv-input .wrap:focus-within {
    border-color: rgba(142, 124, 195, 0.70) !important;
    box-shadow: 0 0 0 5px rgba(142, 124, 195, 0.16), var(--glow) !important;
}
.mv-input textarea::placeholder,
.mv-input input::placeholder { color: var(--ink-faint) !important; }

/* выпадающий список */
ul.options {
    background: var(--pop) !important;
    border: 1px solid var(--line) !important;
    border-radius: 18px !important;
    box-shadow: var(--shadow) !important;
    padding: 6px !important;
}
ul.options li, ul.options .item { color: var(--ink) !important; border-radius: 12px !important; }
ul.options li:hover, ul.options li.active, ul.options li.selected {
    background: rgba(142, 124, 195, 0.20) !important;
}

button.lg.primary, button.primary {
    background: linear-gradient(135deg, rgba(142,124,195,0.34) 0%, rgba(247,193,182,0.80) 100%) !important;
    border: 1px solid rgba(255, 244, 230, 0.70) !important;
    color: var(--navy) !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em;
    border-radius: 18px !important;
    box-shadow: 0 12px 30px -16px rgba(142, 124, 195, 0.95), var(--glow) !important;
    transition: all 0.6s ease !important;
}
button.lg.primary:hover, button.primary:hover {
    background: linear-gradient(135deg, rgba(142,124,195,0.48) 0%, rgba(247,193,182,0.95) 100%) !important;
    box-shadow: 0 16px 36px -16px rgba(142, 124, 195, 1), 0 0 60px -8px rgba(247, 193, 182, 1) !important;
}

button.secondary {
    background: var(--glass-hi) !important;
    border: 1px solid var(--line) !important;
    color: var(--ink) !important;
    border-radius: 18px !important;
    font-weight: 500 !important;
    transition: all 0.6s ease !important;
}
button.secondary:hover {
    background: var(--pill-on) !important;
    border-color: rgba(142, 124, 195, 0.55) !important;
}

/* ── статистика ───────────────────────────────────────────────────── */
.mv-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 16px;
    margin: 4px 0 30px;
}
.mv-stat {
    padding: 24px 26px;
    border-radius: 28px;
    border: 1px solid var(--line);
    background: var(--glass);
    box-shadow: 0 14px 36px -28px rgba(142, 124, 195, 0.7);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    transition: box-shadow 0.8s ease, border-color 0.8s ease;
}
.mv-stat:hover { box-shadow: var(--glow); border-color: rgba(142, 124, 195, 0.5); }
.mv-stat-value {
    font-family: var(--serif);
    font-weight: 400;
    font-size: 44px;
    line-height: 1;
    color: var(--ink);
}
.mv-stat-value::after {
    content: "";
    display: block;
    width: 26px;
    height: 1px;
    margin: 12px 0 10px;
    background: var(--sage);
}
.mv-stat-label {
    font-size: 13px;
    letter-spacing: 0.03em;
    color: var(--ink-faint);
}

/* ── фильтры-пилюли (Radio) ───────────────────────────────────────── */
.mv-filters {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    margin-bottom: 10px;
}
.mv-filters .wrap,
.mv-filters > div {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 10px !important;
}
.mv-filters label {
    display: inline-flex !important;
    align-items: center !important;
    padding: 9px 22px !important;
    border-radius: 999px !important;
    border: 1px solid var(--line) !important;
    background: var(--pill) !important;
    color: var(--ink-soft) !important;
    font-size: 13.5px !important;
    font-weight: 500 !important;
    cursor: pointer;
    transition: all 0.6s ease !important;
    box-shadow: none !important;
    margin: 0 !important;
    gap: 0 !important;
}
.mv-filters label:hover { background: var(--glass-hi) !important; }
.mv-filters label.selected {
    background: var(--pill-on) !important;
    border-color: rgba(142, 124, 195, 0.60) !important;
    color: var(--ink) !important;
    font-weight: 600 !important;
    box-shadow: 0 10px 26px -16px rgba(142, 124, 195, 0.95) !important;
}
.mv-filters input[type="radio"] { display: none !important; }
.mv-filters label > input + span { margin-left: 0 !important; color: inherit !important; }

/* ── сетка воспоминаний ───────────────────────────────────────────── */
.mv-grid { columns: 3 270px; column-gap: 20px; margin-top: 8px; }

.mv-card {
    position: relative;
    overflow: hidden;
    break-inside: avoid;
    -webkit-column-break-inside: avoid;
    page-break-inside: avoid;
    margin: 0 0 20px;
    padding: 26px 26px 22px;
    border-radius: 30px;
    border: 1px solid var(--line);
    background: var(--glass-hi);
    box-shadow: 0 16px 40px -30px rgba(142, 124, 195, 0.75);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    transition: box-shadow 0.9s ease, border-color 0.9s ease, transform 0.9s ease;
    animation: mv-fade 1.1s ease both;
    animation-delay: calc(var(--i, 0) * 70ms);
}
/* тихое пятно света в углу карточки */
.mv-card::before {
    content: "";
    position: absolute;
    top: -70px;
    right: -70px;
    width: 190px;
    height: 190px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(247, 193, 182, 0.42) 0%, transparent 68%);
    pointer-events: none;
    transition: opacity 0.9s ease;
    opacity: 0.7;
}
.mv-card > * { position: relative; }
.mv-card:hover {
    transform: translateY(-2px);
    border-color: rgba(142, 124, 195, 0.55);
    box-shadow: 0 22px 50px -30px rgba(142, 124, 195, 0.9), var(--glow);
}
.mv-card:hover::before { opacity: 1; }

@keyframes mv-fade {
    from { opacity: 0; }
    to   { opacity: 1; }
}

.mv-card-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 16px;
}

.mv-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: 0.02em;
}
.dark .mv-pill { color: #FFF4E6 !important; }

.mv-date {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 12.5px;
    color: var(--ink-faint);
    letter-spacing: 0.02em;
    white-space: nowrap;
}
.mv-date::before {
    content: "";
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: var(--sage);
}

.mv-card-text {
    margin: 0 0 18px;
    font-size: 14.5px;
    line-height: 1.78;
    color: var(--ink);
    font-weight: 400;
    word-break: break-word;
}

.mv-card-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 14px;
    border-top: 1px solid var(--divider);
}

.mv-dots { display: flex; gap: 5px; }
.mv-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: rgba(167, 184, 154, 0.45);
}
.mv-dot.on {
    background: linear-gradient(135deg, #8E7CC3, #F7C1B6);
    box-shadow: 0 0 8px rgba(247, 193, 182, 0.9);
}

.mv-id {
    font-size: 12px;
    letter-spacing: 0.06em;
    color: var(--ink-faint);
}

/* ── пустое состояние памяти ──────────────────────────────────────── */
.mv-empty {
    padding: 70px 32px;
    text-align: center;
    border-radius: 34px;
    border: 1px dashed rgba(142, 124, 195, 0.45);
    background: var(--glass);
}
.mv-empty-mark {
    font-size: 30px;
    color: var(--lav);
    animation: mv-breathe 9s ease-in-out infinite;
}
.dark .mv-empty-mark { color: var(--blush); }
.mv-empty p {
    margin: 18px auto 0;
    max-width: 360px;
    color: var(--ink-soft);
    font-size: 14.5px;
    line-height: 1.85;
}

/* ── секция удаления ──────────────────────────────────────────────── */
.mv-danger {
    margin-top: 38px;
    padding: 26px 28px 22px;
    border-radius: 30px;
    border: 1px solid rgba(247, 193, 182, 0.75);
    background: linear-gradient(135deg, rgba(247,193,182,0.30) 0%, rgba(255,244,230,0.55) 100%);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
}
.dark .mv-danger {
    border-color: rgba(247, 193, 182, 0.35);
    background: linear-gradient(135deg, rgba(247,193,182,0.16) 0%, rgba(255,244,230,0.06) 100%);
}
.mv-danger h4 {
    margin: 0 0 6px;
    font-family: var(--serif);
    font-weight: 500;
    font-size: 23px;
    color: var(--ink);
}
.mv-danger p {
    margin: 0 0 16px;
    font-size: 13.5px;
    color: var(--ink-soft);
}

button.stop {
    background: rgba(247, 193, 182, 0.55) !important;
    border: 1px solid rgba(247, 193, 182, 0.95) !important;
    color: var(--navy) !important;
    border-radius: 18px !important;
    font-weight: 600 !important;
    transition: all 0.6s ease !important;
}
.dark button.stop { color: #FFF4E6 !important; background: rgba(247,193,182,0.22) !important; }
button.stop:hover {
    background: rgba(247, 193, 182, 0.85) !important;
    box-shadow: var(--glow) !important;
}
.dark button.stop:hover { background: rgba(247,193,182,0.36) !important; }

/* ── утилиты Gradio ───────────────────────────────────────────────── */
.mv-section-title h3, .mv-section-title h2 {
    font-family: var(--serif) !important;
    font-weight: 500 !important;
    font-size: 30px !important;
    color: var(--ink) !important;
    margin: 0 0 4px !important;
}
.mv-section-title p {
    margin: 0 !important;
    font-size: 14px !important;
    color: var(--ink-soft) !important;
}

.mv-status {
    display: inline-block;
    min-height: 20px;
    font-size: 13.5px;
    color: var(--ink);
    padding: 4px 2px;
}
.mv-status.ok, .mv-status.err {
    padding: 7px 16px;
    border-radius: 999px;
}
.mv-status.ok  { background: rgba(167, 184, 154, 0.40); }
.mv-status.err { background: rgba(247, 193, 182, 0.55); }

/* ── малые экраны ─────────────────────────────────────────────────── */
@media (max-width: 700px) {
    .gradio-container { padding: 0 14px 44px !important; }
    .mv-hero { padding: 46px 24px 42px; border-radius: 30px; }
    .mv-subtitle { font-size: 19px; }
    .mv-br { display: none; }
    .mv-grid { columns: 1; }
    .tab-container > button { padding: 10px 22px !important; }
}

/* ── бережём тех, кому движение мешает ────────────────────────────── */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation: none !important;
        transition-duration: 0.01ms !important;
    }
    .mv-star, .mv-spark { opacity: 0.5; }
}
"""


# ─────────────────────────────────────────────────────────────────────
#  API-слой
# ─────────────────────────────────────────────────────────────────────

def send_message(message, history, conversation_id):
    if not message or not message.strip():
        return history, "", conversation_id

    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "username": USERNAME,
                "message": message,
                "conversation_id": conversation_id,
            },
            timeout=180,
        )
        response.raise_for_status()

        data = response.json()
        history = history + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": data["answer"]},
        ]
        return history, "", data["conversation_id"]

    except requests.exceptions.RequestException as e:
        history = history + [
            {"role": "user", "content": message},
            {
                "role": "assistant",
                "content": (
                    "Мне не удалось связаться с хранилищем. "
                    f"Проверь, запущен ли сервер.\n\n`{e}`"
                ),
            },
        ]
        return history, "", conversation_id


def fetch_memories(category="all"):
    params = {"username": USERNAME}
    if category and category != "all":
        params["category"] = category

    response = requests.get(f"{API_URL}/memories", params=params, timeout=30)
    response.raise_for_status()
    return response.json().get("memories", [])


def _stat(value, label):
    return (
        f'<div class="mv-stat">'
        f'<div class="mv-stat-value">{value}</div>'
        f'<div class="mv-stat-label">{label}</div>'
        f"</div>"
    )


def _render_stats(memories):
    total = len(memories)
    with_date = sum(1 for m in memories if m.get("event_date"))
    people = sum(1 for m in memories if m.get("category") == "person")
    achieved = sum(1 for m in memories if m.get("category") == "achievement")

    cards = [
        _stat(total, "воспоминаний"),
        _stat(with_date, "с датой"),
        _stat(people, "о людях"),
        _stat(achieved, "достижений"),
    ]
    return f'<div class="mv-stats">{"".join(cards)}</div>'


def _render_card(memory, index=0):
    category = memory.get("category") or "other"
    # порядок в CATEGORY_STYLE: подпись, глиф, подложка, цвет текста
    label, glyph, tint, color = CATEGORY_STYLE.get(category, CATEGORY_STYLE["other"])

    content = html.escape((memory.get("content") or "").strip())
    date = html.escape(str(memory.get("event_date") or "без даты"))

    importance = memory.get("importance") or 0
    try:
        importance = max(0, min(5, int(importance)))
    except (TypeError, ValueError):
        importance = 0
    dots = "".join(
        f'<span class="mv-dot{" on" if i < importance else ""}"></span>'
        for i in range(5)
    )

    return f"""
    <article class="mv-card" style="--i:{min(index, 12)};">
        <div class="mv-card-top">
            <span class="mv-pill" style="color:{color}; background:{tint};">{glyph} {label}</span>
            <span class="mv-date">{date}</span>
        </div>
        <p class="mv-card-text">{content}</p>
        <div class="mv-card-foot">
            <div class="mv-dots">{dots}</div>
            <span class="mv-id">#{memory.get("id")}</span>
        </div>
    </article>
    """


def _render_empty():
    return """
    <div class="mv-empty">
        <div class="mv-empty-mark">✦</div>
        <p>Здесь пока пусто и очень тихо.<br>
        Расскажи что-нибудь в чате — и первое воспоминание появится здесь.</p>
    </div>
    """


def load_memories(category="all", query=""):
    """Возвращает статистику, сетку карточек и обновлённый список для удаления."""
    try:
        memories = fetch_memories(category)
    except requests.exceptions.RequestException as e:
        error = (
            f'<div class="mv-empty"><div class="mv-empty-mark">✦</div>'
            f"<p>Не удалось открыть хранилище.<br>Проверь, запущен ли сервер: {html.escape(str(e))}</p></div>"
        )
        return "", error, gr.update(choices=[], value=None)

    stats_html = _render_stats(memories)

    query = (query or "").strip().lower()
    visible = [m for m in memories if query in (m.get("content") or "").lower()] if query else memories

    grid_html = "".join(_render_card(m, i) for i, m in enumerate(visible)) if visible else _render_empty()
    grid_html = f'<div class="mv-grid">{grid_html}</div>' if visible else grid_html

    choices = [
        (f"#{m['id']} · {m['content'][:58]}{'…' if len(m['content']) > 58 else ''}", m["id"])
        for m in memories
    ]

    return stats_html, grid_html, gr.update(choices=choices, value=None)


def remove_memory(memory_id, category="all", query=""):
    if memory_id is None:
        stats, grid, dropdown = load_memories(category, query)
        return '<div class="mv-status err">Сначала выбери воспоминание.</div>', stats, grid, dropdown

    try:
        response = requests.delete(
            f"{API_URL}/memories/{int(memory_id)}",
            params={"username": USERNAME},
            timeout=30,
        )

        if response.status_code == 404:
            status = '<div class="mv-status err">Такого воспоминания уже нет.</div>'
        else:
            response.raise_for_status()
            status = '<div class="mv-status ok">Воспоминание отпущено.</div>'

    except (ValueError, TypeError):
        status = '<div class="mv-status err">Некорректный идентификатор.</div>'
    except requests.exceptions.RequestException as e:
        status = f'<div class="mv-status err">Ошибка удаления: {html.escape(str(e))}</div>'

    stats, grid, dropdown = load_memories(category, query)
    return status, stats, grid, dropdown


def clear_chat():
    return [], None


# ─────────────────────────────────────────────────────────────────────
#  Интерфейс
# ─────────────────────────────────────────────────────────────────────

with gr.Blocks(title="MindVault", theme=THEME, css=CSS, fill_width=False) as app:

    gr.HTML(HERO_HTML, elem_classes="mv-html-block")

    with gr.Tabs():

        # ── ЧАТ ───────────────────────────────────────────────────────
        with gr.Tab("Чат"):
            conversation_state = gr.State(None)

            with gr.Column(elem_classes="mv-chat-wrap"):
                chatbot = gr.Chatbot(
                    type="messages",
                    height=520,
                    show_label=False,
                    placeholder=WELCOME_HTML,
                    layout="bubble",
                    elem_classes="mv-chat",
                )

            with gr.Row(equal_height=True):
                message = gr.Textbox(
                    placeholder="Расскажи мне что-нибудь…",
                    show_label=False,
                    container=False,
                    scale=9,
                    elem_classes="mv-input",
                    lines=1,
                    max_lines=6,
                )
                send_button = gr.Button("Отправить  →", variant="primary", scale=1, min_width=140)

            clear_button = gr.Button("Начать новый разговор", variant="secondary", size="sm")

            send_button.click(
                send_message,
                inputs=[message, chatbot, conversation_state],
                outputs=[chatbot, message, conversation_state],
            )
            message.submit(
                send_message,
                inputs=[message, chatbot, conversation_state],
                outputs=[chatbot, message, conversation_state],
            )
            clear_button.click(clear_chat, outputs=[chatbot, conversation_state])

        # ── ПАМЯТЬ ───────────────────────────────────────────────────
        with gr.Tab("Моя память"):
            stats_output = gr.HTML(elem_classes="mv-html-block")

            with gr.Row(equal_height=False):
                with gr.Column(scale=4, elem_classes="mv-section-title"):
                    gr.Markdown(
                        "### Твои воспоминания\n"
                        "Каждая карточка — момент, который ты решила сохранить."
                    )
                with gr.Column(scale=2, min_width=240):
                    search_box = gr.Textbox(
                        placeholder="Поиск по воспоминаниям…",
                        show_label=False,
                        container=False,
                        elem_classes="mv-input",
                    )

            category_filter = gr.Radio(
                choices=[(label, value) for label, value in CATEGORIES],
                value="all",
                show_label=False,
                container=False,
                elem_classes="mv-filters",
            )

            grid_output = gr.HTML(elem_classes="mv-html-block")

            with gr.Column(elem_classes="mv-danger"):
                gr.HTML(
                    "<h4>Отпустить воспоминание</h4>"
                    "<p>Выбери запись — она исчезнет безвозвратно.</p>",
                    elem_classes="mv-html-block",
                )
                with gr.Row(equal_height=True):
                    memory_select = gr.Dropdown(
                        choices=[],
                        show_label=False,
                        container=False,
                        scale=4,
                        elem_classes="mv-input",
                    )
                    refresh_button = gr.Button("Обновить", variant="secondary", scale=1, min_width=120)
                    delete_button = gr.Button("Удалить", variant="stop", scale=1, min_width=120)

                delete_status = gr.HTML('<div class="mv-status"></div>', elem_classes="mv-html-block")

            memory_outputs = [stats_output, grid_output, memory_select]

            refresh_button.click(
                load_memories,
                inputs=[category_filter, search_box],
                outputs=memory_outputs,
            )
            category_filter.change(
                load_memories,
                inputs=[category_filter, search_box],
                outputs=memory_outputs,
            )
            search_box.submit(
                load_memories,
                inputs=[category_filter, search_box],
                outputs=memory_outputs,
            )
            delete_button.click(
                remove_memory,
                inputs=[memory_select, category_filter, search_box],
                outputs=[delete_status, stats_output, grid_output, memory_select],
            )

    app.load(load_memories, outputs=[stats_output, grid_output, memory_select])


if __name__ == "__main__":
    app.launch(server_name="127.0.0.1", server_port=7861)