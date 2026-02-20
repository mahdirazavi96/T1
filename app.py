# import streamlit as st
# import pandas as pd
# import sqlite3
# import time
# import plotly.express as px

# # دیکشنری نام ماه‌های فارسی
# PERSIAN_MONTHS = {
#     1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر",
#     5: "مرداد", 6: "شهریور", 7: "مهر", 8: "آبان",
#     9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
# }

# # تنظیمات صفحه
# st.set_page_config(
#     page_title="داشبورد تولید و توقفات",
#     layout="wide",
#     page_icon="📊",
#     initial_sidebar_state="auto"
# )

# # CSS برای زیبایی بصری + پشتیبانی کامل فارسی + RTL + ریسپانسیو
# st.markdown("""
# <style>
#     @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700&display=swap');

#     * {
#         font-family: 'Vazirmatn', sans-serif !important;
#         direction: rtl !important;
#         text-align: right !important;
#     }

#     .stApp {
#         background-color: #f8f9fa;
#     }

#     h1, h2, h3, h4, h5, h6 {
#         color: #1a3c6d;
#     }

#     .stSidebar {
#         background-color: #ffffff;
#         border-left: 1px solid #dee2e6;
#         box-shadow: -2px 0 8px rgba(0,0,0,0.08);
#     }

#     .stMetric {
#         background: linear-gradient(135deg, #e6f0ff, #f0f8ff);
#         border-radius: 12px;
#         padding: 16px;
#         box-shadow: 0 4px 12px rgba(0,0,0,0.08);
#         border: 1px solid #d4e4ff;
#     }

#     .stButton > button {
#         background-color: #0d6efd;
#         color: white;
#         border-radius: 8px;
#         padding: 10px 20px;
#         font-weight: 500;
#         transition: all 0.3s;
#     }

#     .stButton > button:hover {
#         background-color: #0b5ed7;
#         transform: translateY(-1px);
#     }

#     .stDownloadButton > button {
#         background-color: #198754 !important;
#     }

#     .stDownloadButton > button:hover {
#         background-color: #157347 !important;
#     }

#     /* ریسپانسیو موبایل */
#     @media (max-width: 768px) {
#         .block-container {
#             padding: 1rem 0.75rem !important;
#         }
#         h1 { font-size: 1.8rem !important; }
#         h2 { font-size: 1.5rem !important; }
#         .stMetric-label { font-size: 0.95rem !important; }
#         .stMetric-value { font-size: 1.4rem !important; }
#     }

#     hr {
#         border-top: 1px solid #dee2e6;
#         margin: 1.5rem 0;
#     }
# </style>
# """, unsafe_allow_html=True)

# # عنوان اصلی
# st.title("📊 داشبورد تولید و توقفات خط تولید")
# st.markdown("**تحلیل روزانه عملکرد ماشین‌ها – داده‌های شیفتی**")

# # ────────────────────────────────────────────────
# # اتصال به دیتابیس
# # ────────────────────────────────────────────────
# @st.cache_resource
# def get_connection():
#     conn = sqlite3.connect('T1.db', timeout=20, check_same_thread=False)
#     conn.execute("PRAGMA journal_mode=WAL;")
#     conn.execute("PRAGMA synchronous=NORMAL;")
#     conn.execute("PRAGMA busy_timeout=15000;")
#     return conn

# def query_db(sql):
#     conn = get_connection()
#     try:
#         return pd.read_sql_query(sql, conn)
#     except Exception as e:
#         st.error(f"خطا در خواندن داده‌ها: {e}")
#         return pd.DataFrame()

# # کوئری اصلی
# base_query = """
# SELECT 
#     سال, ماه, روز,
#     "نوع ماشین", "شماره ماشین",
#     برنامه, توليد, "اختلاف تولید و برنامه", "تولید مازاد",
#     "شماره اپراتور1", "شماره اپراتور2",
#     "تولید اپراتور1", "تولید اپراتور2",
#     "توقفات نت-PM", "توقفات کمبود نیمه ساخته-کمبود بید",
#     "توقفات انرژی-قطع برق", "توقفات انرژی-قطع هوا",
#     "متفرقه"
# FROM T1
# """

# with st.spinner("در حال بارگذاری داده‌ها..."):
#     df = query_db(base_query)

# if df.empty:
#     st.error("داده‌ای یافت نشد. لطفاً فایل دیتابیس را بررسی کنید.")
#     st.stop()

# # تبدیل ستون‌های عددی
# numeric_cols = [
#     'سال', 'ماه', 'روز', 'شماره ماشین', 'برنامه', 'توليد',
#     'اختلاف تولید و برنامه', 'تولید مازاد',
#     'تولید اپراتور1', 'تولید اپراتور2'
# ]

# for col in numeric_cols:
#     if col in df.columns:
#         df[col] = pd.to_numeric(df[col], errors='coerce')

# # ────────────────────────────────────────────────
# # فیلترها
# # ────────────────────────────────────────────────
# with st.sidebar:
#     st.header("فیلترها")
#     st.markdown("---")

#     operator_code = st.text_input("کد اپراتور", placeholder="مثال: 1234")
#     operator_code = operator_code.strip()

#     years = sorted(df['سال'].dropna().unique().astype(int))
#     selected_years = st.multiselect("سال", years, default=[years[-1]] if years else [])

#     if selected_years:
#         avail_months = sorted(df[df['سال'].isin(selected_years)]['ماه'].dropna().unique().astype(int))
#     else:
#         avail_months = sorted(df['ماه'].dropna().unique().astype(int))

#     month_options = [f"{m} – {PERSIAN_MONTHS.get(m, 'نامشخص')}" for m in avail_months]
#     selected_month_labels = st.multiselect("ماه", month_options, default=month_options)

#     selected_months = [int(lbl.split(" – ")[0]) for lbl in selected_month_labels if " – " in lbl]

#     machines = sorted(df["نوع ماشین"].dropna().unique())
#     selected_machines = st.multiselect("نوع ماشین", machines, default=machines)

#     machine_numbers = ["همه"] + sorted(df["شماره ماشین"].dropna().unique().astype(str).tolist())
#     selected_machine_num = st.selectbox("شماره ماشین", machine_numbers)

# # اعمال فیلترها
# df_filtered = df.copy()

# if selected_years:
#     df_filtered = df_filtered[df_filtered['سال'].isin(selected_years)]

# if selected_months:
#     df_filtered = df_filtered[df_filtered['ماه'].isin(selected_months)]

# if selected_machines:
#     df_filtered = df_filtered[df_filtered["نوع ماشین"].isin(selected_machines)]

# if selected_machine_num != "همه":
#     try:
#         df_filtered = df_filtered[df_filtered["شماره ماشین"] == int(selected_machine_num)]
#     except:
#         pass

# # ────────────────────────────────────────────────
# # بخش ویژه اپراتور (اگر کد وارد شده باشد)
# # ────────────────────────────────────────────────
# if operator_code:
#     mask = (
#         df_filtered["شماره اپراتور1"].astype(str).str.contains(operator_code, case=False, na=False) |
#         df_filtered["شماره اپراتور2"].astype(str).str.contains(operator_code, case=False, na=False)
#     )

#     df_op = df_filtered[mask].copy()

#     if not df_op.empty:
#         df_op['تولید_این_اپراتور'] = 0.0

#         mask1 = df_op["شماره اپراتور1"].astype(str).str.contains(operator_code, case=False, na=False)
#         df_op.loc[mask1, 'تولید_این_اپراتور'] += df_op.loc[mask1, 'تولید اپراتور1'].fillna(0)

#         mask2 = df_op["شماره اپراتور2"].astype(str).str.contains(operator_code, case=False, na=False)
#         df_op.loc[mask2, 'تولید_این_اپراتور'] += df_op.loc[mask2, 'تولید اپراتور2'].fillna(0)

#         monthly_op = df_op.groupby(['سال', 'ماه'], as_index=False)['تولید_این_اپراتور'].sum()
#         monthly_op['ماه_فارسی'] = monthly_op['ماه'].map(PERSIAN_MONTHS)
#         monthly_op['تاریخ'] = monthly_op['سال'].astype(str) + " – " + monthly_op['ماه_فارسی']
#         monthly_op = monthly_op.sort_values(['سال', 'ماه'])

#         total_op = monthly_op['تولید_این_اپراتور'].sum()

#         st.success(f"**اپراتور {operator_code}** در دوره انتخاب‌شده یافت شد.")
#         st.metric("جمع کل تولید این اپراتور", f"{total_op:,.0f}")

#         st.subheader(f"تولید ماهانه اپراتور {operator_code}")
#         st.dataframe(monthly_op[['سال', 'ماه_فارسی', 'تولید_این_اپراتور']])

#         fig_op = px.line(
#             monthly_op,
#             x='تاریخ',
#             y='تولید_این_اپراتور',
#             title=f"روند تولید ماهانه – اپراتور {operator_code}",
#             markers=True,
#             color_discrete_sequence=["#6f42c1"]
#         )
#         st.plotly_chart(fig_op, use_container_width=True)

#     else:
#         st.warning(f"اپراتور با کد **{operator_code}** در دوره انتخاب‌شده یافت نشد.")

# # ────────────────────────────────────────────────
# # خلاصه کلی
# # ────────────────────────────────────────────────
# st.subheader("خلاصه عملکرد کلی")

# cols = st.columns(5)
# cols[0].metric("کل تولید", f"{df_filtered['توليد'].sum():,.0f}" if 'توليد' in df_filtered else "—")
# cols[1].metric("کل برنامه", f"{df_filtered['برنامه'].sum():,.0f}" if 'برنامه' in df_filtered else "—")
# cols[2].metric("میانگین اختلاف", f"{df_filtered['اختلاف تولید و برنامه'].mean():.1f}" if 'اختلاف تولید و برنامه' in df_filtered else "—")
# cols[3].metric("تعداد رکورد", len(df_filtered))
# cols[4].metric("آخرین به‌روزرسانی", pd.Timestamp.now().strftime("%Y/%m/%d – %H:%M"))

# st.markdown("---")

# # ────────────────────────────────────────────────
# # چارت اصلی
# # ────────────────────────────────────────────────
# st.subheader("روند تولید و برنامه ماهانه")

# if not df_filtered.empty:
#     monthly = df_filtered.groupby(['سال', 'ماه'], as_index=False).agg({
#         'توليد': 'sum',
#         'برنامه': 'sum'
#     })

#     monthly['تاریخ'] = monthly['سال'].astype(str) + " – " + monthly['ماه'].map(PERSIAN_MONTHS)

#     fig = px.line(
#         monthly,
#         x='تاریخ',
#         y=['توليد', 'برنامه'],
#         title="مقایسه تولید واقعی و برنامه‌ریزی‌شده",
#         markers=True,
#         color_discrete_sequence=["#198754", "#dc3545"]
#     )
#     fig.update_layout(
#         xaxis_title="دوره زمانی",
#         yaxis_title="مقدار (عدد)",
#         legend_title="نوع داده",
#         hovermode="x unified"
#     )
#     st.plotly_chart(fig, use_container_width=True)

# # ────────────────────────────────────────────────
# # جدول + دانلود
# # ────────────────────────────────────────────────
# st.subheader("داده‌های خام (آخرین ۲۰۰ رکورد)")

# st.dataframe(
#     df_filtered.sort_values(['سال','ماه','روز'], ascending=False).head(200),
#     use_container_width=True,
#     hide_index=True
# )

# if not df_filtered.empty:
#     csv = df_filtered.to_csv(index=False, encoding='utf-8-sig')
#     st.download_button(
#         label="دانلود کل داده‌های فیلتر شده (CSV)",
#         data=csv,
#         file_name=f"داده_تولید_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv",
#         mime="text/csv",
#         use_container_width=True
#     )

# st.markdown("---")
# st.caption("در صورت بروز مشکل قفل دیتابیس، تمام برنامه‌هایی که ممکن است فایل را باز کرده باشند ببندید و صفحه را رفرش کنید.")

# ----------------------------------------


# import streamlit as st
# import pandas as pd
# import numpy as np
# import sqlite3

# st.set_page_config(page_title="Skill Evaluation", layout="wide")

# # =========================
# # Load Data From SQLite
# # =========================

# @st.cache_data
# def load_data():
#     conn = sqlite3.connect("T1.db")
#     df = pd.read_sql("SELECT * FROM T1", conn)
#     conn.close()
#     return df

# df = load_data()

# # =========================
# # Convert توقفات to numeric
# # =========================

# stop_columns = [
#     col for col in df.columns
#     if "توقفات" in col
# ]

# for col in stop_columns:
#     df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# # ساخت ستون جمع توقفات
# df["جمع توقفات"] = df[stop_columns].sum(axis=1)

# # =========================
# # Sidebar Filters
# # =========================

# st.sidebar.header("فیلترها")

