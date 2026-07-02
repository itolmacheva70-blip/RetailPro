import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from data_processing import load_and_clean_data

st.set_page_config(page_title="RetailPro — Дашборд продаж", layout="wide")

GREEN = "#4CAF50"
WHITE = "#FFFFFF"
LIGHT_YELLOW = "#FFF9C4"
DARK = "#1a1a1a"

st.markdown(f"""
<style>
    .header-title  {{
        font-size: 2rem; font-weight: 700; color: {DARK};
        margin-bottom: 0.15rem;
    }}
    .header-subtitle {{
        font-size: 1rem; color: #666; margin-bottom: 1.2rem;
    }}
    .kpi-card {{
        background: {WHITE}; border-radius: 12px; padding: 1.1rem 1.2rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06); text-align: center;
        border-left: 5px solid {GREEN}; margin-bottom: 0.4rem;
    }}
    .kpi-label {{ font-size: 0.82rem; color: #666; }}
    .kpi-value {{ font-size: 1.6rem; font-weight: 700; color: {DARK}; }}
    .filter-label {{ font-size: 0.72rem; color: #888; margin-bottom: 0.15rem; }}
    .filter-summary {{
        background: #f5f7fa; border-radius: 8px; padding: 0.5rem 1rem;
        font-size: 0.82rem; color: #555; margin-bottom: 1rem;
        border: 1px solid #e8eaed;
    }}
    .period-line {{
        text-align: center; font-size: 0.82rem; color: #888;
        padding: 0.35rem; background: #f9f9f9; border-radius: 8px;
        margin-bottom: 1rem;
    }}
    .insight-box {{
        background: {LIGHT_YELLOW}; border-left: 4px solid {GREEN};
        padding: 0.7rem 1rem; border-radius: 8px;
        margin-bottom: 0.4rem; font-size: 0.88rem;
    }}
    .stButton button {{ background: {GREEN}; color: white; border: none; }}
    .stButton button:hover {{ background: #388E3C; color: white; }}
    section[data-testid="stSidebar"] {{ width: 0px !important; display: none; }}
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{ white-space: nowrap !important; overflow: visible !important; text-overflow: clip !important; }}
    div[data-testid="stSelectbox"] {{ min-width: 70px !important; }}
    div[data-testid="stSelectbox"] div[data-baseweb="select"] span {{ white-space: nowrap !important; }}
</style>
""", unsafe_allow_html=True)

# ── data ─────────────────────────────────────────────────────────────
@st.cache_data
def get_data():
    return load_and_clean_data("sales_data.xlsx")

with st.spinner("Загрузка данных..."):
    df = get_data()

min_date = df["дата_продажи"].min()
max_date = df["дата_продажи"].max()
regions_all = sorted(df["регион"].unique().tolist())
categories_all = sorted(df["категория_товара"].unique().tolist())

# ── 1. HEADER ────────────────────────────────────────────────────────
st.markdown('<div class="header-title">Дашборд продаж RetailPro</div>', unsafe_allow_html=True)
st.markdown('<div class="header-subtitle">Анализ ключевых показателей за выбранный период</div>', unsafe_allow_html=True)

# ── 2. FILTERS ───────────────────────────────────────────────────────
MONTHS_RU = [
    "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
]

YEAR_RANGE = range(min_date.year, max_date.year + 1)

# clear stale session keys on code update
if st.session_state.get("sd_ver") != 3:
    for k in list(st.session_state.keys()):
        del st.session_state[k]

if "sd_ver" not in st.session_state:
    st.session_state.sd_ver = 3
    st.session_state.sd_day = min_date.day
    st.session_state.sd_month = min_date.month
    st.session_state.sd_year = min_date.year
    st.session_state.ed_day = max_date.day
    st.session_state.ed_month = max_date.month
    st.session_state.ed_year = max_date.year
    st.session_state.regions = regions_all
    st.session_state.cats = categories_all
    st.session_state.agg = "Месяц"


def make_date_from_sess(prefix: str):
    day = st.session_state[f"{prefix}_day"]
    month = st.session_state[f"{prefix}_month"]
    year = st.session_state[f"{prefix}_year"]
    last = pd.Timestamp(year, month, 1).days_in_month
    return pd.Timestamp(year=year, month=month, day=min(day, last))


