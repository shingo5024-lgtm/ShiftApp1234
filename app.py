import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta

# --- 網頁基礎設定 ---
st.set_page_config(page_title="值班請假計算機", page_icon="📅", layout="centered")

# --- 基礎參數與邏輯 ---
SAVE_FILE = "holidays_data.json"
DEFAULT_SETTINGS = {
    "base_date": "2026-01-08",
    "shift_offset_a": 0, "shift_offset_b": 9, "shift_offset_c": 6, "shift_offset_d": 3,
    "holidays": [
        "每年 01-01", "每年 02-28", "每年 04-04", "每年 05-01", 
        "每年 09-28", "每年 10-10", "每年 10-25", "每年 12-25", 
        "2026-02-15", "2026-02-16", "2026-02-17", "2026-06-18", 
        "2026-02-19", "2026-04-05", "2026-06-19", "2026-09-25"
    ]
}

SHIFT_CYCLE = ["一值(1)", "一值(2)", "一值(3)", "空班(1)", "空班(2)", 
               "三值(1)", "三值(2)", "三值(3)", "空班(3)", "二值(1)", "二值(2)", "二值(3)"]

HOURS_WEEKDAY = [9, 9, 9, 0, 0, 8.5, 7, 7, 0, 8, 8, 6.5]
HOURS_HOLIDAY = [8, 8, 8, 0, 0, 8,   7, 7, 0, 8, 8, 6.5]
TIME_LIST = [""] + [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]

def load_settings():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except: return DEFAULT_SETTINGS
    return DEFAULT_SETTINGS

settings = load_settings()

# --- 主畫面：請假計算區 ---
st.title("📅 值班請假時數計算機")

col1, col2 = st.columns(2)
with col1:
    shift_class = st.selectbox("選擇班別", ["A", "B", "C", "D"], index=1)
with col2:
    start_date = st.date_input("請假起始日期", datetime.today())

end_date = st.date_input("請假結束日期", datetime.today())

st.markdown("##### ⏱️ 微調起訖時間 (可不填)")
col3, col4 = st.columns(2)
with col3:
    ft_start = st.selectbox("起：", TIME_LIST, index=0)
with col4:
    ft_end = st.selectbox("訖：", TIME_LIST, index=0)

if st.button("⚡ 執行計算", type="primary", use_container_width=True):
    if start_date > end_date:
        st.error("❌ 結束日期不能早於起始日期！")
    else:
        exact_h = set([h.split()[0] for h in settings["holidays"] if not h.startswith("每年")])
        annual_h = set([h.split()[1] for h in settings["holidays"] if h.startswith("每年")])

        base_date_dt = datetime.strptime(settings["base_date"], "%Y-%m-%d").date()
        offset_dict = {'A': settings["shift_offset_a"], 'B': settings["shift_offset_b"],
                       'C': settings["shift_offset_c"], 'D': settings["shift_offset_d"]}

        current_date = start_date
        total_base_hours = 0.0
        work_days = 0
        holiday_count = 0
        table_data = []

        while current_date <= end_date:
            days_diff = (current_date - base_date_dt).days
            cycle_index = (days_diff + offset_dict[shift_class]) % 12
            daily_shift_name = SHIFT_CYCLE[cycle_index]

            date_str = current_date.strftime("%Y-%m-%d")
            md_str = current_date.strftime("%m-%d")

            if date_str in exact_h or md_str in annual_h:
                date_type = "⚠️國定假日"
                daily_hours = HOURS_HOLIDAY[cycle_index]
                holiday_count += 1
            else:
                date_type = "平日"
                daily_hours = HOURS_WEEKDAY[cycle_index]

            table_data.append({"日期": date_str, "當日班別": daily_shift_name, "屬性": date_type, "工時": f"{daily_hours}h"})
            total_base_hours += daily_hours
            if daily_hours > 0: work_days += 1
            current_date += timedelta(days=1)

        # 網頁版簡化微調邏輯
        ft_hours = 0.0
        if ft_start: ft_hours -= 1 
        if ft_end: ft_hours += 1   
        final_hours = max(0, total_base_hours + ft_hours)

        calc_days = int(final_hours // 8)
        calc_rem_hours = final_hours % 8

        st.markdown("---")
        col_res1, col_res2 = st.columns(2)
        col_res1.metric("上班天數", f"{work_days} 天")
        col_res2.metric("微調時數", f"{ft_hours:+.1f} 時")

        st.success(f"### 實際總上班時數：{calc_days} 天 {calc_rem_hours:g} 時")

        if holiday_count > 0:
            st.error(f"⚠️ 期間內包含國定假日 {holiday_count} 天")

        st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True)

st.caption("版本 V1.0 | Design By 坤池 & 怡萱")