# operator = st.sidebar.selectbox(
#     "اپراتور",
#     sorted(df["شماره اپراتور1"].dropna().unique())
# )

# year = st.sidebar.selectbox(
#     "سال",
#     sorted(df["سال"].unique())
# )

# month = st.sidebar.selectbox(
#     "ماه",
#     sorted(df["ماه"].unique())
# )

# # =========================
# # Filter Data
# # =========================

# filtered = df[
#     (df["شماره اپراتور1"] == operator) &
#     (df["سال"] == year) &
#     (df["ماه"] == month)
# ].copy()

# if filtered.empty:
#     st.warning("داده‌ای یافت نشد")
#     st.stop()

# # =========================
# # Productivity Score
# # =========================

# filtered["ظرفیت تعدیل شده"] = (
#     (420 - filtered["جمع توقفات"]) /
#     filtered["زمان ساخت"]
# )

# filtered["بهره‌وری"] = (
#     filtered["تولید اپراتور1"] /
#     filtered["ظرفیت تعدیل شده"]
# ) * 100

# productivity_score = filtered["بهره‌وری"].mean()

# # =========================
# # Stability Score
# # =========================

# daily_output = (
#     filtered.groupby("روز")["تولید اپراتور1"]
#     .sum()
# )

# mean_output = daily_output.mean()
# std_output = daily_output.std()

# if mean_output == 0:
#     stability_score = 0
# else:
#     stability_score = max(0, 100 * (1 - (std_output / mean_output)))

# # =========================
# # Machine Difficulty
# # =========================

# machine_factor_map = {
#     "TBM-A": 1.0,
#     "TBM-B": 1.1,
#     "TBM-C": 0.9
# }

# filtered["ضریب ماشین"] = filtered["نوع ماشین"].map(
#     machine_factor_map
# ).fillna(1)

# machine_score = filtered["ضریب ماشین"].mean() * 100

# # =========================
# # Final Skill Score
# # =========================

# skill_score = (
#     0.5 * productivity_score +
#     0.3 * stability_score +
#     0.2 * machine_score
# )

# skill_score = round(skill_score, 2)

# # =========================
# # Level Classification
# # =========================

# if skill_score >= 85:
#     level = "Gold 🟢"
# elif skill_score >= 70:
#     level = "Silver 🟡"
# else:
#     level = "Bronze 🔴"

# # =========================
# # UI
# # =========================

# st.title("سیستم ارزیابی مهارت اپراتورها")

# col1, col2, col3, col4 = st.columns(4)

# col1.metric("بهره‌وری", round(productivity_score, 2))
# col2.metric("ثبات عملکرد", round(stability_score, 2))
# col3.metric("ضریب ماشین", round(machine_score, 2))
# col4.metric("امتیاز نهایی", skill_score)

# st.subheader(f"سطح عملکرد: {level}")

# st.dataframe(filtered[[
#     "سال","ماه","روز","گروه کاری",
#     "شماره اپراتور1",
#     "تولید اپراتور1",
#     "زمان ساخت",
#     "جمع توقفات",
#     "بهره‌وری"
# ]])

# ----------------------------------------------------------------

# import streamlit as st
# import pandas as pd
# import sqlite3
# import plotly.express as px
# import plotly.graph_objects as go

# # دیکشنری ماه‌های فارسی
# PERSIAN_MONTHS = {
#     1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر",
#     5: "مرداد", 6: "شهریور", 7: "مهر", 8: "آبان",
#     9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
# }

# # تنظیمات صفحه
# st.set_page_config(
#     page_title="داشبورد ارزیابی عملکرد پرسنل",
#     layout="wide",
#     page_icon="🏭",
#     initial_sidebar_state="auto"
# )

# # CSS برای زیبایی، فارسی، RTL و ریسپانسیو
# st.markdown("""
# <style>
#     @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700&display=swap');

#     * {
#         font-family: 'Vazirmatn', sans-serif !important;
#         direction: rtl !important;
#         text-align: right !important;
#     }

#     .stApp {
#         background-color: #f8f9fa;
#     }

#     h1, h2, h3 {
#         color: #1a3c6d;
#         font-weight: 600;
#     }

#     .stMetric {
#         background: linear-gradient(135deg, #e9f5ff, #f0f8ff);
#         border-radius: 12px;
#         padding: 1.2rem;
#         box-shadow: 0 4px 12px rgba(0,0,0,0.08);
#         border: 1px solid #cce4ff;
#     }

#     .stButton > button {
#         background-color: #0d6efd;
#         color: white;
#         border: none;
#         border-radius: 8px;
#         padding: 0.6rem 1.2rem;
#     }

#     .stDownloadButton > button {
#         background-color: #198754 !important;
#     }

#     @media (max-width: 768px) {
#         .block-container {padding: 1rem 0.5rem !important;}
#         h1 {font-size: 1.7rem !important;}
#         .stMetric-label {font-size: 0.95rem !important;}
#         .stMetric-value {font-size: 1.35rem !important;}
#         .stButton > button {width: 100% !important;}
#     }

#     .stPlotlyChart {
#         width: 100% !important;
#         height: auto !important;
#     }
# </style>
# """, unsafe_allow_html=True)

# st.title("🏭 داشبورد ارزیابی عملکرد پرسنل خط تولید")

# # اتصال به دیتابیس
# conn = sqlite3.connect('T1.db')  # مسیر فایل دیتابیس خودت رو اینجا بگذار

# # لود داده‌ها با ستون‌های لازم
# query = """
# SELECT 
#     سال, ماه, روز,
#     "گروه کاری",
#     "شماره اپراتور1", "شماره اپراتور2",
#     "تولید اپراتور1", "تولید اپراتور2",
#     برنامه, توليد, "اختلاف تولید و برنامه",
#     "زمان ساخت",
#     ظرفیت,
#     "توقفات نت-PM", "توقفات کمبود نیمه ساخته-کمبود بید",
#     "توقفات کمبود نیمه ساخته-کمبود اینر", "توقفات کمبود نیمه ساخته-کمبود لایه",
#     "توقفات کمبود نیمه ساخته-کمبود سایدوال", "توقفات تولیدی-تنظیمات ماشین",
#     "توقفات تولیدی-تعویض بلادر", "توقفات انرژی-قطع برق", "توقفات انرژی-قطع هوا",
#     "متفرقه"
# FROM T1
# """

# df = pd.read_sql_query(query, conn)
# conn.close()

# # تبدیل ستون‌های عددی
# numeric_cols = [
#     'سال', 'ماه', 'روز',
#     'شماره اپراتور1', 'تولید اپراتور1',
#     'شماره اپراتور2', 'تولید اپراتور2',
#     'برنامه', 'توليد', 'اختلاف تولید و برنامه',
#     'زمان ساخت', 'ظرفیت'
# ] + [col for col in df.columns if col.startswith('توقفات ') or col == 'متفرقه']

# for col in numeric_cols:
#     df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# # مجموع توقفات
# stop_cols = [col for col in df.columns if col.startswith('توقفات ') or col == 'متفرقه']
# df['مجموع توقفات'] = df[stop_cols].sum(axis=1)

# # لیست یکتای شماره‌های پرسنل (فقط اعداد معتبر)
# op1 = pd.to_numeric(df['شماره اپراتور1'], errors='coerce').dropna().astype(int)
# op2 = pd.to_numeric(df['شماره اپراتور2'], errors='coerce').dropna().astype(int)
# all_operators = pd.concat([op1, op2]).unique()
# all_operators.sort()

# # ────────────────────────────────────────────────
# # فیلترها
# # ────────────────────────────────────────────────
# with st.sidebar:
#     st.header("فیلترها")

#     operator_selected = st.selectbox(
#         "انتخاب شماره پرسنل",
#         options=["انتخاب کنید"] + all_operators.tolist(),
#         format_func=lambda x: str(int(x)) if x != "انتخاب کنید" else x
#     )

#     years = ["همه"] + sorted(df['سال'].unique().astype(int).tolist())
#     selected_year = st.selectbox("سال", years)

#     months_list = ["همه"] + list(PERSIAN_MONTHS.values())
#     selected_month_names = st.multiselect("ماه (می‌توانید چند ماه انتخاب کنید)", months_list, default=["همه"])

# # اعمال فیلتر سال و ماه
# df_f = df.copy()
# if selected_year != "همه":
#     df_f = df_f[df_f['سال'] == selected_year]

# if "همه" not in selected_month_names:
#     month_nums = [k for k, v in PERSIAN_MONTHS.items() if v in selected_month_names]
#     df_f = df_f[df_f['ماه'].isin(month_nums)]

# # ────────────────────────────────────────────────
# # بخش ۱: اطلاعات کلی
# # ────────────────────────────────────────────────
# st.header("📈 اطلاعات کلی تولید و برنامه")

# c1, c2 = st.columns(2)
# c1.metric("کل تولید", f"{int(df_f['توليد'].sum())}")
# c2.metric("کل برنامه", f"{int(df_f['برنامه'].sum())}")

# fig_general = px.line(
#     df_f.groupby(['سال', 'ماه']).agg({'توليد': 'sum', 'برنامه': 'sum'}).reset_index(),
#     x='ماه', y=['توليد', 'برنامه'], color='سال',
#     title="روند تولید و برنامه ماهانه"
# )
# st.plotly_chart(fig_general, use_container_width=True)

# # ────────────────────────────────────────────────
# # بخش ۲: جزئیات پرسنل
# # ────────────────────────────────────────────────
# st.header("👤 جزئیات عملکرد پرسنل")

# if operator_selected != "انتخاب کنید":
#     operator_number = int(operator_selected)

#     mask1 = df_f['شماره اپراتور1'] == operator_number
#     mask2 = df_f['شماره اپراتور2'] == operator_number
#     df_person = df_f[mask1 | mask2].copy()

#     if df_person.empty:
#         st.warning(f"هیچ رکوردی برای پرسنل {operator_number} در دوره انتخاب‌شده یافت نشد.")
#     else:
#         # تولید این پرسنل
#         df_person['تولید پرسنل'] = 0
#         df_person.loc[mask1, 'تولید پرسنل'] = df_person.loc[mask1, 'تولید اپراتور1']
#         df_person.loc[mask2, 'تولید پرسنل'] = df_person.loc[mask2, 'تولید اپراتور2']

#         # برای جلوگیری از خطا در گروه‌بندی
#         df_person['گروه کاری'] = df_person['گروه کاری'].fillna('نامشخص')

#         # محاسبه تعداد روزهای کاری منحصربه‌فرد (روز + گروه کاری)
#         df_person['روز_گروهی'] = df_person['روز'].astype(str) + '_' + df_person['گروه کاری'].astype(str)
#         unique_days_count = len(df_person['روز_گروهی'].unique())

#         # محاسبه راندمان بر اساس فرمول اکسل (با ظرفیت به جای برنامه)
#         numerator = df_person['تولید پرسنل'] / (420 - df_person['مجموع توقفات'])
#         denominator = df_person['ظرفیت'] * unique_days_count
#         df_person['راندمان'] = (numerator / denominator.replace(0, 1)) * 100  # جلوگیری از تقسیم بر صفر

#         # جمع ماهانه
#         monthly_person = df_person.groupby(['سال', 'ماه']).agg({
#             'تولید پرسنل': 'sum',
#             'ظرفیت': 'sum',
#             'راندمان': 'mean'
#         }).reset_index()

#         monthly_person['ماه_فارسی'] = monthly_person['ماه'].map(PERSIAN_MONTHS)
#         monthly_person['تاریخ'] = monthly_person['سال'].astype(str) + " – " + monthly_person['ماه_فارسی']

#         st.subheader(f"عملکرد پرسنل {operator_number}")

#         fig_person = px.line(
#             monthly_person,
#             x='تاریخ',
#             y=['تولید پرسنل', 'ظرفیت'],
#             title=f"روند تولید و ظرفیت ماهانه – پرسنل {operator_number}",
#             markers=True,
#             color_discrete_sequence=["#198754", "#dc3545"]
#         )

#         fig_person.add_trace(
#             go.Scatter(
#                 x=monthly_person['تاریخ'],
#                 y=monthly_person['راندمان'],
#                 name="راندمان (%)",
#                 mode="lines",
#                 line=dict(dash="dot", color="#6f42c1", width=3),
#                 yaxis="y2"
#             )
#         )

#         fig_person.update_layout(
#             yaxis_title="تولید / ظرفیت",
#             yaxis2=dict(
#                 title="راندمان (%)",
#                 overlaying="y",
#                 side="right",
#                 range=[0, max(150, monthly_person['راندمان'].max() * 1.1 or 150)]
#             ),
#             legend_title="داده‌ها",
#             hovermode="x unified"
#         )

#         st.plotly_chart(fig_person, use_container_width=True)