def set_preset(days: int):
    d = (max_date - pd.Timedelta(days=days))
    st.session_state.sd_day = d.day
    st.session_state.sd_month = d.month
    st.session_state.sd_year = d.year
    st.session_state.ed_day = max_date.day
    st.session_state.ed_month = max_date.month
    st.session_state.ed_year = max_date.year


def reset_all():
    st.session_state.sd_day = min_date.day
    st.session_state.sd_month = min_date.month
    st.session_state.sd_year = min_date.year
    st.session_state.ed_day = max_date.day
    st.session_state.ed_month = max_date.month
    st.session_state.ed_year = max_date.year
    st.session_state.regions = regions_all
    st.session_state.cats = categories_all
    st.session_state.agg = "Месяц"


fcol = st.columns([5, 1.5, 1.5, 1, 0.8])

with fcol[0]:
    st.markdown('<div class="filter-label">📅 Период</div>', unsafe_allow_html=True)
    dcol = st.columns(2)

    with dcol[0]:
        st.markdown(
            "<span style='font-size:0.75rem;color:#888;'>Начало</span>",
            unsafe_allow_html=True,
        )
        sd = st.columns([1.5, 2.5, 2])
        with sd[0]:
            st.selectbox("Д", range(1, 32), key="sd_day", label_visibility="collapsed",
                         format_func=lambda x: f"{x:02d}")
        with sd[1]:
            st.selectbox("М", range(1, 13), key="sd_month", label_visibility="collapsed",
                         format_func=lambda x: MONTHS_RU[x - 1])
        with sd[2]:
            st.selectbox("Г", YEAR_RANGE, key="sd_year", label_visibility="collapsed")

    with dcol[1]:
        st.markdown(
            "<span style='font-size:0.75rem;color:#888;'>Конец</span>",
            unsafe_allow_html=True,
        )
        ed = st.columns([1.5, 2.5, 2])
        with ed[0]:
            st.selectbox("Д", range(1, 32), key="ed_day", label_visibility="collapsed",
                         format_func=lambda x: f"{x:02d}")
        with ed[1]:
            st.selectbox("М", range(1, 13), key="ed_month", label_visibility="collapsed",
                         format_func=lambda x: MONTHS_RU[x - 1])
        with ed[2]:
            st.selectbox("Г", YEAR_RANGE, key="ed_year", label_visibility="collapsed")

    start_date = make_date_from_sess("sd")
    end_date = make_date_from_sess("ed")
    period_len_days = (end_date - start_date).days
    previous_end = start_date
    previous_start = previous_end - pd.Timedelta(days=period_len_days)

    pcol = st.columns(4)
    with pcol[0]:
        st.button("За неделю", on_click=set_preset, args=(7,), use_container_width=True)
    with pcol[1]:
        st.button("За месяц", on_click=set_preset, args=(30,), use_container_width=True)
    with pcol[2]:
        st.button("За квартал", on_click=set_preset, args=(90,), use_container_width=True)
    with pcol[3]:
        st.button("За год", on_click=set_preset, args=(365,), use_container_width=True)



with fcol[1]:
    st.markdown('<div class="filter-label">📍 Регион</div>', unsafe_allow_html=True)
    sel_regions = st.multiselect("Регион", regions_all, key="regions")

with fcol[2]:
    st.markdown('<div class="filter-label">🏷️ Категория</div>', unsafe_allow_html=True)
    sel_cats = st.multiselect("Категория", categories_all, key="cats")

with fcol[3]:
    st.markdown('<div class="filter-label">⏱ Агрегация</div>', unsafe_allow_html=True)
    agg_level = st.selectbox("Агрегация", ["День", "Неделя", "Месяц"], key="agg")

with fcol[4]:
    st.markdown('<div class="filter-label">&nbsp;</div>', unsafe_allow_html=True)
    st.button("🔄 Сбросить", on_click=reset_all, use_container_width=True)

# summary line
region_summary = f"Регионы: {'Все' if len(sel_regions) == len(regions_all) else f'{len(sel_regions)} из {len(regions_all)}'}"
cat_summary = f"Категории: {'Все' if len(sel_cats) == len(categories_all) else f'{len(sel_cats)} из {len(categories_all)}'}"
st.markdown(
    f'<div class="filter-summary">📆 {start_date.strftime("%d.%m.%Y")} — {end_date.strftime("%d.%m.%Y")} &nbsp;|&nbsp; '
    f"{region_summary} &nbsp;|&nbsp; {cat_summary}</div>",
    unsafe_allow_html=True,
)

