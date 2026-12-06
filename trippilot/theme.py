"""Shared TripPilot design system and escaped HTML presentation helpers."""

from html import escape

import streamlit as st


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;600&family=JetBrains+Mono:wght@400;500&display=swap');
:root{--bg:#0A0B0D;--surface:#14161A;--surface2:#1B1E24;--line:#2A2E36;--silver:#9AA3B2;--silver-light:#C3CAD6;--silver-chip:#B4BBC8;--text:#F2F4F7;--crimson:#E0243F;--crimson-hover:#F0344F;--crimson-dim:#8E1A2B;--display:'Space Grotesk','Segoe UI',system-ui,sans-serif;--body:'Inter','Segoe UI',system-ui,sans-serif;--mono:'JetBrains Mono',ui-monospace,Consolas,monospace}
*{box-sizing:border-box}
[data-testid="stAppViewContainer"]{background:radial-gradient(900px 420px at 85% -8%,rgba(224,36,63,.14),transparent 70%),var(--bg);font-family:var(--body);font-size:14px;line-height:1.55;color:var(--text);overflow-x:hidden}
[data-testid="stHeader"]{background:transparent}.block-container{max-width:1180px;padding:1.1rem 1.25rem 4rem}
h1,h2,h3,h4{font-family:var(--display)!important;letter-spacing:-.015em;color:var(--text)}h1{font-size:clamp(2rem,5vw,4rem)!important;line-height:1.04}h2{font-size:1.55rem!important}h3{font-size:1.15rem!important}
p,li,label{font-family:var(--body);color:var(--text)}small,[data-testid="stCaptionContainer"]{color:var(--silver)!important}a{color:var(--crimson)}
:focus-visible{outline:2px solid var(--crimson)!important;outline-offset:2px}
.st-key-trip-nav{position:sticky;top:0;z-index:10;margin:0 auto 1.2rem;padding:.45rem .8rem;border:1px solid var(--line);border-radius:16px;background:rgba(10,11,13,.94);backdrop-filter:blur(12px)}
.st-key-trip-nav [data-testid="stHorizontalBlock"]{align-items:center;gap:12px}
.nav-brand{font:700 18px/1.2 var(--display);white-space:nowrap;color:var(--text)}
.nav-status{font:500 11px/1.2 var(--mono);letter-spacing:.04em;text-align:right;color:var(--silver)}
.st-key-trip-nav [data-testid="stRadio"]>label{display:none}
.st-key-trip-nav [role="radiogroup"]{display:flex;gap:8px;flex-wrap:wrap}
.st-key-trip-nav [role="radiogroup"] label{display:flex;align-items:center;justify-content:center;min-height:38px;padding:8px 18px;background:var(--surface);border:1px solid var(--line);border-radius:99px;color:var(--silver-light);cursor:pointer}
.st-key-trip-nav [role="radiogroup"] label>div>div:first-child{display:none}
.st-key-trip-nav [role="radiogroup"] label:has(input:focus-visible){outline:2px solid var(--crimson);outline-offset:2px}
.st-key-trip-nav [role="radiogroup"] label p{margin:0;color:inherit;font-size:14px}
.st-key-trip-nav [role="radiogroup"] label:has(input:checked){background:var(--crimson);border-color:var(--crimson);color:#fff}
.st-key-trip-nav [role="radiogroup"] label:has(input:checked) p{color:#fff;font-weight:600}
[data-baseweb="input"],[data-baseweb="select"]>div,[data-baseweb="textarea"],[data-testid="stNumberInput"]>div>div{background:var(--surface)!important;border:1px solid var(--line)!important;border-radius:10px!important;color:var(--text)!important}
[data-baseweb="input"]:focus-within,[data-baseweb="select"]>div:focus-within,[data-baseweb="textarea"]:focus-within{border-color:var(--crimson)!important;box-shadow:0 0 0 3px rgba(224,36,63,.18)}
[data-baseweb="tag"]{background:var(--crimson-dim)!important;border-radius:99px!important}
[data-testid="stWidgetLabel"] p{color:var(--silver-light);font-size:13px;font-weight:600}
.stButton>button,.stDownloadButton>button,[data-testid="stFormSubmitButton"]>button{border-radius:10px;border:1px solid var(--line);background:var(--surface2);color:var(--text);font-weight:600;padding:.55rem 1.2rem}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:var(--silver)}
.stButton>button[kind="primary"],[data-testid="stFormSubmitButton"]>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"]{background:var(--crimson);border-color:var(--crimson);color:#fff}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{background:var(--crimson-hover);border-color:var(--crimson-hover)}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stForm"]{background:var(--surface);border:1px solid var(--line)!important;border-radius:16px}
[data-testid="stForm"]{padding:14px}
[data-testid="stExpander"]{background:var(--surface);border:1px solid var(--line);border-radius:12px}
[data-testid="stMetric"]{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:14px}
[data-testid="stMetricLabel"] p{color:var(--silver);font:500 12px/1.4 var(--mono)}
[data-testid="stMetricValue"]{font-family:var(--display);font-weight:600;font-variant-numeric:tabular-nums}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:auto}
[data-testid="stPlotlyChart"]{background:transparent}
button[data-baseweb="tab"]{font-family:var(--display);font-weight:600;color:var(--silver)}
button[data-baseweb="tab"][aria-selected="true"]{color:var(--text)}
[data-baseweb="tab-highlight"]{background:var(--crimson)!important}
[data-testid="stAlert"]{border-radius:12px;border:1px solid var(--line);background:var(--surface)}
[data-testid="stImage"] img{border-radius:12px}
.tp-section{margin:1.8rem 0 .8rem}.tp-section h2{margin:0!important}.tp-section p{color:var(--silver);margin:.25rem 0 0;font-size:14px}
.tp-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:14px 0}
.tp-stat{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:14px 18px}
.tp-stat b{display:block;font:600 26px/1.2 var(--display);font-variant-numeric:tabular-nums}
.tp-stat span{font:400 12px/1.5 var(--mono);color:var(--silver)}
.tp-hero{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:22px;padding:24px;margin-bottom:12px;background:linear-gradient(135deg,var(--surface),var(--bg))}
.tp-hero h1{font-size:clamp(2rem,5vw,4rem)!important;margin:8px 0}.tp-hero p{color:var(--silver-light);font-size:16px;max-width:58ch}
.tp-tag{font:500 11px var(--mono);letter-spacing:.08em;color:var(--silver-light);text-transform:uppercase}
.tp-card{background:var(--surface);border:1px solid var(--line);border-radius:16px;overflow:hidden;height:100%}.tp-card img{width:100%;height:150px;object-fit:cover;display:block}.tp-card div{padding:14px}.tp-card h4{margin:0 0 6px;font-size:16px!important}.tp-card p{margin:0;color:var(--silver);font-size:13px}.tp-score{font-family:var(--display);color:var(--crimson);font-weight:700}
.tp-panel-title{font:600 16px/1.3 var(--display);margin:0 0 12px;color:var(--text)}
.agent-row{display:flex;gap:11px;padding:14px 0;border-bottom:1px solid var(--line)}.agent-row:last-child{border-bottom:0;padding-bottom:0}
.agent-dot{flex:0 0 10px;width:10px;height:10px;margin-top:3px;border-radius:50%;background:#5B6472}
.agent-dot.done{background:var(--crimson)}.agent-dot.active{background:#fff;box-shadow:0 0 0 4px rgba(224,36,63,.4)}
.agent-row strong{display:block;font:600 14px/1.25 var(--display);color:var(--text)}.agent-row span{display:block;margin-top:4px;font:400 12px/1.45 var(--body);color:var(--silver)}
.day-heading{display:flex;align-items:baseline;gap:12px;margin:0 0 14px}.day-heading h2{margin:0;font:600 24px/1.2 var(--display)}.day-heading span{font:400 12px/1.4 var(--mono);color:var(--silver)}
.st-key-day-tabs [data-testid="stRadio"]>label{display:none}.st-key-day-tabs [role="radiogroup"]{display:flex;width:100%;gap:8px}
.st-key-day-tabs [role="radiogroup"]>div{flex:1;min-width:0}.st-key-day-tabs [role="radiogroup"] label{width:100%;min-width:0;display:flex;align-items:center;justify-content:center;min-height:62px;padding:10px 12px;background:var(--surface);border:1px solid var(--line);border-radius:14px;cursor:pointer}
.st-key-day-tabs [role="radiogroup"] label>div>div:first-child{display:none}.st-key-day-tabs [role="radiogroup"] label:has(input:focus-visible){outline:2px solid var(--crimson);outline-offset:2px}.st-key-day-tabs [role="radiogroup"] label p{margin:0;text-align:center;white-space:pre-line;font:600 15px/1.4 var(--display);color:var(--silver-light)}
.st-key-day-tabs [role="radiogroup"] label:has(input:checked){border-color:var(--crimson);color:#fff}.st-key-day-tabs [role="radiogroup"] label:has(input:checked) p{color:#fff}
.tp-route-note{margin-top:12px;padding:12px;border:1px dashed var(--crimson-dim);border-radius:12px;color:var(--silver-light);font:400 12px/1.6 var(--body)}.tp-route-note b{color:#fff}
.chat-thread{display:flex;flex-direction:column;gap:10px;margin:12px 0}.chat-bubble{max-width:88%;padding:10px 14px;border-radius:14px;font:400 13px/1.5 var(--body);overflow-wrap:anywhere}
.chat-bubble.user{align-self:flex-end;background:var(--crimson);color:#fff}.chat-bubble.agent{align-self:flex-start;background:var(--surface2);border:1px solid var(--line);color:#D5DAE3}
.budget-left{margin:4px 0 18px}.budget-left strong{display:block;font:600 28px/1.2 var(--display);color:var(--text)}.budget-left span{font:400 11px/1.5 var(--mono);color:var(--silver)}
.budget-row{display:grid;grid-template-columns:92px 1fr 90px;align-items:center;gap:10px;margin:10px 0;font:400 12px/1.3 var(--body);color:var(--silver-light)}
.budget-track{height:6px;border-radius:9px;background:var(--line);overflow:hidden}.budget-fill{height:100%;border-radius:9px;background:var(--crimson)}
.boarding-pass{display:grid;grid-template-columns:minmax(0,1fr) 300px;min-height:280px;margin:18px 0;overflow:hidden;border-radius:22px;background:var(--surface);box-shadow:0 18px 40px rgba(0,0,0,.28)}
.boarding-main{padding:30px 36px;background:#E9ECF1;color:#0A0B0D}.boarding-label{font:500 11px var(--mono);letter-spacing:.08em}.boarding-route{display:flex;align-items:center;gap:12px;margin:24px 0;font:700 clamp(38px,8vw,104px)/.95 var(--display);letter-spacing:-.04em;overflow-wrap:anywhere}.boarding-arrow{color:var(--crimson)}
.boarding-meta{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.boarding-meta span{display:block;font:400 10px/1.4 var(--mono);letter-spacing:.05em}.boarding-meta b{display:block;margin-top:6px;font:600 22px/1.2 var(--display);overflow-wrap:anywhere}
.boarding-stub{position:relative;padding:26px 24px;border:1px solid var(--line);border-left:2px dashed var(--crimson-dim);border-radius:0 22px 22px 0;background:var(--surface)}
.boarding-stub:before,.boarding-stub:after{content:"";position:absolute;left:-16px;width:30px;height:30px;border-radius:50%;background:var(--bg)}
.boarding-stub:before{top:-16px}.boarding-stub:after{bottom:-16px}
.boarding-stub h4{margin:0 0 12px;font:600 16px var(--display)}.boarding-stub ol{padding-left:20px;margin:0;color:var(--silver-light);font-size:12px;line-height:1.7}
.boarding-barcode{height:42px;margin-top:18px;background:repeating-linear-gradient(90deg,#F2F4F7 0 2px,transparent 2px 4px,#F2F4F7 4px 5px,transparent 5px 8px);opacity:.85}
.sample-note{padding:12px;border:1px solid var(--line);border-left:3px solid var(--crimson);border-radius:10px;background:var(--surface);color:var(--silver-light);font-size:13px}
@media(max-width:760px){.block-container{padding:1rem .75rem 3rem}.st-key-trip-nav{position:relative;padding:8px}.st-key-trip-nav [data-testid="stHorizontalBlock"]{gap:6px}.st-key-trip-nav [role="radiogroup"]{gap:4px}.st-key-trip-nav [role="radiogroup"] label{padding:8px 10px}.boarding-pass{grid-template-columns:1fr}.boarding-main{padding:24px;border-radius:22px 22px 0 0}.boarding-stub{border-left:1px solid var(--line);border-top:2px dashed var(--crimson-dim);border-radius:0 0 22px 22px}.boarding-stub:before,.boarding-stub:after{left:auto;top:-16px}.boarding-stub:before{left:-16px}.boarding-stub:after{right:-16px}.boarding-meta{grid-template-columns:repeat(2,minmax(0,1fr))}.boarding-route{font-size:clamp(36px,14vw,76px)}.day-heading{flex-wrap:wrap}.tp-section{margin:1.35rem 0 .65rem}.tp-section h2{font-size:1.35rem!important}}
@media(max-width:760px){[data-testid="stHorizontalBlock"]{flex-direction:column!important;align-items:stretch!important;gap:12px!important}[data-testid="stHorizontalBlock"]>[data-testid="stColumn"]{width:100%!important;min-width:0!important;flex:1 1 100%!important}.st-key-trip-nav [data-testid="stHorizontalBlock"]{flex-direction:row!important;align-items:center!important;flex-wrap:wrap}.st-key-trip-nav [data-testid="stColumn"]{width:auto!important;flex:1 1 auto!important}.st-key-planner-console [data-testid="stHorizontalBlock"]{flex-direction:column!important;align-items:stretch!important}.st-key-planner-console [data-testid="stColumn"]{width:100%!important;flex:1 1 100%!important}}
@media(max-width:480px){[data-testid="stMain"]{overflow-x:hidden}.st-key-trip-nav [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;gap:6px}.st-key-trip-nav [data-testid="stColumn"]{width:auto!important;min-width:0!important}.st-key-trip-nav [data-testid="stColumn"]:first-child{flex:0 0 auto!important}.st-key-trip-nav [data-testid="stColumn"]:nth-child(2){flex:1 1 auto!important}.st-key-trip-nav [data-testid="stColumn"]:nth-child(3){display:none}.st-key-trip-nav .nav-brand{font-size:16px}.st-key-trip-nav [role="radiogroup"]{flex-wrap:nowrap;gap:3px}.st-key-trip-nav [role="radiogroup"] label{min-height:34px;padding:6px 7px}.st-key-trip-nav [role="radiogroup"] label p{font-size:12px}.st-key-day-tabs [role="radiogroup"]{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.st-key-day-tabs [role="radiogroup"]>div{min-width:0}.st-key-day-tabs [role="radiogroup"] label{min-height:54px;padding:8px 5px}.st-key-day-tabs [role="radiogroup"] label p{font-size:12px;line-height:1.3}.budget-row{grid-template-columns:76px 1fr 72px;gap:6px}.boarding-main{padding:20px}.boarding-route{font-size:clamp(32px,12vw,56px);gap:8px}.boarding-meta{gap:8px}.boarding-meta b{font-size:18px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
"""


def inject_theme() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def _e(value) -> str:
    return escape(str(value if value is not None else ""))


def section(title: str, subtitle: str = "") -> None:
    sub = f"<p>{_e(subtitle)}</p>" if subtitle else ""
    st.markdown(f'<div class="tp-section"><h2>{_e(title)}</h2>{sub}</div>', unsafe_allow_html=True)


def stat_row(items: list[tuple[str, str]]) -> None:
    cells = "".join(f'<div class="tp-stat"><b>{_e(value)}</b><span>{_e(label)}</span></div>' for value, label in items)
    st.markdown(f'<div class="tp-stats">{cells}</div>', unsafe_allow_html=True)


def agent_panel(rows: list[tuple[str, str, str]]) -> None:
    content = "".join(
        f'<div class="agent-row"><i class="agent-dot {_e(status)}"></i><div><strong>{_e(title)}</strong><span>{_e(detail)}</span></div></div>'
        for title, detail, status in rows
    )
    st.markdown(f'<div class="tp-panel-title">Agent</div>{content}', unsafe_allow_html=True)


def chat_bubble(role: str, message: str) -> str:
    bubble_role = "user" if role == "user" else "agent"
    return f'<div class="chat-bubble {bubble_role}">{_e(message)}</div>'


def route_note(text: str) -> None:
    st.markdown(f'<div class="tp-route-note"><b>Why these stops</b><br>{_e(text)}</div>', unsafe_allow_html=True)


def budget_summary(remaining: float, budget: float, categories: dict[str, float]) -> None:
    items = [
        ("Stay", categories.get("Hotel accommodation", 0)),
        ("Food", categories.get("Food and restaurants", 0)),
        ("Transport", categories.get("Transportation", 0) + categories.get("Local transportation", 0)),
        ("Activities", categories.get("Tourist attractions and activities", 0)),
    ]
    bars = "".join(
        f'<div class="budget-row"><span>{_e(name)}</span><div class="budget-track"><div class="budget-fill" style="width:{max(0, min(100, amount / budget * 100 if budget else 0)):.1f}%"></div></div><span>₹{amount:,.0f}</span></div>'
        for name, amount in items
    )
    st.markdown(
        f'<div class="budget-left"><strong>₹{remaining:,.0f}</strong><span>BUDGET LEFT (SAMPLE ESTIMATE)</span></div>{bars}',
        unsafe_allow_html=True,
    )


def boarding_pass(origin: str, destination: str, travellers: int, days: int, style: str,
                  budget: float, itinerary: list[dict]) -> None:
    origin_code = "".join(character for character in str(origin) if character.isalnum())[:3].upper() or "—"
    destination_code = "".join(character for character in str(destination) if character.isalnum())[:3].upper() or "—"
    list_items = "".join(
        f'<li><b>Day {int(day)}:</b> {_e(", ".join(_e_stop["name"] for _e_stop in itinerary if _e_stop.get("day") == day) or "No scheduled stops")}</li>'
        for day in range(1, max(1, int(days)) + 1)
    )
    st.markdown(
        f'<article class="boarding-pass"><div class="boarding-main"><div class="boarding-label">BOARDING PASS</div>'
        f'<div class="boarding-route"><span>{_e(origin_code)}</span><span class="boarding-arrow">→</span><span>{_e(destination_code)}</span></div>'
        f'<div class="boarding-meta"><div><span>TRAVELLERS</span><b>{int(travellers)}</b></div><div><span>DAYS</span><b>{int(days)}</b></div>'
        f'<div><span>STYLE</span><b>{_e(style)}</b></div><div><span>BUDGET</span><b>₹{budget:,.0f}</b></div></div></div>'
        f'<div class="boarding-stub"><h4>Day plan</h4><ol>{list_items}</ol><div class="boarding-barcode"></div></div></article>',
        unsafe_allow_html=True,
    )


def style_plotly(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": "#F2F4F7"},
        colorway=["#E0243F", "#9AA3B2", "#F2F4F7", "#8E1A2B", "#5B6472"],
        margin={"l": 8, "r": 8, "t": 36, "b": 8},
        xaxis={"gridcolor": "#2A2E36", "zeroline": False},
        yaxis={"gridcolor": "#2A2E36", "zeroline": False},
    )
    return fig