#         st.dataframe(
#             monthly_person[['سال', 'ماه_فارسی', 'تولید پرسنل', 'ظرفیت', 'راندمان']].style.format({
#                 'تولید پرسنل': '{:,.0f}',
#                 'ظرفیت': '{:,.0f}',
#                 'راندمان': '{:.2f}%'
#             }),
#             use_container_width=True
#         )
# else:
#     st.info("لطفاً یک شماره پرسنل از لیست انتخاب کنید.")

# # ────────────────────────────────────────────────
# # بخش ۳: برترین و ضعیف‌ترین‌ها
# # ────────────────────────────────────────────────
# st.header("🏆 ۵ پرسنل برتر و ۵ ضعیف‌تر")

# df_eff = df_f.copy()
# df_eff['روز_گروهی'] = df_eff['روز'].astype(str) + '_' + df_eff['گروه کاری'].fillna('نامشخص').astype(str)
# unique_days = len(df_eff['روز_گروهی'].unique())

# df_eff['راندمان'] = (
#     (df_eff['تولید اپراتور1'] / (420 - df_eff['مجموع توقفات'])) /
#     (df_eff['ظرفیت'] * unique_days) * 100
# )

# # حذف مقادیر نامعتبر (NaN یا 0)
# df_eff = df_eff[df_eff['راندمان'].notna() & (df_eff['راندمان'] > 0)]

# # برترین و ضعیف‌ترین
# top5 = df_eff.nlargest(5, 'راندمان')[['شماره اپراتور1', 'راندمان']].rename(columns={'شماره اپراتور1': 'شماره پرسنل', 'راندمان': 'راندمان (%)'}).astype({'شماره پرسنل': int})
# bottom5 = df_eff.nsmallest(5, 'راندمان')[['شماره اپراتور1', 'راندمان']].rename(columns={'شماره اپراتور1': 'شماره پرسنل', 'راندمان': 'راندمان (%)'}).astype({'شماره پرسنل': int})

# col_top, col_bottom = st.columns(2)
# with col_top:
#     st.subheader("۵ نفر برتر")
#     st.dataframe(top5.style.format({'راندمان (%)': '{:.2f}'}), use_container_width=True)

# with col_bottom:
#     st.subheader("۵ نفر ضعیف‌تر")
#     st.dataframe(bottom5.style.format({'راندمان (%)': '{:.2f}'}), use_container_width=True)

# st.caption("در صورت بروز مشکل، برنامه‌های دیگر را ببندید و صفحه را رفرش کنید.")

# --------------------------------------------------------




# import streamlit as st
# import pandas as pd
# import sqlite3
# import plotly.express as px
# import plotly.graph_objects as go
# from datetime import datetime

# # ────────────────────────────────────────────────
# # دیکشنری ماه‌های فارسی
# # ────────────────────────────────────────────────
# PERSIAN_MONTHS = {
#     1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر",
#     5: "مرداد", 6: "شهریور", 7: "مهر", 8: "آبان",
#     9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
# }

# # ────────────────────────────────────────────────
# # تنظیمات صفحه و استایل
# # ────────────────────────────────────────────────
# st.set_page_config(
#     page_title="داشبورد ارزیابی عملکرد پرسنل",
#     layout="wide",
#     page_icon="🏭",
#     initial_sidebar_state="expanded"
# )

# st.markdown("""
# <style>
#     @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700&display=swap');

#     * {
#         font-family: 'Vazirmatn', sans-serif !important;
#         direction: rtl !important;
#         text-align: right !important;
#     }

#     .stApp {
#         background: linear-gradient(135deg, #f8f9fa 0%, #e9f5ff 100%);
#     }

#     h1, h2, h3, h4 {
#         color: #1a3c6d;
#         font-weight: 700;
#         margin-bottom: 1rem;
#     }

#     .stMetric {
#         background: linear-gradient(135deg, #ffffff, #f0f8ff);
#         border-radius: 16px;
#         padding: 1.5rem;
#         box-shadow: 0 6px 20px rgba(26, 60, 109, 0.12);
#         border: 1px solid #cce4ff;
#         transition: transform 0.2s;
#     }
    
#     .stMetric:hover {
#         transform: translateY(-3px);
#     }

#     .stButton > button {
#         background: linear-gradient(135deg, #0d6efd, #0b5ed7);
#         color: white;
#         border: none;
#         border-radius: 10px;
#         padding: 0.7rem 1.5rem;
#         font-weight: 500;
#         transition: all 0.2s;
#     }
    
#     .stButton > button:hover {
#         box-shadow: 0 4px 12px rgba(13, 110, 253, 0.4);
#         transform: translateY(-2px);
#     }

#     .stDownloadButton > button {
#         background: linear-gradient(135deg, #198754, #157347) !important;
#     }

#     .card {
#         background: white;
#         border-radius: 16px;
#         padding: 1.5rem;
#         box-shadow: 0 4px 16px rgba(0,0,0,0.08);
#         margin-bottom: 1rem;
#     }

#     @media (max-width: 768px) {
#         .block-container {padding: 1rem 0.5rem !important;}
#         h1 {font-size: 1.6rem !important;}
#         .stMetric-label {font-size: 0.9rem !important;}
#         .stMetric-value {font-size: 1.4rem !important;}
#         .stButton > button {width: 100% !important;}
#     }

#     .stPlotlyChart {
#         width: 100% !important;
#         height: auto !important;
#         border-radius: 12px;
#         overflow: hidden;
#     }
    
#     /* Custom scrollbar */
#     ::-webkit-scrollbar {
#         width: 8px;
#         height: 8px;
#     }
#     ::-webkit-scrollbar-track {
#         background: #f1f1f1;
#         border-radius: 4px;
#     }
#     ::-webkit-scrollbar-thumb {
#         background: #0d6efd;
#         border-radius: 4px;
#     }
# </style>
# """, unsafe_allow_html=True)

# # ────────────────────────────────────────────────
# # توابع کمکی
# # ────────────────────────────────────────────────
# def load_data(db_path='T1.db'):
#     """لود داده‌ها از دیتابیس با مدیریت خطا"""
#     try:
#         conn = sqlite3.connect(db_path)
        
#         # فقط ستون‌های مورد نیاز برای کاهش حجم کوئری
#         query = """
#         SELECT 
#             سال, ماه, روز,
#             "گروه کاری",
#             "شماره اپراتور1", "شماره اپراتور2",
#             "تولید اپراتور1", "تولید اپراتور2",
#             توليد, "اختلاف تولید و برنامه",
#             "زمان ساخت", ظرفیت,
#             "توقفات نت-PM", "توقفات کمبود نیمه ساخته-کمبود بید",
#             "توقفات کمبود نیمه ساخته-کمبود اینر", "توقفات کمبود نیمه ساخته-کمبود لایه",
#             "توقفات کمبود نیمه ساخته-کمبود سایدوال", "توقفات تولیدی-تنظیمات ماشین",
#             "توقفات تولیدی-تعویض بلادر", "توقفات انرژی-قطع برق", "توقفات انرژی-قطع هوا",
#             "متفرقه"
#         FROM T1
#         WHERE سال IS NOT NULL AND ماه IS NOT NULL
#         """
        
#         df = pd.read_sql_query(query, conn)
#         conn.close()
#         return df
#     except Exception as e:
#         st.error(f"❌ خطا در اتصال به دیتابیس: {str(e)}")
#         return pd.DataFrame()

# def convert_to_numeric(df, columns):
#     """تبدیل ایمن ستون‌ها به عددی"""
#     for col in columns:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
#     return df

# def calculate_efficiency(df, production_col, capacity_col, downtime_col, unique_days):
#     """محاسبه راندمان بر اساس ظرفیت"""
#     # جلوگیری از تقسیم بر صفر
#     available_time = (420 - df[downtime_col]).clip(lower=1)
#     capacity_total = df[capacity_col] * unique_days
#     capacity_total = capacity_total.replace(0, 1)  # جلوگیری از خطای تقسیم
    
#     efficiency = (df[production_col] / available_time) / capacity_total * 100
#     return efficiency.clip(0, 200)  # محدود کردن راندمان به بازه منطقی

# # ────────────────────────────────────────────────
# # بارگذاری و پردازش داده‌ها
# # ────────────────────────────────────────────────
# st.title("🏭 داشبورد ارزیابی عملکرد پرسنل خط تولید")

# with st.spinner('در حال بارگذاری داده‌ها...'):
#     df = load_data()

# if df.empty:
#     st.warning("⚠️ هیچ داده‌ای برای نمایش یافت نشد. لطفاً دیتابیس را بررسی کنید.")
#     st.stop()

# # تبدیل ستون‌های عددی
# numeric_cols = [
#     'سال', 'ماه', 'روز', 'ظرفیت', 'توليد',
#     'شماره اپراتور1', 'تولید اپراتور1',
#     'شماره اپراتور2', 'تولید اپراتور2',
#     'زمان ساخت', 'اختلاف تولید و برنامه'
# ]

# # شناسایی خودکار ستون‌های توقفات
# stop_cols = [col for col in df.columns if col.startswith('توقفات ') or col == 'متفرقه']
# numeric_cols.extend(stop_cols)

# df = convert_to_numeric(df, numeric_cols)

# # محاسبه مجموع توقفات
# df['مجموع توقفات'] = df[stop_cols].sum(axis=1)

# # استخراج لیست پرسنل معتبر
# def get_valid_operators(df):
#     ops = []
#     for col in ['شماره اپراتور1', 'شماره اپراتور2']:
#         if col in df.columns:
#             valid = pd.to_numeric(df[col], errors='coerce').dropna()
#             valid = valid[(valid > 0) & (valid < 10000)]  # فیلتر مقادیر غیرمنطقی
#             ops.extend(valid.astype(int).unique())
#     return sorted(set(ops))

# all_operators = get_valid_operators(df)

# # ────────────────────────────────────────────────
# # سایدبار: فیلترها
# # ────────────────────────────────────────────────
# with st.sidebar:
#     st.header("🔍 فیلترهای پیشرفته")
    
#     # انتخاب پرسنل
#     operator_selected = st.selectbox(
#         "👤 شماره پرسنل",
#         options=["همه پرسنل"] + all_operators,
#         format_func=lambda x: f"🔹 {x}" if isinstance(x, int) else x
#     )
    
#     # فیلتر سال
#     available_years = sorted(df['سال'].dropna().astype(int).unique())
#     year_options = ["همه سال‌ها"] + available_years
#     selected_year = st.selectbox("📅 سال", year_options)
    
#     # فیلتر ماه با امکان انتخاب چندگانه
#     month_options = ["همه ماه‌ها"] + list(PERSIAN_MONTHS.values())
#     selected_months = st.multiselect(
#         "🗓️ ماه‌ها", 
#         month_options, 
#         default=["همه ماه‌ها"],
#         help="با نگه داشتن Ctrl می‌توانید چند ماه انتخاب کنید"
#     )
    
#     st.divider()
    
#     # دکمه‌های کمکی
#     if st.button("🔄 بازنشانی فیلترها", use_container_width=True):
#         st.rerun()
    
#     # نمایش آمار سریع
#     st.subheader("📊 آمار دوره")
#     st.metric("تعداد رکوردها", f"{len(df):,}")
#     st.metric("تعداد پرسنل", f"{len(all_operators)}")

# # ────────────────────────────────────────────────
# # اعمال فیلترها روی داده‌ها
# # ────────────────────────────────────────────────
# df_filtered = df.copy()

# if selected_year != "همه سال‌ها":
#     df_filtered = df_filtered[df_filtered['سال'] == selected_year]

# if "همه ماه‌ها" not in selected_months:
#     month_numbers = [k for k, v in PERSIAN_MONTHS.items() if v in selected_months]
#     df_filtered = df_filtered[df_filtered['ماه'].isin(month_numbers)]

# if operator_selected != "همه پرسنل" and isinstance(operator_selected, int):
#     mask = (df_filtered['شماره اپراتور1'] == operator_selected) | \
#            (df_filtered['شماره اپراتور2'] == operator_selected)
#     df_filtered = df_filtered[mask]

# # ────────────────────────────────────────────────
# # بخش ۱: کارت‌های اطلاعات کلی (بر اساس ظرفیت)
# # ────────────────────────────────────────────────
# st.header("📈 شاخص‌های کلیدی عملکرد")

# col1, col2, col3, col4 = st.columns(4)

# with col1:
#     total_production = df_filtered['توليد'].sum()
#     st.metric("✅ کل تولید", f"{total_production:,.0f}", delta=f"{df_filtered['توليد'].mean():.0f} میانگین روزانه")

# with col2:
#     total_capacity = df_filtered['ظرفیت'].sum()
#     utilization = (total_production / total_capacity * 100) if total_capacity > 0 else 0
#     st.metric("🎯 کل ظرفیت", f"{total_capacity:,.0f}", delta=f"{utilization:.1f}% نرخ بهره‌وری")

# with col3:
#     total_downtime = df_filtered['مجموع توقفات'].sum()
#     st.metric("⚠️ مجموع توقفات", f"{total_downtime:,.0f} دقیقه", delta=f"{total_downtime/60:.1f} ساعت")