# ── FILTER ───────────────────────────────────────────────────────────
if start_date > end_date:
    st.warning("⚠️ Дата начала не может быть больше даты конца.")
    st.stop()

mask = (
    (df["дата_продажи"] >= start_date)
    & (df["дата_продажи"] <= end_date)
    & (df["регион"].isin(sel_regions))
    & (df["категория_товара"].isin(sel_cats))
)
filtered = df.loc[mask].copy()

if filtered.empty:
    st.warning("Нет данных для выбранных фильтров. Измените параметры.")
    st.stop()

# ── 3. KPI ───────────────────────────────────────────────────────────
total_revenue = filtered["сумма_транзакции"].sum()
avg_check = filtered["сумма_транзакции"].mean()
sales_count = len(filtered)

# dynamics: compare selected period vs equal-length period before it
period_len = (end_date - start_date).days
prev_end = start_date
prev_start = prev_end - pd.Timedelta(days=period_len)

rev_current = filtered["сумма_транзакции"].sum()
cnt_current = len(filtered)

prev_data = df[
    (df["дата_продажи"] >= prev_start)
    & (df["дата_продажи"] < prev_end)
]
rev_prev = prev_data["сумма_транзакции"].sum()
cnt_prev = len(prev_data)

# enough data in both periods and sensible comparison
if rev_prev > 0 and cnt_prev >= 10 and abs(rev_current / rev_prev) < 20:
    delta_pct = (rev_current - rev_prev) / rev_prev * 100
    delta_str = f"{'+' if delta_pct >= 0 else ''}{delta_pct:.1f}%"
    delta_color = GREEN if delta_pct >= 0 else "#E53935"
else:
    delta_str = "Н/Д"
    delta_color = "#999"

def fmt_currency(val):
    return f"{val:,.0f} ₽".replace(",", " ")

def fmt_number(val):
    return f"{val:,.0f}".replace(",", " ")

period_days = (end_date - start_date).days
if period_days == 7:
    dynamics_label = "Динамика за неделю"
elif period_days == 30:
    dynamics_label = "Динамика за месяц"
elif period_days == 90:
    dynamics_label = "Динамика за квартал"
elif period_days == 365:
    dynamics_label = "Динамика за год"
else:
    dynamics_label = f"Динамика за {period_days} дней"

kpi_cols = st.columns(4)
kpi_data = [
    ("Общая выручка", fmt_currency(total_revenue), ""),
    ("Средний чек", fmt_currency(avg_check), ""),
    ("Количество продаж", fmt_number(sales_count), ""),
    (dynamics_label, delta_str, delta_color),
]
for col, (label, value, color) in zip(kpi_cols, kpi_data):
    val_style = f"color:{color};" if color else ""
    col.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value" style="{val_style}">{value}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

st.markdown(
    f'<div class="period-line">📊 Данные за период: '
    f'{start_date.strftime("%d.%m.%Y")} — {end_date.strftime("%d.%m.%Y")} '
    f"&nbsp;·&nbsp; {fmt_number(sales_count)} транзакций</div>",
    unsafe_allow_html=True,
)

# ── 4. CHARTS ────────────────────────────────────────────────────────
chart_cols = st.columns([1.6, 1])

# --- line chart ---
freq_map = {"День": "D", "Неделя": "W-MON", "Месяц": "ME"}
freq = freq_map[agg_level]

ts = (
    filtered.set_index("дата_продажи")
    .resample(freq)["сумма_транзакции"]
    .sum()
    .reset_index()
)

with chart_cols[0]:
    st.markdown("#### 📈 Динамика продаж")
    fig_line = px.line(
        ts, x="дата_продажи", y="сумма_транзакции",
        markers=True, line_shape="spline",
        color_discrete_sequence=[GREEN],
        labels={"дата_продажи": "", "сумма_транзакции": "Выручка (₽)"},
        height=360,
    )
    fig_line.update_traces(
        line=dict(width=2.5),
        marker=dict(size=5, color=GREEN),
        hovertemplate="%{x|%d.%m.%Y}<br>%{y:,.0f} ₽<extra></extra>",
    )
    fig_line.update_layout(
        hovermode="x unified",
        margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor=WHITE, paper_bgcolor=WHITE,
        xaxis=dict(showgrid=False, tickformat="%d.%m"),
        yaxis=dict(showgrid=True, gridcolor="#eee"),
    )
    fig_line.update_xaxes(rangeslider_visible=True)
    st.plotly_chart(fig_line, use_container_width=True)