# with col4:
#     avg_efficiency = df_filtered.apply(
#         lambda row: (row['توليد'] / max(1, 420 - row['مجموع توقفات'])) / max(1, row['ظرفیت']) * 100 
#         if row['ظرفیت'] > 0 else 0, axis=1
#     ).mean()
#     st.metric("📊 راندمان متوسط", f"{avg_efficiency:.1f}%", delta="بر اساس ظرفیت")

# # ────────────────────────────────────────────────
# # بخش ۲: نمودار روند تولید و ظرفیت
# # ────────────────────────────────────────────────
# st.subheader("📊 روند ماهانه تولید در مقایسه با ظرفیت")

# monthly_data = df_filtered.groupby(['سال', 'ماه']).agg({
#     'توليد': 'sum',
#     'ظرفیت': 'sum',
#     'مجموع توقفات': 'sum'
# }).reset_index()

# monthly_data['ماه_نام'] = monthly_data['ماه'].map(PERSIAN_MONTHS)
# monthly_data['دوره'] = monthly_data['سال'].astype(str) + ' - ' + monthly_data['ماه_نام']

# fig_trend = go.Figure()

# fig_trend.add_trace(go.Bar(
#     x=monthly_data['دوره'],
#     y=monthly_data['توليد'],
#     name='📦 تولید واقعی',
#     marker_color='#198754',
#     opacity=0.9
# ))

# fig_trend.add_trace(go.Scatter(
#     x=monthly_data['دوره'],
#     y=monthly_data['ظرفیت'],
#     name='🎯 ظرفیت برنامه‌ریزی شده',
#     mode='lines+markers',
#     line=dict(color='#0d6efd', width=3),
#     marker=dict(size=8)
# ))

# fig_trend.update_layout(
#     title=dict(text='مقایسه تولید ماهانه با ظرفیت اسمی', font=dict(size=16)),
#     xaxis_title='دوره زمانی',
#     yaxis_title='مقدار (واحد)',
#     hovermode='x unified',
#     legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
#     template='plotly_white',
#     height=400
# )

# st.plotly_chart(fig_trend, use_container_width=True)

# # ────────────────────────────────────────────────
# # بخش ۲: جزئیات عملکرد پرسنل (اصلاح‌شده)
# # ────────────────────────────────────────────────
# st.header("👤 جزئیات عملکرد پرسنل")

# if operator_selected != "همه پرسنل" and isinstance(operator_selected, (int, str)):
#     # تبدیل ایمن شماره پرسنل به عدد
#     try:
#         operator_number = int(operator_selected)
#     except (ValueError, TypeError):
#         st.error(f"❌ شماره پرسنل نامعتبر: {operator_selected}")
#         st.stop()
    
#     # 🔧 فیلتر هوشمند: تبدیل هر دو ستون به عدد برای مقایسه ایمن
#     def safe_numeric(series):
#         """تبدیل ایمن سری به عدد - مدیریت TEXT و INTEGER"""
#         return pd.to_numeric(series.astype(str).str.strip(), errors='coerce')
    
#     # ایجاد ماسک با تبدیل هر دو ستون به عدد
#     mask1 = safe_numeric(df_filtered['شماره اپراتور1']) == operator_number
#     mask2 = safe_numeric(df_filtered['شماره اپراتور2']) == operator_number
#     df_person = df_filtered[mask1 | mask2].copy()
    
#     # 🐛 دیباگ: نمایش تعداد رکوردهای پیدا شده (فقط در حالت توسعه)
#     # st.write(f"🔍 تعداد رکوردهای یافت‌شده: {len(df_person)}")
    
#     if df_person.empty:
#         st.warning(f"⚠️ هیچ رکوردی برای پرسنل **{operator_number}** در دوره انتخاب‌شده یافت نشد.")
        
#         # 💡 پیشنهاد هوشمند به کاربر
#         with st.expander("🔍 راهنمای عیب‌یابی"):
#             st.markdown(f"""
#             - ✅ شماره `{operator_number}` در دیتابیس وجود دارد: `{operator_number in all_operators}`
#             - 📅 فیلترهای فعال: سال={selected_year}, ماه‌ها={selected_months}
#             - 🔢 نوع داده ستون‌ها:
#                 - شماره اپراتور1: `{df['شماره اپراتور1'].dtype}`
#                 - شماره اپراتور2: `{df['شماره اپراتور2'].dtype}`
#             - 💡 پیشنهاد: فیلتر تاریخ را گسترده‌تر کنید یا شماره پرسنل را بررسی نمایید.
#             """)
#     else:
#         # ✅ تعیین تولید متعلق به این پرسنل
#         df_person['تولید پرسنل'] = 0
#         mask1_person = safe_numeric(df_person['شماره اپراتور1']) == operator_number
#         mask2_person = safe_numeric(df_person['شماره اپراتور2']) == operator_number
        
#         df_person.loc[mask1_person, 'تولید پرسنل'] = df_person.loc[mask1_person, 'تولید اپراتور1']
#         df_person.loc[mask2_person, 'تولید پرسنل'] = df_person.loc[mask2_person, 'تولید اپراتور2']
        
#         # پر کردن مقادیر خالی گروه کاری
#         df_person['گروه کاری'] = df_person['گروه کاری'].fillna('نامشخص').astype(str).str.strip()
        
#         # 🔢 محاسبه روزهای کاری منحصر‌به‌فرد
#         df_person['کلید_روز_گروه'] = df_person['روز'].astype(str) + '_' + df_person['گروه کاری']
#         unique_days_count = df_person['کلید_روز_گروه'].nunique()
        
#         if unique_days_count == 0:
#             unique_days_count = 1  # جلوگیری از تقسیم بر صفر
        
#         # 📐 محاسبه راندمان با فرمول اصلاح‌شده
#         # راندمان = (تولید فرد / زمان مفید) ÷ (ظرفیت × تعداد روز) × 100
#         available_time = (420 - df_person['مجموع توقفات']).clip(lower=1)  # حداقل 1 دقیقه
#         capacity_total = (df_person['ظرفیت'] * unique_days_count).replace(0, 1)
        
#         df_person['راندمان'] = (
#             (df_person['تولید پرسنل'] / available_time) / capacity_total * 100
#         ).clip(0, 200)  # محدود کردن به بازه منطقی 0-200%
        
#         # 📊 خلاصه ماهانه
#         monthly_person = df_person.groupby(['سال', 'ماه']).agg({
#             'تولید پرسنل': 'sum',
#             'ظرفیت': 'sum',
#             'مجموع توقفات': 'sum',
#             'راندمان': 'mean'
#         }).reset_index()
        
#         monthly_person['ماه_فارسی'] = monthly_person['ماه'].map(PERSIAN_MONTHS)
#         monthly_person['تاریخ_نمایش'] = monthly_person['سال'].astype(str) + ' / ' + monthly_person['ماه_فارسی']
        
#         # 🎯 کارت‌های خلاصه عملکرد
#         c1, c2, c3 = st.columns(3)
#         with c1:
#             st.metric("📦 مجموع تولید", f"{monthly_person['تولید پرسنل'].sum():,.0f}")
#         with c2:
#             st.metric("📊 میانگین راندمان", f"{monthly_person['راندمان'].mean():.1f}%")
#         with c3:
#             st.metric("🗓️ روزهای کاری", f"{unique_days_count}")
        
#         # 📈 نمودار ترکیبی تولید و راندمان
#         fig_person = go.Figure()
        
#         # میله‌های تولید
#         fig_person.add_trace(go.Bar(
#             x=monthly_person['تاریخ_نمایش'],
#             y=monthly_person['تولید پرسنل'],
#             name='📦 تولید',
#             marker_color='#20c997',
#             opacity=0.85
#         ))
        
#         # خط راندمان (محور دوم)
#         fig_person.add_trace(go.Scatter(
#             x=monthly_person['تاریخ_نمایش'],
#             y=monthly_person['راندمان'],
#             name='📈 راندمان (%)',
#             mode='lines+markers',
#             line=dict(color='#6f42c1', width=3, dash='dot'),
#             marker=dict(size=8, color='#6f42c1'),
#             yaxis='y2'
#         ))
        
#         fig_person.update_layout(
#             title=dict(text=f'عملکرد ماهانه پرسنل {operator_number}', font=dict(size=15)),
#             xaxis_title='ماه',
#             yaxis=dict(title='تولید (واحد)', titlefont=dict(color='#20c997')),
#             yaxis2=dict(
#                 title='راندمان (%)',
#                 titlefont=dict(color='#6f42c1'),
#                 overlaying='y',
#                 side='left',
#                 position=0.93,
#                 range=[0, max(120, monthly_person['راندمان'].max() * 1.3)]
#             ),
#             legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5),
#             hovermode='x unified',
#             template='plotly_white',
#             height=420,
#             margin=dict(t=60, b=40, l=50, r=50)
#         )
        
#         st.plotly_chart(fig_person, use_container_width=True)
        
#         # 📋 جدول داده‌ها با فرمت‌دهی حرفه‌ای
#         display_df = monthly_person[['سال', 'ماه_فارسی', 'تولید پرسنل', 'ظرفیت', 'راندمان']].copy()
#         display_df.columns = ['سال', 'ماه', 'تولید', 'ظرفیت', 'راندمان (%)']
        
#         st.dataframe(
#             display_df.style.format({
#                 'تولید': '{:,.0f}',
#                 'ظرفیت': '{:,.0f}',
#                 'راندمان (%)': '{:.2f}%'
#             }).background_gradient(
#                 subset=['راندمان (%)'], 
#                 cmap='RdYlGn',
#                 vmin=0, vmax=100
#             ),
#             use_container_width=True,
#             hide_index=True
#         )
        
#         # 📥 دکمه دانلود گزارش
#         csv = display_df.to_csv(index=False, encoding='utf-8-sig')
#         st.download_button(
#             label="📥 دانلود گزارش CSV",
#             data=csv,
#             file_name=f"operator_{operator_number}_report.csv",
#             mime="text/csv",
#             use_container_width=True
#         )

# else:
#     st.info("👈 لطفاً یک شماره پرسنل از لیست انتخاب کنید تا جزئیات نمایش داده شود.")
# # ────────────────────────────────────────────────
# # بخش ۴: رتبه‌بندی پرسنل بر اساس راندمان
# # ────────────────────────────────────────────────
# st.divider()
# st.header("🏆 رتبه‌بندی عملکرد پرسنل")

# # محاسبه راندمان برای تمام رکوردها
# df_ranking = df_filtered.copy()
# df_ranking['کلید_روز'] = df_ranking['روز'].astype(str) + '_' + df_ranking['گروه کاری'].fillna('N/A')
# total_unique_days = df_ranking['کلید_روز'].nunique() or 1

# # راندمان برای اپراتور1
# df_ranking['راندمان_اپ1'] = calculate_efficiency(
#     df_ranking, 'تولید اپراتور1', 'ظرفیت', 'مجموع توقفات', total_unique_days
# )

# # فیلتر رکوردهای معتبر برای رتبه‌بندی
# valid_ranking = df_ranking[
#     (df_ranking['شماره اپراتور1'].notna()) & 
#     (df_ranking['شماره اپراتور1'] > 0) &
#     (df_ranking['راندمان_اپ1'] > 0) &
#     (df_ranking['راندمان_اپ1'] <= 200)  # حذف مقادیر پرت
# ].copy()

# if not valid_ranking.empty:
#     # گروه‌بندی و محاسبه میانگین راندمان per operator
#     operator_stats = valid_ranking.groupby('شماره اپراتور1').agg({
#         'راندمان_اپ1': ['mean', 'count', 'sum'],
#         'تولید اپراتور1': 'sum',
#         'ظرفیت': 'sum'
#     }).round(2)
    
#     operator_stats.columns = ['میانگین_راندمان', 'تعداد_روز', 'مجموع_راندمان', 'تولید_کل', 'ظرفیت_کل']
#     operator_stats = operator_stats.reset_index()
    
#     # نمایش برترین‌ها و ضعیف‌ترین‌ها
#     col_top, col_bottom = st.columns(2)
    
#     with col_top:
#         st.subheader("🥇 ۵ پرسنل برتر")
#         top5 = operator_stats.nlargest(5, 'میانگین_راندمان')[['شماره اپراتور1', 'میانگین_راندمان', 'تولید_کل', 'تعداد_روز']]
#         top5.columns = ['شماره پرسنل', 'راندمان (%)', 'تولید کل', 'روز کاری']
#         st.dataframe(
#             top5.style.format({'راندمان (%)': '{:.2f}%', 'تولید کل': '{:,.0f}'})
#             .background_gradient(subset=['راندمان (%)'], cmap='Greens'),
#             use_container_width=True,
#             hide_index=True
#         )
    
#     with col_bottom:
#         st.subheader("📉 ۵ پرسنل نیازمند بهبود")
#         bottom5 = operator_stats.nsmallest(5, 'میانگین_راندمان')[['شماره اپراتور1', 'میانگین_راندمان', 'تولید_کل', 'تعداد_روز']]
#         bottom5.columns = ['شماره پرسنل', 'راندمان (%)', 'تولید کل', 'روز کاری']
#         st.dataframe(
#             bottom5.style.format({'راندمان (%)': '{:.2f}%', 'تولید کل': '{:,.0f}'})
#             .background_gradient(subset=['راندمان (%)'], cmap='Reds'),
#             use_container_width=True,
#             hide_index=True
#         )
# else:
#     st.info("ℹ️ داده‌های کافی برای رتبه‌بندی پرسنل در بازه انتخاب‌شده موجود نیست.")

# # ────────────────────────────────────────────────
# # فوتر
# # ────────────────────────────────────────────────
# st.divider()
# st.caption(f"""
#     🔄 آخرین به‌روزرسانی: {datetime.now().strftime('%Y/%m/%d %H:%M')}  
#     💡 نکته: راندمان بر اساس فرمول `(تولید / زمان مفید) ÷ ظرفیت کل × 100` محاسبه شده است.  
#     ⚙️ زمان مفید = 420 دقیقه - مجموع توقفات
# """)

# # ────────────────────────────────────────────────
# # مدیریت خطاهای کلی
# # ────────────────────────────────────────────────
# try:
#     # اینجا می‌توانید لاگ یا مانیتورینگ اضافه کنید
#     pass
# except Exception as e:
#     st.error(f"⚠️ خطای غیرمنتظره: {str(e)}")
#     st.info("💡 پیشنهاد: صفحه را رفرش کنید یا با پشتیبانی فنی تماس بگیرید.")

# -----------------------------------------------------------------



# import streamlit as st
# import pandas as pd
# import sqlite3
# import plotly.express as px

# # ────────────────────────────────────────────────
# # تنظیمات اولیه
# # ────────────────────────────────────────────────
# st.set_page_config(page_title="داشبورد پرسنل", layout="wide", page_icon="🏭")

# st.markdown("""
# <style>
#     @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600&display=swap');
#     * { font-family: 'Vazirmatn', sans-serif !important; direction: rtl !important; text-align: right !important; }
#     .stMetric { background: #f0f8ff; border-radius: 12px; padding: 1rem; }
# </style>
# """, unsafe_allow_html=True)

# st.title("🏭 داشبورد ارزیابی عملکرد پرسنل")

# # ────────────────────────────────────────────────
# # 🔧 تابع دیباگ: نمایش وضعیت داده‌ها
# # ────────────────────────────────────────────────
# def debug_data(df, operator_num=None):
#     """نمایش اطلاعات دیباگ برای عیب‌یابی"""
#     with st.expander("🔧 پنل دیباگ - کلیک کنید"):
#         st.write(f"📊 تعداد کل رکوردها: **{len(df)}**")
#         st.write(f"📅 بازه تاریخ: {df['سال'].min()} تا {df['سال'].max()}")
        
#         if operator_num:
#             st.write(f"\n🔍 جستجو برای پرسنل شماره: **{operator_num}**")
            
#             # بررسی نوع داده‌ها
#             st.write("📋 نوع داده ستون‌های اپراتور:")
#             st.code(f"شماره اپراتور1: {df['شماره اپراتور1'].dtype}\nشماره اپراتور2: {df['شماره اپراتور2'].dtype}")
            
#             # نمونه مقادیر
#             st.write("🔢 نمونه مقادیر شماره اپراتور1:")
#             st.write(df['شماره اپراتور1'].dropna().head(10).tolist())
            
#             st.write("🔢 نمونه مقادیر شماره اپراتور2:")
#             st.write(df['شماره اپراتور2'].dropna().head(10).tolist())
            
#             # تست فیلتر
#             col1, col2 = st.columns(2)
#             with col1:
#                 # فیلتر با تبدیل به عدد
#                 test_df1 = df[pd.to_numeric(df['شماره اپراتور1'], errors='coerce') == operator_num]
#                 st.write(f"✅ رکوردهای پیدا شده در اپراتور1: **{len(test_df1)}**")
#             with col2:
#                 test_df2 = df[pd.to_numeric(df['شماره اپراتور2'], errors='coerce') == operator_num]
#                 st.write(f"✅ رکوردهای پیدا شده در اپراتور2: **{len(test_df2)}**")

# # ────────────────────────────────────────────────
# # لود داده‌ها
# # ────────────────────────────────────────────────
# @st.cache_data(ttl=300)  # کش ۵ دقیقه‌ای
# def load_data():
#     try:
#         conn = sqlite3.connect('T1.db')
#         df = pd.read_sql_query("SELECT * FROM T1", conn)
#         conn.close()
#         return df
#     except Exception as e:
#         st.error(f"❌ خطا: {e}")
#         return pd.DataFrame()

# df = load_data()
# if df.empty:
#     st.stop()

# # ────────────────────────────────────────────────
# # تبدیل ستون‌های عددی (همه با هم)
# # ────────────────────────────────────────────────
# numeric_columns = [
#     'سال', 'ماه', 'روز', 'ظرفیت', 'توليد',
#     'شماره اپراتور1', 'تولید اپراتور1',
#     'شماره اپراتور2', 'تولید اپراتور2',
#     'زمان ساخت', 'برنامه', 'اختلاف تولید و برنامه'
# ]

# for col in numeric_columns:
#     if col in df.columns:
#         df[col] = pd.to_numeric(df[col], errors='coerce')

# # ستون‌های توقفات
# stop_cols = [c for c in df.columns if c.startswith('توقفات ') or c == 'متفرقه']
# for col in stop_cols:
#     df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# df['مجموع توقفات'] = df[stop_cols].sum(axis=1)

# # ────────────────────────────────────────────────
# # استخراج لیست پرسنل معتبر
# # ────────────────────────────────────────────────
# def get_all_operators(df):
#     """استخراج تمام شماره‌های پرسنل معتبر"""
#     ops = set()
#     for col in ['شماره اپراتور1', 'شماره اپراتور2']:
#         if col in df.columns:
#             valid = df[col].dropna()
#             valid = valid[(valid > 0) & (valid < 99999)]  # فیلتر مقادیر معقول
#             ops.update(valid.astype(int).unique())
#     return sorted(ops)

# all_operators = get_all_operators(df)

# # ────────────────────────────────────────────────
# # سایدبار: فیلترها
# # ────────────────────────────────────────────────
# with st.sidebar:
#     st.header("🔍 فیلترها")
    
#     # ⚠️ نکته کلیدی: استفاده از key برای مدیریت وضعیت
#     operator_selected = st.selectbox(
#         "👤 شماره پرسنل",
#         options=["انتخاب کنید"] + all_operators,
#         key="operator_select",
#         format_func=lambda x: str(int(x)) if isinstance(x, (int, float)) and x > 0 else x
#     )
    
#     years = ["همه"] + sorted(df['سال'].dropna().astype(int).unique().tolist())
#     selected_year = st.selectbox("📅 سال", years, key="year_select")
    
#     months = ["همه"] + list({1:"فروردین",2:"اردیبهشت",3:"خرداد",4:"تیر",5:"مرداد",6:"شهریور",
#                            7:"مهر",8:"آبان",9:"آذر",10:"دی",11:"بهمن",12:"اسفند"}.values())
#     selected_month = st.selectbox("🗓️ ماه", months, key="month_select")

# # ────────────────────────────────────────────────
# # اعمال فیلترها
# # ────────────────────────────────────────────────
# df_f = df.copy()

# if selected_year != "همه":
#     df_f = df_f[df_f['سال'] == selected_year]

# if selected_month != "همه":
#     month_map = {"فروردین":1,"اردیبهشت":2,"خرداد":3,"تیر":4,"مرداد":5,"شهریور":6,
#                  "مهر":7,"آبان":8,"آذر":9,"دی":10,"بهمن":11,"اسفند":12}
#     df_f = df_f[df_f['ماه'] == month_map[selected_month]]

# # ────────────────────────────────────────────────
# # کارت‌های اطلاعات کلی
# # ────────────────────────────────────────────────
# st.header("📈 اطلاعات کلی")
# c1, c2, c3 = st.columns(3)
# c1.metric("✅ کل تولید", f"{df_f['توليد'].sum():,.0f}")
# c2.metric("🎯 کل ظرفیت", f"{df_f['ظرفیت'].sum():,.0f}")
# c3.metric("⚠️ توقفات", f"{df_f['مجموع توقفات'].sum():,.0f} دقیقه")

# # ────────────────────────────────────────────────
# # 🔥 بخش اصلی: جزئیات پرسنل (نسخه ساده‌شده و تست‌شده)
# # ────────────────────────────────────────────────
# st.divider()
# st.header("👤 جزئیات عملکرد پرسنل")

# if operator_selected == "انتخاب کنید":
#     st.info("👈 لطفاً یک شماره پرسنل از لیست بالا انتخاب کنید.")
# else:
#     # تبدیل ایمن به عدد
#     try:
#         op_num = int(float(operator_selected))
#     except:
#         st.error(f"❌ شماره پرسنل نامعتبر: {operator_selected}")
#         st.stop()
    
#     # 🔍 نمایش پنل دیباگ
#     debug_data(df_f, op_num)
    
#     # 🎯 فیلتر اصلی: تبدیل هر دو ستون به عدد و مقایسه
#     op1_numeric = pd.to_numeric(df_f['شماره اپراتور1'], errors='coerce')
#     op2_numeric = pd.to_numeric(df_f['شماره اپراتور2'], errors='coerce')
    
#     mask = (op1_numeric == op_num) | (op2_numeric == op_num)
#     df_person = df_f[mask].copy()
    
#     st.write(f"📊 تعداد رکوردهای پیدا شده: **{len(df_person)}**")
    
#     if df_person.empty:
#         st.warning(f"⚠️ هیچ داده‌ای برای پرسنل **{op_num}** در بازه انتخاب‌شده یافت نشد.")
        
#         # پیشنهاد به کاربر
#         with st.expander("💡 راه‌حل‌های پیشنهادی"):
#             st.markdown("""
#             1. 🔁 فیلتر سال/ماه را روی "همه" تنظیم کنید
#             2. 🔢 شماره پرسنل را در دیتابیس بررسی کنید
#             3. 🗑️ ممکن است داده‌های این پرسنل حذف شده باشد
#             4. 🔄 صفحه را رفرش کنید (Ctrl+R)
#             """)
#     else:
#         # ✅ محاسبه تولید متعلق به این پرسنل
#         df_person['تولید_فرد'] = 0
#         mask1 = pd.to_numeric(df_person['شماره اپراتور1'], errors='coerce') == op_num
#         mask2 = pd.to_numeric(df_person['شماره اپراتور2'], errors='coerce') == op_num
        
#         df_person.loc[mask1, 'تولید_فرد'] = df_person.loc[mask1, 'تولید اپراتور1'].fillna(0)
#         df_person.loc[mask2, 'تولید_فرد'] = df_person.loc[mask2, 'تولید اپراتور2'].fillna(0)
        
#         # 📅 گروه‌بندی ماهانه
#         df_person['ماه_نام'] = df_person['ماه'].map({
#             1:"فروردین",2:"اردیبهشت",3:"خرداد",4:"تیر",5:"مرداد",6:"شهریور",
#             7:"مهر",8:"آبان",9:"آذر",10:"دی",11:"بهمن",12:"اسفند"
#         })
        
#         monthly = df_person.groupby(['سال', 'ماه', 'ماه_نام']).agg({
#             'تولید_فرد': 'sum',
#             'ظرفیت': 'sum',
#             'مجموع توقفات': 'sum',
#             'توليد': 'sum'
#         }).reset_index()
        
#         # 📐 محاسبه راندمان ساده
#         monthly['زمان_مفید'] = (420 - monthly['مجموع توقفات']).clip(lower=1)
#         monthly['راندمان'] = (
#             monthly['تولید_فرد'] / monthly['زمان_مفید'] / 
#             (monthly['ظرفیت'].clip(lower=1)) * 100
#         ).round(2).clip(0, 150)
        
#         # 📋 نمایش کارت‌های خلاصه
#         c1, c2, c3 = st.columns(3)
#         c1.metric("📦 مجموع تولید فرد", f"{monthly['تولید_فرد'].sum():,.0f}")
#         c2.metric("📊 میانگین راندمان", f"{monthly['راندمان'].mean():.1f}%")
#         c3.metric("🗓️ ماه‌های فعال", f"{monthly['ماه_نام'].nunique()}")
        
#         # 📈 نمودار ساده
#         if not monthly.empty:
#             monthly['دوره'] = monthly['سال'].astype(str) + '/' + monthly['ماه_نام']
            