REGION_COLORS = {
    "Москва": "#2E7D32",
    "Санкт-Петербург": "#1565C0",
    "Новосибирск": "#EF6C00",
    "Екатеринбург": "#00897B",
    "Казань": "#6A1B9A",
    "Краснодар": "#689F38",
}
region_order = sorted(filtered["регион"].unique().tolist())
colors_reg = [REGION_COLORS[r] for r in region_order]

# --- bar chart ---
with chart_cols[1]:
    st.markdown("#### 📊 Выручка по регионам")
    region_rev = (
        filtered.groupby("регион")["сумма_транзакции"]
        .sum().sort_values(ascending=True).reset_index()
    )
    fig_bar = px.bar(
        region_rev, x="сумма_транзакции", y="регион",
        orientation="h", text_auto=".0f",
        color="регион", color_discrete_sequence=colors_reg,
        color_discrete_map=REGION_COLORS,
        labels={"сумма_транзакции": "Выручка (₽)", "регион": ""},
        height=360,
    )
    fig_bar.update_traces(
        texttemplate="%{x:,.0f} ₽",
        hovertemplate="%{y}<br>%{x:,.0f} ₽<extra></extra>",
    )
    fig_bar.update_layout(
        showlegend=False,
        margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor=WHITE, paper_bgcolor=WHITE,
        xaxis=dict(showgrid=True, gridcolor="#eee"),
        yaxis=dict(showgrid=False),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ── trend helpers ────────────────────────────────────────────────────


def calc_trends(full_df, group_col, period_start, period_end):
    period_len = (period_end - period_start).days
    prev_start = period_start - pd.Timedelta(days=period_len)
    rows = []
    for val in sorted(full_df[group_col].unique()):
        d = full_df[full_df[group_col] == val]
        cur = d[
            (d["дата_продажи"] >= period_start) & (d["дата_продажи"] <= period_end)
        ]["сумма_транзакции"].sum()
        prev = d[
            (d["дата_продажи"] >= prev_start) & (d["дата_продажи"] < period_start)
        ]["сумма_транзакции"].sum()
        chg = ((cur - prev) / prev * 100) if prev > 10 else None
        rows.append((val, cur, chg))
    return rows


def trend_cell(chg):
    if chg is None:
        return "Н/Д", "➡️", "#999"
    if chg > 0:
        return f"+{chg:.1f}%", "📈", GREEN
    if chg < 0:
        return f"{chg:.1f}%", "📉", "#E53935"
    return "0.0%", "➡️", "#999"


# --- dynamics by region (stacked area chart) ---
st.markdown("#### 📈 Динамика продаж по регионам")

ts_reg = (
    filtered.set_index("дата_продажи")
    .groupby("регион")
    .resample(freq)["сумма_транзакции"]
    .sum()
    .reset_index()
)

with st.expander("ℹ️ Что это даёт?", expanded=False):
    st.markdown(
        "Позволяет увидеть вклад каждого региона в общую динамику. "
        "Если общая выручка растёт, но какой-то регион падает — это сигнал к действию."
    )

chart_type = st.radio(
    "Тип графика:",
    ["С областями (stacked)", "Линии"],
    horizontal=True,
    label_visibility="collapsed",
)

colors_subset = [REGION_COLORS.get(r, "#999") for r in ts_reg["регион"].unique()]

if chart_type == "С областями (stacked)":
    fig_reg = px.area(
        ts_reg, x="дата_продажи", y="сумма_транзакции", color="регион",
        line_group="регион",
        color_discrete_sequence=colors_subset,
        labels={"дата_продажи": "", "сумма_транзакции": "Выручка (₽)", "регион": ""},
        height=400,
    )
else:
    fig_reg = px.line(
        ts_reg, x="дата_продажи", y="сумма_транзакции", color="регион",
        markers=True, line_shape="spline",
        color_discrete_sequence=colors_subset,
        labels={"дата_продажи": "", "сумма_транзакции": "Выручка (₽)", "регион": ""},
        height=400,
    )
    fig_reg.update_traces(line=dict(width=2), marker=dict(size=4))

fig_reg.for_each_trace(
    lambda t: t.update(
        hovertemplate="%{x|%d.%m.%Y}<br>%{y:,.0f} ₽<extra></extra>",
    )
)
fig_reg.update_layout(
    hovermode="x unified",
    margin=dict(l=10, r=10, t=10, b=10),
    plot_bgcolor=WHITE, paper_bgcolor=WHITE,
    xaxis=dict(showgrid=False, tickformat="%d.%m"),
    yaxis=dict(showgrid=True, gridcolor="#eee"),
    legend=dict(orientation="h", y=-0.28, title_text=""),
)
fig_reg.update_xaxes(rangeslider_visible=True)
st.plotly_chart(fig_reg, use_container_width=True)

# ── trend helper: HTML table row ────────────────────────────────────
def build_trend_html(rows, name_col, color_map):
    # sort by chg descending (highest growth first)
    sorted_rows = sorted(rows, key=lambda r: r[2] if r[2] is not None else -999, reverse=True)
    html = ""
    for val, rev, chg in sorted_rows:
        color_hex = color_map.get(val, "#999")
        rev_fmt = f"{rev:,.0f} ₽".replace(",", " ")
        pct_str, arrow, color_pct = trend_cell(chg)
        html += f"""
        <tr>
            <td style="padding:5px 10px;border-bottom:1px solid #eee;">
                <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{color_hex};margin-right:8px;"></span>{val}
            </td>
            <td style="padding:5px 10px;border-bottom:1px solid #eee;text-align:right;font-weight:600;">{rev_fmt}</td>
            <td style="padding:5px 10px;border-bottom:1px solid #eee;text-align:right;color:{color_pct};font-weight:600;">{pct_str}</td>
            <td style="padding:5px 10px;border-bottom:1px solid #eee;text-align:center;font-size:1.1rem;">{arrow}</td>
        </tr>"""
    return html


def trend_table_block(rows, name_col, color_map, label_singular, label_plural):
    st.markdown(f"#### 📋 Тренды по {label_plural}")
    prev_end_display = previous_end - pd.Timedelta(days=1)
    st.caption(
        f"📅 Период: {start_date.strftime('%d.%m.%Y')} — {end_date.strftime('%d.%m.%Y')}  |  "
        f"📊 Динамика vs {previous_start.strftime('%d.%m.%Y')} — {prev_end_display.strftime('%d.%m.%Y')}"
    )

    hcols = st.columns([2, 2, 1, 1])
    with hcols[0]:
        st.markdown(f"**{label_singular}**")
        st.caption(f"Название {label_singular.lower()} продаж")
    with hcols[1]:
        st.markdown("**Выручка**")
        st.caption("Сумма всех транзакций за выбранный период")
    with hcols[2]:
        st.markdown("**Динамика**")
        st.caption("Изменение vs предыдущий период (%)")
    with hcols[3]:
        st.markdown("**Тренд**")
        st.caption("📈 рост / 📉 падение")

    # total row
    cur_total = sum(r[1] for r in rows)
    prev_total = sum(
        df.loc[
            (df["дата_продажи"] >= previous_start) & (df["дата_продажи"] < start_date) & (df[name_col] == r[0]),
            "сумма_транзакции"
        ].sum()
        for r in rows
    ) if rows else 0
    total_chg = ((cur_total - prev_total) / prev_total * 100) if prev_total > 10 else None
    tot_pct, tot_arrow, tot_color = trend_cell(total_chg)
    rev_total = f"{cur_total:,.0f} ₽".replace(",", " ")

    body_html = build_trend_html(rows, name_col, color_map)
    body_html += f"""
        <tr style="background:#f5f7fa;font-weight:700;">
            <td style="padding:6px 10px;border-top:2px solid #ccc;">Итого</td>
            <td style="padding:6px 10px;border-top:2px solid #ccc;text-align:right;">{rev_total}</td>
            <td style="padding:6px 10px;border-top:2px solid #ccc;text-align:right;color:{tot_color};">{tot_pct}</td>
            <td style="padding:6px 10px;border-top:2px solid #ccc;text-align:center;">{tot_arrow}</td>
        </tr>"""

    st.markdown(
        f"""<table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
    <thead>
        <tr style="background:#f5f7fa;">
            <th style="padding:6px 10px;text-align:left;font-weight:600;">{label_singular}</th>
            <th style="padding:6px 10px;text-align:right;font-weight:600;">Выручка</th>
            <th style="padding:6px 10px;text-align:right;font-weight:600;">Динамика</th>
            <th style="padding:6px 10px;text-align:center;font-weight:600;">Тренд</th>
        </tr>
    </thead>
    <tbody>{body_html}</tbody>
</table>""",
        unsafe_allow_html=True,
    )

    with st.expander("ℹ️ Как читать эту таблицу?"):
        if label_singular == "Регион":
            use_advice = "можно масштабировать успех"
            decline_advice = "требуют внимания и анализа"
        else:
            use_advice = "можно усиливать ассортимент и продвижение"
            decline_advice = "требуют анализа причин (цены, конкуренция, сезонность)"
        prev_end_display = (previous_end - pd.Timedelta(days=1)).strftime('%d.%m.%Y')
        st.markdown(f"""
**Что показывает таблица:**
- **Выручка** — сумма всех транзакций по {label_singular.lower()} за выбранный период
- **Динамика** — процент изменения выручки по сравнению с предыдущим периодом такой же длительности (например, если выбран месяц — сравнивается с предыдущим месяцем)
- **Тренд** — визуальный индикатор направления изменений

**Пример:**
Если выбран период {start_date.strftime('%d.%m.%Y')} — {end_date.strftime('%d.%m.%Y')} ({period_len_days} дн.),
то динамика считается по сравнению с {previous_start.strftime('%d.%m.%Y')} — {prev_end_display} (предыдущие {period_len_days} дн.).

**Как использовать:**
- {label_plural.title()} с 📈 — растут, {use_advice}
- {label_plural.title()} с 📉 — падают, {decline_advice}
""")

# --- region trend table ---
region_trends = calc_trends(df, "регион", start_date, end_date)
trend_table_block(region_trends, "регион", REGION_COLORS, "Регион", "регионам")

# --- category trend table ---
cat_trends = calc_trends(df, "категория_товара", start_date, end_date)
CAT_COLORS = {
    "Продукты питания": "#66BB6A",
    "Бытовая химия": "#42A5F5",
    "Товары для дома": "#FFA726",
    "Косметика": "#AB47BC",
    "Напитки": "#26C6DA",
}
trend_table_block(cat_trends, "категория_товара", CAT_COLORS, "Категория", "категориям")

# --- top-3 blocks ---
def render_top_list(rows, label, n=3):
    pos = sorted(
        [(v, c) for v, _, c in rows if c is not None and c > 0],
        key=lambda x: x[1], reverse=True
    )[:n]
    neg = sorted(
        [(v, c) for v, _, c in rows if c is not None and c < 0],
        key=lambda x: x[1]
    )[:n]
    if pos:
        st.markdown(f"**🏆 Топ-{n} {label} по росту:**")
        for i, (v, c) in enumerate(pos, 1):
            st.markdown(
                f'<div style="font-size:0.9rem;padding:2px 0;">'
                f'<span style="color:{GREEN};font-weight:700;">{i}.</span> '
                f'{v} <span style="color:{GREEN};font-weight:600;">+{c:.1f}%</span> 📈'
                f"</div>", unsafe_allow_html=True,
            )
    if neg:
        st.markdown(f"**⚠️ Топ-{n} {label} по падению:**")
        for i, (v, c) in enumerate(neg, 1):
            st.markdown(
                f'<div style="font-size:0.9rem;padding:2px 0;">'
                f'<span style="color:#E53935;font-weight:700;">{i}.</span> '
                f'{v} <span style="color:#E53935;font-weight:600;">{c:.1f}%</span> 📉'
                f"</div>", unsafe_allow_html=True,
            )

st.markdown("#### 🏆 Топ-3 по динамике")
tcol1, tcol2 = st.columns(2)
with tcol1:
    render_top_list(region_trends, "региона")
with tcol2:
    render_top_list(cat_trends, "категории")

st.markdown("<div style='margin-top:40px'></div>", unsafe_allow_html=True)

# --- pie chart ---
st.markdown("#### 🥧 Структура продаж по категориям")
cat_rev = (
    filtered.groupby("категория_товара")["сумма_транзакции"]
    .sum().sort_values(ascending=False).reset_index()
)
cat_rev.columns = ["категория_товара", "сумма_транзакции"]

if len(cat_rev) > 5:
    top5 = cat_rev.head(5).copy()
    other = pd.DataFrame({
        "категория_товара": ["Прочие"],
        "сумма_транзакции": [cat_rev.iloc[5:]["сумма_транзакции"].sum()],
    })
    cat_plot = pd.concat([top5, other], ignore_index=True)
else:
    cat_plot = cat_rev

fig_pie = px.pie(
    cat_plot, names="категория_товара", values="сумма_транзакции",
    color_discrete_sequence=px.colors.qualitative.Pastel,
    hole=0.4, labels={"категория_товара": ""}, height=380,
)
fig_pie.update_traces(
    textposition="outside", textinfo="percent+label",
    hovertemplate="%{label}<br>%{value:,.0f} ₽ (%{percent})<extra></extra>",
)
fig_pie.update_layout(
    margin=dict(l=10, r=10, t=10, b=10),
    paper_bgcolor=WHITE,
    showlegend=True, legend=dict(orientation="h", y=-0.15),
)
st.plotly_chart(fig_pie, use_container_width=True)

st.markdown("---")

# ── 5. INSIGHTS ──────────────────────────────────────────────────────
st.markdown("#### 💡 Аналитические выводы")
insights = []

if not region_rev.empty:
    top_region = region_rev.iloc[-1]
    insights.append(
        f"🏆 <b>{top_region['регион']}</b> — лидер по выручке: "
        f"<b>{fmt_currency(top_region['сумма_транзакции'])}</b>"
    )

if not cat_rev.empty:
    top_cat = cat_rev.iloc[0]
    cat_share = top_cat["сумма_транзакции"] / cat_rev["сумма_транзакции"].sum() * 100
    insights.append(
        f"📦 Категория <b>{top_cat['категория_товара']}</b> занимает "
        f"<b>{cat_share:.1f}%</b> от общей выручки"
    )

# trend over last 3 months
last_3m = end_date - pd.DateOffset(months=3)
trend_data = (
    filtered[filtered["дата_продажи"] >= last_3m]
    .set_index("дата_продажи")
    .resample("ME")["сумма_транзакции"]
    .sum()
)
if len(trend_data) >= 2:
    trend_chg = trend_data.pct_change().iloc[-1] * 100
    trend_dir = "рост" if trend_chg > 0 else "падение"
    insights.append(
        f"📉 За последний месяц — <b>{trend_dir}</b> выручки "
        f"на <b>{abs(trend_chg):.1f}%</b> относительно предыдущего"
    )

if not sel_regions or len(sel_regions) == 1:
    pass
elif len(region_rev) >= 2:
    max_reg = region_rev.iloc[-1]
    min_reg = region_rev.iloc[0]
    ratio = max_reg["сумма_транзакции"] / min_reg["сумма_транзакции"]
    if ratio >= 1.5:
        insights.append(
            f"📊 Разрыв между лидером (<b>{max_reg['регион']}</b>) и "
            f"<b>{min_reg['регион']}</b> составляет <b>{ratio:.1f}x</b>"
        )
    else:
        insights.append(
            f"📊 Все регионы показывают близкие результаты "
            f"(разрыв между лидером и последним — {ratio:.1f}x)"
        )

for ins in insights:
    st.markdown(f'<div class="insight-box">{ins}</div>', unsafe_allow_html=True)

# ── 6. CROSS ANALYSIS ────────────────────────────────────────────────
st.markdown("---")
st.markdown("<div style='margin-top:20px'></div>", unsafe_allow_html=True)
st.markdown("#### 🔍 Перекрёстный анализ: Регион × Категория")
st.caption(
    f"Динамика выручки за период {start_date.strftime('%d.%m.%Y')} — {end_date.strftime('%d.%m.%Y')} "
    f"vs {previous_start.strftime('%d.%m.%Y')} — {(previous_end - pd.Timedelta(days=1)).strftime('%d.%m.%Y')}"
)

cross_data = []
for region in sorted(df["регион"].unique()):
    for cat in sorted(df["категория_товара"].unique()):
        cur = df[
            (df["регион"] == region)
            & (df["категория_товара"] == cat)
            & (df["дата_продажи"] >= start_date)
            & (df["дата_продажи"] <= end_date)
        ]["сумма_транзакции"].sum()
        prev = df[
            (df["регион"] == region)
            & (df["категория_товара"] == cat)
            & (df["дата_продажи"] >= previous_start)
            & (df["дата_продажи"] < start_date)
        ]["сумма_транзакции"].sum()
        chg = ((cur - prev) / prev * 100) if prev > 10 else None
        cross_data.append({"Регион": region, "Категория": cat, "Выручка": cur, "Динамика": chg})

cross_df = pd.DataFrame(cross_data)
pivot_raw = cross_df.pivot(index="Регион", columns="Категория", values="Динамика")

cat_order = sorted(df["категория_товара"].unique())
pivot_raw = pivot_raw[cat_order]

def fmt_cross(val):
    if pd.isna(val):
        return "Н/Д"
    if val > 10:
        return f"📈 +{val:.0f}%"
    if val > 0:
        return f"↗️ +{val:.0f}%"
    if val > -10:
        return f"↘️ {val:.0f}%"
    return f"📉 {val:.0f}%"

def color_cross(val):
    if pd.isna(val):
        return "background-color:#f5f5f5;color:#757575"
    if val > 0:
        intensity = min(val / 30, 1)
        g = int(233 - intensity * 80)
        return f"background-color:rgb({g},{233},{g});color:#1b5e20"
    else:
        intensity = min(abs(val) / 30, 1)
        r = int(255 - intensity * 40)
        return f"background-color:rgb({255},{r},{r});color:#b71c1c"

styled_pivot = pivot_raw.style.map(color_cross, subset=pivot_raw.columns)
styled_pivot = styled_pivot.format(fmt_cross, subset=pivot_raw.columns)

st.dataframe(styled_pivot, use_container_width=True, height=280)

st.markdown("##### ⚠️ Проблемные зоны (падение > 10%)")
problem_zones = cross_df[
    (cross_df["Динамика"] < -10) & (cross_df["Динамика"].notna())
].sort_values("Динамика")
if not problem_zones.empty:
    for _, row in problem_zones.head(5).iterrows():
        st.markdown(
            f'<div style="font-size:0.9rem;padding:2px 0;">'
            f'📍 <b>{row["Регион"]}</b> → <b>{row["Категория"]}</b>: '
            f'<span style="color:#E53935;font-weight:600;">{row["Динамика"]:.1f}%</span></div>',
            unsafe_allow_html=True,
        )
else:
    st.markdown("Нет категорий с падением более 10%")

st.markdown("<div style='margin-top:30px'></div>", unsafe_allow_html=True)
st.markdown("##### 📍 Детализация по региону")
drill_region = st.selectbox(
    "Выберите регион для просмотра динамики по категориям:",
    sorted(df["регион"].unique()), key="drill_region"
)
if drill_region:
    rc = cross_df[cross_df["Регион"] == drill_region].copy()
    rc["Выручка"] = rc["Выручка"].apply(lambda x: f"{x:,.0f} ₽".replace(",", " "))
    rc["Динамика"] = rc["Динамика"].apply(
        lambda x: f"{x:+.1f}%" if x is not None else "Н/Д"
    )
    st.dataframe(rc, use_container_width=True, hide_index=True)

st.markdown("---")

# ── 8. TABLE ─────────────────────────────────────────────────────────
with st.expander("📋 Детализация данных (с поиском и сортировкой)"):
    search = st.text_input("Поиск по таблице", placeholder="Введите текст...")

    display_df = filtered.copy()
    display_df["дата_продажи"] = display_df["дата_продажи"].dt.strftime("%d.%m.%Y")
    display_df["сумма_транзакции"] = display_df["сумма_транзакции"].round(2)

    if search:
        m = display_df.astype(str).apply(
            lambda r: r.str.contains(search, case=False, na=False).any(), axis=1
        )
        display_df = display_df.loc[m]

    st.dataframe(
        display_df, use_container_width=True, height=400,
        column_config={
            "дата_продажи": "Дата продажи",
            "регион": "Регион",
            "категория_товара": "Категория",
            "сумма_транзакции": st.column_config.NumberColumn("Сумма (₽)", format="%.2f ₽"),
        },
        hide_index=True,
    )

# ── 9. EXPORT ────────────────────────────────────────────────────────
st.markdown("---")
exc = st.columns([3, 1])
with exc[1]:
    exp_df = filtered.copy()
    exp_df["дата_продажи"] = exp_df["дата_продажи"].dt.strftime("%d.%m.%Y")
    csv = exp_df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        "📥 Скачать CSV", data=csv, file_name="retailpro_export.csv",
        mime="text/csv", use_container_width=True,
    )

st.markdown(
    f"<div style='text-align:center;color:#999;font-size:0.72rem;padding:1rem 0;'>"
    f"RetailPro © {datetime.now().year} — {datetime.now().strftime('%d.%m.%Y %H:%M')}</div>",
    unsafe_allow_html=True,
)