#             fig = px.line(
#                 monthly, 
#                 x='دوره', 
#                 y=['تولید_فرد', 'ظرفیت'],
#                 title=f"📊 روند تولید پرسنل {op_num}",
#                 markers=True,
#                 color_discrete_sequence=['#20c997', '#0d6efd']
#             )
#             fig.update_layout(hovermode='x unified', height=350)
#             st.plotly_chart(fig, use_container_width=True)
            
#             # 📋 جدول داده‌ها
#             display_cols = ['سال', 'ماه_نام', 'تولید_فرد', 'ظرفیت', 'راندمان']
#             st.dataframe(
#                 monthly[display_cols].style.format({
#                     'تولید_فرد': '{:,.0f}',
#                     'ظرفیت': '{:,.0f}',
#                     'راندمان': '{:.2f}%'
#                 }),
#                 use_container_width=True,
#                 hide_index=True
#             )
            
#             # 📥 دانلود
#             csv = monthly[display_cols].to_csv(index=False, encoding='utf-8-sig')
#             st.download_button(
#                 "📥 دانلود گزارش",
#                 data=csv,
#                 file_name=f"person_{op_num}.csv",
#                 mime="text/csv"
#             )

# # ────────────────────────────────────────────────
# # فوتر
# # ────────────────────────────────────────────────
# st.divider()
# st.caption("💡 اگر مشکل persists کرد، پنل دیباگ بالا را باز کنید و خروجی را بررسی نمایید.")

# ----------------------------------------------------------------------------------





# import streamlit as st
# import pandas as pd
# import sqlite3
# import plotly.express as px
# import plotly.graph_objects as go
# from datetime import datetime

# # ────────────────────────────────────────────────
# # تنظیمات صفحه
# # ────────────────────────────────────────────────
# st.set_page_config(page_title="داشبورد پرسنل", layout="wide", page_icon="🏭")

# st.markdown("""
# <style>
#     @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700&display=swap');
#     * { font-family: 'Vazirmatn', sans-serif !important; direction: rtl !important; text-align: right !important; }
#     .stMetric { background: linear-gradient(135deg, #f0f8ff, #e6f3ff); border-radius: 12px; padding: 1.2rem; }
#     h1, h2, h3 { color: #1a3c6d; }
# </style>
# """, unsafe_allow_html=True)

# st.title("🏭 داشبورد ارزیابی عملکرد پرسنل")

# # ────────────────────────────────────────────────
# # لود داده‌ها با کش
# # ────────────────────────────────────────────────
# @st.cache_data(ttl=300)
# def load_data():
#     try:
#         conn = sqlite3.connect('T1.db')
#         df = pd.read_sql_query("SELECT * FROM T1", conn)
#         conn.close()
#         return df
#     except Exception as e:
#         st.error(f"❌ خطا در لود داده: {e}")
#         return pd.DataFrame()

# df = load_data()
# if df.empty:
#     st.warning("⚠️ هیچ داده‌ای یافت نشد!")
#     st.stop()

# # ────────────────────────────────────────────────
# # تبدیل ستون‌های عددی
# # ────────────────────────────────────────────────
# numeric_cols = [
#     'سال', 'ماه', 'روز', 'ظرفیت', 'توليد',
#     'شماره اپراتور1', 'تولید اپراتور1',
#     'شماره اپراتور2', 'تولید اپراتور2',
#     'زمان ساخت', 'برنامه', 'اختلاف تولید و برنامه'
# ]

# for col in numeric_cols:
#     if col in df.columns:
#         df[col] = pd.to_numeric(df[col], errors='coerce')

# # ستون‌های توقفات
# stop_cols = [c for c in df.columns if c.startswith('توقفات ') or c == 'متفرقه']
# for col in stop_cols:
#     if col in df.columns:
#         df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# df['مجموع توقفات'] = df[stop_cols].sum(axis=1) if stop_cols else 0

# # ────────────────────────────────────────────────
# # استخراج لیست پرسنل
# # ────────────────────────────────────────────────
# def get_operators(df):
#     ops = set()
#     for col in ['شماره اپراتور1', 'شماره اپراتور2']:
#         if col in df.columns:
#             valid = df[col].dropna()
#             valid = valid[(valid > 0) & (valid < 99999)]
#             ops.update(valid.astype(int).unique())
#     return sorted(ops)

# all_operators = get_operators(df)

# # ────────────────────────────────────────────────
# # سایدبار
# # ────────────────────────────────────────────────
# with st.sidebar:
#     st.header("🔍 فیلترها")
    
#     operator_selected = st.selectbox(
#         "👤 شماره پرسنل",
#         options=["انتخاب کنید"] + all_operators,
#         key="operator_select"
#     )
    
#     years = ["همه"] + sorted(df['سال'].dropna().astype(int).unique().tolist())
#     selected_year = st.selectbox("📅 سال", years, key="year_select")
    
#     months = ["همه"] + ["فروردین","اردیبهشت","خرداد","تیر","مرداد","شهریور",
#                        "مهر","آبان","آذر","دی","بهمن","اسفند"]
#     selected_month = st.selectbox("🗓️ ماه", months, key="month_select")

# # ────────────────────────────────────────────────
# # اعمال فیلترها
# # ────────────────────────────────────────────────
# df_f = df.copy()

# if selected_year != "همه":
#     df_f = df_f[df_f['سال'] == selected_year]

# if selected_month != "همه":
#     month_map = {"فروردین":1,"اردیبهشت":2,"خرداد":3,"تیر":4,"مرداد":5,"شهریور":6,
#                  "مهر":7,"آبان":8,"آذر":9,"دی":10,"بهمن":11,"اسفند":12}
#     df_f = df_f[df_f['ماه'] == month_map[selected_month]]

# # ────────────────────────────────────────────────
# # کارت‌های اطلاعات کلی
# # ────────────────────────────────────────────────
# st.header("📈 اطلاعات کلی")
# c1, c2, c3 = st.columns(3)
# c1.metric("✅ کل تولید", f"{df_f['توليد'].sum():,.0f}")
# c2.metric("🎯 کل ظرفیت", f"{df_f['ظرفیت'].sum():,.0f}")
# c3.metric("⚠️ توقفات", f"{df_f['مجموع توقفات'].sum():,.0f} دقیقه")

# # ────────────────────────────────────────────────
# # 🔥 بخش جزئیات پرسنل (با مدیریت خطای کامل)
# # ────────────────────────────────────────────────
# st.divider()
# st.header("👤 جزئیات عملکرد پرسنل")

# if operator_selected == "انتخاب کنید":
#     st.info("👈 لطفاً یک شماره پرسنل از لیست انتخاب کنید.")
# else:
#     try:
#         op_num = int(float(operator_selected))
#     except:
#         st.error(f"❌ شماره پرسنل نامعتبر: {operator_selected}")
#         st.stop()
    
#     # فیلتر پرسنل
#     op1_numeric = pd.to_numeric(df_f['شماره اپراتور1'], errors='coerce')
#     op2_numeric = pd.to_numeric(df_f['شماره اپراتور2'], errors='coerce')
    
#     mask = (op1_numeric == op_num) | (op2_numeric == op_num)
#     df_person = df_f[mask].copy()
    
#     st.success(f"✅ **{len(df_person)}** رکورد برای پرسنل **{op_num}** یافت شد.")
    
#     if df_person.empty:
#         st.warning(f"⚠️ هیچ داده‌ای برای پرسنل **{op_num}** در بازه انتخاب‌شده یافت نشد.")
#     else:
#         try:
#             # محاسبه تولید فرد
#             df_person['تولید_فرد'] = 0.0
#             mask1 = pd.to_numeric(df_person['شماره اپراتور1'], errors='coerce') == op_num
#             mask2 = pd.to_numeric(df_person['شماره اپراتور2'], errors='coerce') == op_num
            
#             df_person.loc[mask1, 'تولید_فرد'] = df_person.loc[mask1, 'تولید اپراتور1'].fillna(0)
#             df_person.loc[mask2, 'تولید_فرد'] = df_person.loc[mask2, 'تولید اپراتور2'].fillna(0)
            
#             # گروه‌بندی ماهانه
#             month_names = {1:"فروردین",2:"اردیبهشت",3:"خرداد",4:"تیر",5:"مرداد",6:"شهریور",
#                           7:"مهر",8:"آبان",9:"آذر",10:"دی",11:"بهمن",12:"اسفند"}
#             df_person['ماه_نام'] = df_person['ماه'].map(month_names)
            
#             monthly = df_person.groupby(['سال', 'ماه', 'ماه_نام']).agg({
#                 'تولید_فرد': 'sum',
#                 'ظرفیت': 'sum',
#                 'مجموع توقفات': 'sum',
#                 'توليد': 'sum'
#             }).reset_index()
            
#             # محاسبه راندمان (ایمن)
#             monthly['زمان_مفید'] = (420 - monthly['مجموع توقفات']).clip(lower=1)
#             monthly['ظرفیت_ایمن'] = monthly['ظرفیت'].clip(lower=1)
#             monthly['راندمان'] = (
#                 monthly['تولید_فرد'] / monthly['زمان_مفید'] / monthly['ظرفیت_ایمن'] * 100
#             ).round(2).clip(0, 150)
            
#             # کارت‌های خلاصه
#             c1, c2, c3 = st.columns(3)
#             c1.metric("📦 مجموع تولید فرد", f"{monthly['تولید_فرد'].sum():,.0f}")
#             c2.metric("📊 میانگین راندمان", f"{monthly['راندمان'].mean():.1f}%")
#             c3.metric("🗓️ ماه‌های فعال", f"{monthly['ماه_نام'].nunique()}")
            
#             # نمودار
#             monthly['دوره'] = monthly['سال'].astype(str) + '/' + monthly['ماه_نام']
            
#             fig = go.Figure()
#             fig.add_trace(go.Bar(
#                 x=monthly['دوره'],
#                 y=monthly['تولید_فرد'],
#                 name='📦 تولید فرد',
#                 marker_color='#20c997'
#             ))
#             fig.add_trace(go.Scatter(
#                 x=monthly['دوره'],
#                 y=monthly['راندمان'],
#                 name='📈 راندمان (%)',
#                 mode='lines+markers',
#                 line=dict(color='#6f42c1', width=3),
#                 yaxis='y2'
#             ))
            
#             fig.update_layout(
#                 title=f"📊 روند تولید پرسنل {op_num}",
#                 xaxis_title='ماه',
#                 yaxis=dict(title='تولید', titlefont=dict(color='#20c997')),
#                 yaxis2=dict(
#                     title='راندمان (%)',
#                     titlefont=dict(color='#6f42c1'),
#                     overlaying='y',
#                     side='left',
#                     position=0.95
#                 ),
#                 hovermode='x unified',
#                 height=400,
#                 legend=dict(orientation='h', yanchor='bottom', y=1.02)
#             )
            
#             st.plotly_chart(fig, use_container_width=True)
            
#             # جدول
#             display_cols = ['سال', 'ماه_نام', 'تولید_فرد', 'ظرفیت', 'راندمان']
#             st.dataframe(
#                 monthly[display_cols].style.format({
#                     'تولید_فرد': '{:,.0f}',
#                     'ظرفیت': '{:,.0f}',
#                     'راندمان': '{:.2f}%'
#                 }),
#                 use_container_width=True,
#                 hide_index=True
#             )
            
#             # دانلود
#             csv = monthly[display_cols].to_csv(index=False, encoding='utf-8-sig')
#             st.download_button(
#                 "📥 دانلود گزارش CSV",
#                 data=csv,
#                 file_name=f"person_{op_num}.csv",
#                 mime="text/csv",
#                 use_container_width=True
#             )
            
#         except Exception as e:
#             st.error(f"❌ خطا در پردازش داده‌های پرسنل: {str(e)}")
#             st.info("💡 لطفاً صفحه را رفرش کنید یا با پشتیبانی تماس بگیرید.")
#             with st.expander("🔍 جزئیات خطا"):
#                 st.code(str(e))

# # ────────────────────────────────────────────────
# # فوتر
# # ────────────────────────────────────────────────
# st.divider()
# st.caption(f"🔄 آخرین به‌روزرسانی: {datetime.now().strftime('%Y/%m/%d %H:%M')}")


# -----------------------------



import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

# ────────────────────────────────────────────────
# تنظیمات صفحه
# ────────────────────────────────────────────────
st.set_page_config(
    page_title="داشبورد هوشمند ارزیابی عملکرد",
    layout="wide",
    page_icon="🏭",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap');
    
    * { 
        font-family: 'Vazirmatn', sans-serif !important; 
        direction: rtl !important; 
        text-align: right !important; 
    }
    
    .stApp { 
        background: linear-gradient(135deg, #f8f9fa 0%, #e9f5ff 50%, #f0f8ff 100%);
    }
    
    h1, h2, h3, h4 { 
        color: #1a3c6d; 
        font-weight: 700;
        margin-bottom: 1rem;
    }
    
    .stMetric { 
        background: linear-gradient(135deg, #ffffff, #f0f8ff); 
        border-radius: 16px; 
        padding: 1.5rem; 
        box-shadow: 0 6px 20px rgba(26, 60, 109, 0.12); 
        border: 1px solid #cce4ff;
        transition: all 0.3s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(26, 60, 109, 0.2);
    }
    
    .stButton > button { 
        background: linear-gradient(135deg, #0d6efd, #0b5ed7); 
        color: white; 
        border: none; 
        border-radius: 10px; 
        padding: 0.7rem 1.5rem; 
        font-weight: 600;
        transition: all 0.2s;
    }
    
    .stButton > button:hover { 
        box-shadow: 0 4px 15px rgba(13, 110, 253, 0.4); 
        transform: translateY(-2px); 
    }
    
    .card { 
        background: white; 
        border-radius: 16px; 
        padding: 1.5rem; 
        box-shadow: 0 4px 16px rgba(0,0,0,0.08); 
        margin-bottom: 1rem; 
    }
    
    .highlight-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 12px;
        margin: 1rem 0;
    }
    
    @media (max-width: 768px) {
        .block-container {padding: 1rem 0.5rem !important;}
        h1 {font-size: 1.6rem !important;}
        .stMetric-label {font-size: 0.9rem !important;}
        .stMetric-value {font-size: 1.4rem !important;}
    }
    
    .stPlotlyChart {
        width: 100% !important;
        height: auto !important;
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #f1f1f1; border-radius: 4px; }
    ::-webkit-scrollbar-thumb { background: #0d6efd; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ────────────────────────────────────────────────
# دیکشنری ماه‌ها
# ────────────────────────────────────────────────
PERSIAN_MONTHS = {
    1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر",
    5: "مرداد", 6: "شهریور", 7: "مهر", 8: "آبان",
    9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
}

MONTH_MAP = {v: k for k, v in PERSIAN_MONTHS.items()}

# ────────────────────────────────────────────────
# عنوان اصلی
# ────────────────────────────────────────────────
st.title("🏭 داشبورد هوشمند ارزیابی عملکرد خط تولید")
st.caption("📊 سیستم مانیتورینگ و تحلیل عملکرد پرسنل و شرکت")

# ────────────────────────────────────────────────
# لود داده‌ها با کش
# ────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data():
    try:
        conn = sqlite3.connect('T1.db')
        df = pd.read_sql_query("SELECT * FROM T1", conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"❌ خطا در اتصال به دیتابیس: {e}")
        return pd.DataFrame()

with st.spinner('⏳ در حال بارگذاری داده‌ها...'):
    df = load_data()

if df.empty:
    st.warning("⚠️ هیچ داده‌ای برای نمایش یافت نشد. لطفاً دیتابیس را بررسی کنید.")
    st.stop()

# ────────────────────────────────────────────────
# تبدیل ستون‌های عددی
# ────────────────────────────────────────────────
numeric_cols = [
    'سال', 'ماه', 'روز', 'ظرفیت', 'توليد',
    'شماره اپراتور1', 'تولید اپراتور1',
    'شماره اپراتور2', 'تولید اپراتور2',
    'زمان ساخت', 'برنامه', 'اختلاف تولید و برنامه'
]

for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# ستون‌های توقفات
stop_cols = [c for c in df.columns if c.startswith('توقفات ') or c == 'متفرقه']
for col in stop_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

df['مجموع توقفات'] = df[stop_cols].sum(axis=1) if stop_cols else 0

# ────────────────────────────────────────────────
# استخراج لیست پرسنل
# ────────────────────────────────────────────────
def get_operators(df):
    ops = set()
    for col in ['شماره اپراتور1', 'شماره اپراتور2']:
        if col in df.columns:
            valid = df[col].dropna()
            valid = valid[(valid > 0) & (valid < 99999)]
            ops.update(valid.astype(int).unique())
    return sorted(ops)

all_operators = [str(op) for op in get_operators(df)]
# ────────────────────────────────────────────────
# سایدبار: فیلترها
# ────────────────────────────────────────────────
with st.sidebar:
    st.header("🔍 فیلترهای پیشرفته")
    
    # انتخاب پرسنل
    operator_options = ["همه پرسنل"] + all_operators

    operator_selected = st.selectbox(
        "👤 شماره پرسنل",
options=operator_options,
    key="operator_select"    )
    
    # فیلتر سال
    years = ["همه سال‌ها"] + sorted(df['سال'].dropna().astype(int).unique().tolist())
    selected_year = st.selectbox("📅 سال", years, key="year_select")
    
    # فیلتر ماه
    months = ["همه ماه‌ها"] + list(PERSIAN_MONTHS.values())
    selected_month = st.selectbox("🗓️ ماه", months, key="month_select")
    
    st.divider()
    
    # دکمه‌های کمکی
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 بازنشانی", use_container_width=True):
            st.rerun()
    with col2:
        if st.button("📊 رفرش داده", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    
    st.divider()
    
    # آمار سریع
    st.subheader("📊 آمار سیستم")
    st.metric("تعداد کل رکوردها", f"{len(df):,}")
    st.metric("تعداد پرسنل فعال", f"{len(all_operators)}")
    
    # نمایش تاریخ و زمان
    st.info(f"🕐 آخرین به‌روزرسانی:\n{datetime.now().strftime('%Y/%m/%d %H:%M')}")

# ────────────────────────────────────────────────
# اعمال فیلترها
# ────────────────────────────────────────────────
df_f = df.copy()

if selected_year != "همه سال‌ها":
    df_f = df_f[df_f['سال'] == selected_year]

if selected_month != "همه ماه‌ها":
    df_f = df_f[df_f['ماه'] == MONTH_MAP[selected_month]]

# فیلتر پرسنل
if operator_selected != "همه پرسنل":
    op_num = int(operator_selected)
    op1_numeric = pd.to_numeric(df_f['شماره اپراتور1'], errors='coerce')
    op2_numeric = pd.to_numeric(df_f['شماره اپراتور2'], errors='coerce')
    df_f = df_f[(op1_numeric == op_num) | (op2_numeric == op_num)].copy()
    op_num = operator_selected
    op1_numeric = pd.to_numeric(df_f['شماره اپراتور1'], errors='coerce')
    op2_numeric = pd.to_numeric(df_f['شماره اپراتور2'], errors='coerce')
    df_f = df_f[(op1_numeric == op_num) | (op2_numeric == op_num)].copy()

# ────────────────────────────────────────────────
# 🏢 بخش ۱: اطلاعات کلی شرکت (مستقل از اپراتور)
# ────────────────────────────────────────────────
st.header("🏢 اطلاعات کلی شرکت")
st.markdown("---")

# محاسبات کلی شرکت (از دیتای اصلی، نه فیلتر شده با اپراتور)
df_company = df.copy()
if selected_year != "همه سال‌ها":
    df_company = df_company[df_company['سال'] == selected_year]
if selected_month != "همه ماه‌ها":
    df_company = df_company[df_company['ماه'] == MONTH_MAP[selected_month]]

# کارت‌های KPI شرکت
c1, c2, c3, c4 = st.columns(4)

with c1:
    total_prod = df_company['توليد'].sum()
    avg_daily = total_prod / max(1, df_company['روز'].nunique())
    st.metric("📦 کل تولید شرکت", f"{total_prod:,.0f}", delta=f"{avg_daily:,.0f} میانگین روزانه")

with c2:
    total_cap = df_company['ظرفیت'].sum()
    utilization = (total_prod / total_cap * 100) if total_cap > 0 else 0
    st.metric("🎯 کل ظرفیت", f"{total_cap:,.0f}", delta=f"{utilization:.1f}% نرخ بهره‌وری")

with c3:
    total_downtime = df_company['مجموع توقفات'].sum()
    st.metric("⚠️ مجموع توقفات", f"{total_downtime:,.0f} دقیقه", delta=f"{total_downtime/60:.1f} ساعت")

with c4:
    # محاسبه راندمان کلی
    df_company['زمان_مفید'] = (420 - df_company['مجموع توقفات']).clip(lower=1)
    df_company['راندمان'] = (df_company['توليد'] / df_company['زمان_مفید'] / df_company['ظرفیت'].clip(lower=1) * 100)
    avg_eff = df_company['راندمان'].mean()
    st.metric("📊 راندمان متوسط", f"{avg_eff:.1f}%", delta="بر اساس ظرفیت")

# ────────────────────────────────────────────────
# نمودار روند تولید شرکت
# ────────────────────────────────────────────────
st.subheader("📈 روند ماهانه تولید و ظرفیت شرکت")

monthly_company = df_company.groupby(['سال', 'ماه']).agg({
    'توليد': 'sum',
    'ظرفیت': 'sum',
    'مجموع توقفات': 'sum'
}).reset_index()

monthly_company['ماه_نام'] = monthly_company['ماه'].map(PERSIAN_MONTHS)
monthly_company['دوره'] = monthly_company['سال'].astype(str) + '/' + monthly_company['ماه_نام']

fig_company = go.Figure()

fig_company.add_trace(go.Bar(
    x=monthly_company['دوره'],
    y=monthly_company['توليد'],
    name='📦 تولید واقعی',
    marker_color='#198754',
    opacity=0.9
))

fig_company.add_trace(go.Scatter(
    x=monthly_company['دوره'],
    y=monthly_company['ظرفیت'],
    name='🎯 ظرفیت برنامه‌ریزی شده',
    mode='lines+markers',
    line=dict(color='#0d6efd', width=3),
    marker=dict(size=8)
))

# خط هدف (Target)
target_line = monthly_company['ظرفیت'] * 0.85  # هدف ۸۵٪ ظرفیت
fig_company.add_trace(go.Scatter(
    x=monthly_company['دوره'],
    y=target_line,
    name='🎯 هدف (۸۵٪ ظرفیت)',
    mode='lines',
    line=dict(color='#ffc107', width=2, dash='dash')
))

fig_company.update_layout(
    title=dict(text='مقایسه تولید ماهانه با ظرفیت و هدف', font=dict(size=16)),
    xaxis_title='دوره زمانی',
    yaxis_title='مقدار (واحد)',
    hovermode='x unified',
    legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5),
    template='plotly_white',
    height=400
)

st.plotly_chart(fig_company, use_container_width=True)

# ────────────────────────────────────────────────
# 🎯 بخش ۲: تحلیل توقفات (Pareto Chart)
# ────────────────────────────────────────────────
st.header("⚠️ تحلیل توقفات خط تولید")
st.markdown("---")

# جمع توقفات به تفکیک نوع
downtime_data = {}
for col in stop_cols:
    if col in df_company.columns:
        downtime_data[col.replace('توقفات ', '').replace('توقفات', '')] = df_company[col].sum()

downtime_df = pd.DataFrame(list(downtime_data.items()), columns=['نوع توقف', 'مدت (دقیقه)'])
downtime_df = downtime_df.sort_values('مدت (دقیقه)', ascending=False).head(10)
downtime_df['درصد'] = (downtime_df['مدت (دقیقه)'] / downtime_df['مدت (دقیقه)'].sum() * 100).round(2)
downtime_df['درصد تجمعی'] = downtime_df['درصد'].cumsum()

col_p1, col_p2 = st.columns([2, 1])

with col_p1:
    fig_pareto = go.Figure()
    
    fig_pareto.add_trace(go.Bar(
        x=downtime_df['نوع توقف'],
        y=downtime_df['مدت (دقیقه)'],
        name='مدت توقف',
        marker_color='#dc3545',
        opacity=0.8
    ))
    
    fig_pareto.add_trace(go.Scatter(
        x=downtime_df['نوع توقف'],
        y=downtime_df['درصد تجمعی'],
        name='درصد تجمعی',
        mode='lines+markers',
        line=dict(color='#0d6efd', width=3),
        marker=dict(size=8),
        yaxis='y2'
    ))
    
    fig_pareto.update_layout(
        title='📊 نمودار پارتو توقفات (۱۰ مورد برتر)',
        xaxis_title='نوع توقف',
        yaxis=dict(title='مدت (دقیقه)', titlefont=dict(color='#dc3545')),
        yaxis2=dict(
            title='درصد تجمعی (%)',
            titlefont=dict(color='#0d6efd'),
            overlaying='y',
            side='right',
            range=[0, 105]
        ),
        hovermode='x unified',
        height=400,
        xaxis={'categoryorder': 'total descending'}
    )
    
    st.plotly_chart(fig_pareto, use_container_width=True)

with col_p2:
    st.subheader("🔝 ۵ توقف برتر")
    st.dataframe(
        downtime_df.head(5).style.format({
            'مدت (دقیقه)': '{:,.0f}',
            'درصد': '{:.1f}%',
            'درصد تجمعی': '{:.1f}%'
        }).background_gradient(subset=['مدت (دقیقه)'], cmap='Reds'),
        use_container_width=True,
        hide_index=True
    )
    
    # توصیه هوشمند
    st.info(f"""
    💡 **توصیه مدیریتی:**
    
    تمرکز بر کاهش **{downtime_df.iloc[0]['نوع توقف']}** می‌تواند تا 
    **{downtime_df.iloc[0]['درصد']:.1f}٪** از کل توقفات را کاهش دهد.
    """)

# ────────────────────────────────────────────────
# 🏆 بخش ۳: رتبه‌بندی پرسنل
# ────────────────────────────────────────────────
st.header("🏆 رتبه‌بندی عملکرد پرسنل")
st.markdown("---")

# محاسبه راندمان برای تمام پرسنل
df_ranking = df_company.copy()
df_ranking['راندمان_اپ1'] = (
    df_ranking['تولید اپراتور1'] / 
    (420 - df_ranking['مجموع توقفات']).clip(lower=1) / 
    df_ranking['ظرفیت'].clip(lower=1) * 100
).clip(0, 150)

valid_ranking = df_ranking[
    (df_ranking['شماره اپراتور1'].notna()) & 
    (df_ranking['شماره اپراتور1'] > 0) &
    (df_ranking['راندمان_اپ1'] > 0)
].copy()

if not valid_ranking.empty:
    operator_stats = valid_ranking.groupby('شماره اپراتور1').agg({
        'راندمان_اپ1': ['mean', 'count'],
        'تولید اپراتور1': 'sum',
        'ظرفیت': 'sum'
    }).round(2)
    
    operator_stats.columns = ['میانگین_راندمان', 'تعداد_روز', 'تولید_کل', 'ظرفیت_کل']
    operator_stats = operator_stats.reset_index()
    
    col_top, col_mid, col_bottom = st.columns(3)
    
    with col_top:
        st.subheader("🥇 ۵ نفر برتر")
        top5 = operator_stats.nlargest(5, 'میانگین_راندمان')[['شماره اپراتور1', 'میانگین_راندمان', 'تولید_کل']]
        top5.columns = ['شماره', 'راندمان (%)', 'تولید']
        st.dataframe(
            top5.style.format({'راندمان (%)': '{:.1f}%', 'تولید': '{:,.0f}'})
            .background_gradient(subset=['راندمان (%)'], cmap='Greens'),
            use_container_width=True,
            hide_index=True
        )
    
    with col_mid:
        st.subheader("📊 آمار کلی")
        st.metric("تعداد پرسنل", f"{len(operator_stats)}")
        st.metric("میانگین راندمان کل", f"{operator_stats['میانگین_راندمان'].mean():.1f}%")
        st.metric("بیشترین تولید", f"{operator_stats['تولید_کل'].max():,.0f}")  # ✅ اصلاح شد
    
    with col_bottom:
        st.subheader("📉 ۵ نفر نیازمند بهبود")
        bottom5 = operator_stats.nsmallest(5, 'میانگین_راندمان')[['شماره اپراتور1', 'میانگین_راندمان', 'تولید_کل']]
        bottom5.columns = ['شماره', 'راندمان (%)', 'تولید']
        st.dataframe(
            bottom5.style.format({'راندمان (%)': '{:.1f}%', 'تولید': '{:,.0f}'})
            .background_gradient(subset=['راندمان (%)'], cmap='Reds'),
            use_container_width=True,
            hide_index=True
        )
# ────────────────────────────────────────────────
# 👤 بخش ۴: جزئیات پرسنل انتخاب‌شده
# ────────────────────────────────────────────────
st.header("👤 جزئیات عملکرد پرسنل")
st.markdown("---")

if operator_selected == "همه پرسنل":
    st.info("👈 برای مشاهده جزئیات، یک شماره پرسنل از منوی سمت راست انتخاب کنید.")
else:
    try:
        op_num = int(operator_selected)
    except:
        st.error(f"❌ شماره پرسنل نامعتبر: {operator_selected}")
        st.stop()
    
    # فیلتر پرسنل از دیتای اصلی
    op1_numeric = pd.to_numeric(df['شماره اپراتور1'], errors='coerce')
    op2_numeric = pd.to_numeric(df['شماره اپراتور2'], errors='coerce')
    
    mask = (op1_numeric == op_num) | (op2_numeric == op_num)
    df_person = df[mask].copy()
    
    # اعمال فیلتر تاریخ
    if selected_year != "همه سال‌ها":
        df_person = df_person[df_person['سال'] == selected_year]
    if selected_month != "همه ماه‌ها":
        df_person = df_person[df_person['ماه'] == MONTH_MAP[selected_month]]
    
    st.success(f"✅ **{len(df_person)}** رکورد برای پرسنل **{op_num}** یافت شد.")
    
    if df_person.empty:
        st.warning(f"⚠️ هیچ داده‌ای برای پرسنل **{op_num}** در بازه انتخاب‌شده یافت نشد.")
    else:
        try:
            # محاسبه تولید فرد
            df_person['تولید_فرد'] = 0.0
            mask1 = pd.to_numeric(df_person['شماره اپراتور1'], errors='coerce') == op_num
            mask2 = pd.to_numeric(df_person['شماره اپراتور2'], errors='coerce') == op_num
            
            df_person.loc[mask1, 'تولید_فرد'] = df_person.loc[mask1, 'تولید اپراتور1'].fillna(0)
            df_person.loc[mask2, 'تولید_فرد'] = df_person.loc[mask2, 'تولید اپراتور2'].fillna(0)
            
            # گروه‌بندی ماهانه
            df_person['ماه_نام'] = df_person['ماه'].map(PERSIAN_MONTHS)
            
            monthly = df_person.groupby(['سال', 'ماه', 'ماه_نام']).agg({
                'تولید_فرد': 'sum',
                'ظرفیت': 'sum',
                'مجموع توقفات': 'sum',
                'توليد': 'sum'
            }).reset_index()
            
            # محاسبه راندمان
            monthly['زمان_مفید'] = (420 - monthly['مجموع توقفات']).clip(lower=1)
            monthly['ظرفیت_ایمن'] = monthly['ظرفیت'].clip(lower=1)
            monthly['راندمان'] = (
                monthly['تولید_فرد'] / monthly['زمان_مفید'] / monthly['ظرفیت_ایمن'] * 100
            ).round(2).clip(0, 150)
            
            # کارت‌های خلاصه
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("📦 مجموع تولید", f"{monthly['تولید_فرد'].sum():,.0f}")
            c2.metric("📊 میانگین راندمان", f"{monthly['راندمان'].mean():.1f}%")
            c3.metric("🗓️ ماه‌های فعال", f"{monthly['ماه_نام'].nunique()}")
            c4.metric("📅 روزهای کاری", f"{len(df_person)}")
            
            # نمودار ترکیبی
            monthly['دوره'] = monthly['سال'].astype(str) + '/' + monthly['ماه_نام']
            
            fig_person = go.Figure()
            fig_person.add_trace(go.Bar(
                x=monthly['دوره'],
                y=monthly['تولید_فرد'],
                name='📦 تولید فرد',
                marker_color='#20c997'
            ))
            fig_person.add_trace(go.Scatter(
                x=monthly['دوره'],
                y=monthly['راندمان'],
                name='📈 راندمان (%)',
                mode='lines+markers',
                line=dict(color='#6f42c1', width=3),
                yaxis='y2'
            ))
            
            fig_person.update_layout(
                title=f"📊 روند تولید پرسنل {op_num}",
                xaxis_title='ماه',
                yaxis=dict(title='تولید', titlefont=dict(color='#20c997')),
                yaxis2=dict(
                    title='راندمان (%)',
                    titlefont=dict(color='#6f42c1'),
                    overlaying='y',
                    side='left',
                    position=0.95
                ),
                hovermode='x unified',
                height=400,
                legend=dict(orientation='h', yanchor='bottom', y=1.02)
            )
            
            st.plotly_chart(fig_person, use_container_width=True)
            
            # جدول
            display_cols = ['سال', 'ماه_نام', 'تولید_فرد', 'ظرفیت', 'راندمان']
            st.dataframe(
                monthly[display_cols].style.format({
                    'تولید_فرد': '{:,.0f}',
                    'ظرفیت': '{:,.0f}',
                    'راندمان': '{:.2f}%'
                }).background_gradient(subset=['راندمان'], cmap='RdYlGn'),
                use_container_width=True,
                hide_index=True
            )
            
            # دانلود
            csv = monthly[display_cols].to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                "📥 دانلود گزارش CSV",
                data=csv,
                file_name=f"person_{op_num}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            
        except Exception as e:
            st.error(f"❌ خطا در پردازش داده‌های پرسنل: {str(e)}")
            with st.expander("🔍 جزئیات خطا"):
                st.code(str(e))

# ────────────────────────────────────────────────
# 📊 بخش ۵: هیتمپ تولید (ویژگی خفن جدید)
# ────────────────────────────────────────────────
st.header("🔥 هیتمپ تولید روزانه")
st.markdown("---")

# ایجاد هیتمپ
df_heatmap = df_company.copy()
df_heatmap['روز_ماه'] = df_heatmap['روز']
df_heatmap['ماه_نام'] = df_heatmap['ماه'].map(PERSIAN_MONTHS)

pivot_data = df_heatmap.pivot_table(
    values='توليد',
    index='ماه_نام',
    columns='روز_ماه',
    aggfunc='sum',
    fill_value=0
)

# مرتب‌سازی ماه‌ها به ترتیب فارسی
month_order = list(PERSIAN_MONTHS.values())
pivot_data = pivot_data.reindex([m for m in month_order if m in pivot_data.index])

fig_heatmap = go.Figure(data=go.Heatmap(
    z=pivot_data.values,
    x=pivot_data.columns.astype(str),
    y=pivot_data.index,
    colorscale='YlGnBu',
    hoverongaps=False,
    hovertemplate='ماه: %{y}<br>روز: %{x}<br>تولید: %{z:,.0f}<extra></extra>'
))

fig_heatmap.update_layout(
    title='📊 الگوی تولید روزانه در ماه‌های مختلف',
    xaxis_title='روز ماه',
    yaxis_title='ماه',
    height=400
)

st.plotly_chart(fig_heatmap, use_container_width=True)

# ────────────────────────────────────────────────
# 🎁 بخش ۶: پیشنهادات هوشمند (ویژگی خفن جدید)
# ────────────────────────────────────────────────
st.header("💡 پیشنهادات هوشمند سیستم")
st.markdown("---")

col_rec1, col_rec2, col_rec3 = st.columns(3)

with col_rec1:
    # تحلیل بهترین ماه
    best_month = monthly_company.loc[monthly_company['توليد'].idxmax()]
    st.success(f"""
    🏆 **بهترین عملکرد:**
    
    ماه **{best_month['ماه_نام']}** با تولید 
    **{best_month['توليد']:,.0f}** واحد
    
    ✅ این الگو را تکرار کنید!
    """)

with col_rec2:
    # تحلیل بیشترین توقف
    if not downtime_df.empty:
        worst_stop = downtime_df.iloc[0]
        st.warning(f"""
        ⚠️ **بیشترین اتلاف:**
        
        **{worst_stop['نوع توقف']}**
        
        {worst_stop['مدت (دقیقه)']:,.0f} دقیقه 
        ({worst_stop['درصد']:.1f}٪)
        
        🔧 اولویت بهبود!
        """)

with col_rec3:
    # تحلیل راندمان
    if avg_eff < 70:
        st.error(f"""
        📉 **هشدار راندمان:**
        
        راندمان فعلی: **{avg_eff:.1f}٪**
        
        🎯 هدف: ۸۵٪
        
        ⚡ نیاز به اقدام فوری!
        """)
    elif avg_eff < 85:
        st.info(f"""
        📊 **وضعیت متوسط:**
        
        راندمان فعلی: **{avg_eff:.1f}٪**
        
        🎯 هدف: ۸۵٪
        
        💪 قابل بهبود!
        """)
    else:
        st.success(f"""
        ✅ **عملکرد عالی:**
        
        راندمان فعلی: **{avg_eff:.1f}٪**
        
        🎯 هدف: ۸۵٪
        
        🌟 ادامه دهید!
        """)

# ────────────────────────────────────────────────
# فوتر
# ────────────────────────────────────────────────
st.divider()
st.caption(f"""
    🏭 سیستم هوشمند مانیتورینگ خط تولید | 
    🔄 آخرین به‌روزرسانی: {datetime.now().strftime('%Y/%m/%d %H:%M:%S')} | 
    💡 نسخه ۲.۰ - با قابلیت‌های پیشرفته تحلیل
""")

# ────────────────────────────────────────────────
# مدیریت خطاهای کلی
# ────────────────────────────────────────────────
try:
    pass
except Exception as e:
    st.error(f"⚠️ خطای غیرمنتظره: {str(e)}")
    st.info("💡 پیشنهاد: صفحه را رفرش کنید (Ctrl+R)")