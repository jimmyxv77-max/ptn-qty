import math
import streamlit as st

st.set_page_config(
    page_title="Roll Thickness & Coating Length Calculator",
    page_icon=None,
    layout="centered",
)

# Default recommended max net single-side roll thickness R (mm) by plant & polarity
INITIAL_REC_RADIUS_MM = {
    "Plant 3": {
        "Cathode": 172.0,
        "Anode": 175.0,
    },
    "Plant 4": {
        "Cathode": 180.0,
        "Anode": 180.0,
    },
}

I18N = {
    "en": {
        "lang_label": "Language / 语言",
        "title": "Recommended Roll Thickness & Coating Calculator",
        "caption": "R = net single-side roll thickness (excluding core); L_max = (π·D·R + π·R²) / U",
        "sb_header": "Recommended & Fixed Parameters",
        "reel_d": "Core Diameter D (mm)",
        "reel_d_help": "Reel / core diameter D (default 95 mm)",
        "pi_mode": "Pi (π) Value",
        "pi_exact": "Exact math.pi (3.14159...)",
        "pi_314": "Excel fixed 3.14",
        "rec_tbl": "**Recommended Max Net Roll Thickness R (mm, editable)**",
        "reset_rec": "Reset Recommended Values to Default",
        "plant_lbl": "Select Plant",
        "pol_lbl": "Select Polarity",
        "pol_opts": ["Cathode", "Anode"],
        "logic_lbl": "Coating Logic",
        "logic_opts": ["Piece / Intermittent", "Continuous Coating"],
        "cur_r_lbl": "Recommended Max Net Single-Side Thickness R (mm)",
        "rec_r_info": (
            "Recommended max net single-side thickness R: **{r:.1f} mm** ({plant} · {pol} · {logic}) | "
            "Core diameter D: **{d:.1f} mm** (Total OD: {od:.1f} mm)"
        ),
        "input_sec": "Process Inputs",
        "thick_lbl": "Pressing Thickness U (μm)",
        "thick_help": "Pressing electrode thickness U (μm)",
        "piece_len_lbl": "Single Coated Piece Length (m)",
        "piece_len_help": "Length of one coated piece (m) in piece/intermittent mode",
        "cont_note": "Continuous coating mode selected: full L_max is available continuously without piece count limit.",
        "result_sec": "Calculation Results",
        "m_len": "Max Roll Length L_max (m)",
        "m_qty": "Max Coated Pieces",
        "m_qty_sub": "Exact {val:.1f} pcs",
        "m_used": "Occupied Length at Max Pcs (m)",
        "m_rem": "Slack {val:.2f} m",
        "m_cont_len": "Usable Continuous Length (m)",
        "m_cont_sub": "Continuous mode",
        "m_cont_mode": "Coating Mode",
        "m_cont_val": "Continuous",
    },
    "zh": {
        "lang_label": "Language / 语言",
        "title": "推荐净卷厚与涂布计算器",
        "caption": "R 为单边净卷厚（不含卷芯直径 D）；按 L_max = (π·D·R + π·R²) / U 计算最大卷长及涂布结果",
        "sb_header": "推荐与固定参数设置",
        "reel_d": "卷芯直径 D (mm)",
        "reel_d_help": "卷芯直径 D（默认 95 mm）",
        "pi_mode": "圆周率 π 取值",
        "pi_exact": "精确圆周率 math.pi (3.14159...)",
        "pi_314": "Excel 固定值 (3.14)",
        "rec_tbl": "**各厂区/极性默认推荐最大净卷厚 R (mm，支持直接修改)**",
        "reset_rec": "恢复默认推荐值",
        "plant_lbl": "选择厂区",
        "pol_lbl": "选择极性",
        "pol_opts": ["正极", "负极"],
        "logic_lbl": "连涂逻辑选择",
        "logic_opts": ["单片 / 间歇涂布", "连涂"],
        "cur_r_lbl": "推荐最大单边净卷厚 R (mm)",
        "rec_r_info": (
            "当前推荐最大单边净卷厚 R：**{r:.1f} mm**（{plant} · {pol} · {logic}）｜"
            "卷芯直径 D：**{d:.1f} mm**（总外径 {od:.1f} mm）"
        ),
        "input_sec": "输入工艺参数",
        "thick_lbl": "辊压厚度 U (μm)",
        "thick_help": "辊压后极片厚度 U（μm）",
        "piece_len_lbl": "涂布单片极片长度 (m)",
        "piece_len_help": "单片/间歇涂布单张极片长度（m）",
        "cont_note": "当前已选择【连涂】逻辑：整卷 L_max 可作为连续涂布长度使用，不限制单片片数。",
        "result_sec": "计算结果",
        "m_len": "卷最大长度 L_max (m)",
        "m_qty": "涂布极片最大片数 (片)",
        "m_qty_sub": "精确值 {val:.1f} 片",
        "m_used": "满片实际占用长度 (m)",
        "m_rem": "余量 {val:.2f} m",
        "m_cont_len": "可用连涂长度 (m)",
        "m_cont_sub": "连续涂布整卷可用",
        "m_cont_mode": "涂布逻辑",
        "m_cont_val": "连涂",
    },
}

if "rec_radius_map" not in st.session_state:
    st.session_state.rec_radius_map = {
        p: dict(pol_d) for p, pol_d in INITIAL_REC_RADIUS_MM.items()
    }


def _on_sb_change(p_name: str, pol_name: str, w_key: str):
    st.session_state.rec_radius_map[p_name][pol_name] = float(st.session_state[w_key])


def _on_main_change(p_name: str, pol_name: str, w_key: str):
    st.session_state.rec_radius_map[p_name][pol_name] = float(st.session_state[w_key])


with st.sidebar:
    lang = st.radio(
        "Language / 语言",
        options=["en", "zh"],
        format_func=lambda x: "English" if x == "en" else "简体中文",
        index=1,
        horizontal=True,
    )
    t = I18N[lang]

    st.divider()
    st.header(t["sb_header"])
    reel_diameter_mm = st.number_input(
        t["reel_d"],
        min_value=0.0,
        max_value=500.0,
        value=95.0,
        step=1.0,
        help=t["reel_d_help"],
    )
    pi_mode = st.radio(
        t["pi_mode"],
        [t["pi_exact"], t["pi_314"]],
        index=1,
    )
    pi_val = math.pi if pi_mode == t["pi_exact"] else 3.14

    st.markdown(t["rec_tbl"])
    for p_name in ["Plant 3", "Plant 4"]:
        for pol_name in ["Cathode", "Anode"]:
            w_key = f"sb_rec_{p_name}_{pol_name}"
            st.number_input(
                f"{p_name} · {pol_name}",
                min_value=1.0,
                max_value=2000.0,
                value=float(st.session_state.rec_radius_map[p_name][pol_name]),
                step=0.5,
                key=w_key,
                on_change=_on_sb_change,
                args=(p_name, pol_name, w_key),
            )

    if st.button(t["reset_rec"], use_container_width=True):
        st.session_state.rec_radius_map = {
            p: dict(pol_d) for p, pol_d in INITIAL_REC_RADIUS_MM.items()
        }
        for p_name in ["Plant 3", "Plant 4"]:
            for pol_name in ["Cathode", "Anode"]:
                k_sb = f"sb_rec_{p_name}_{pol_name}"
                k_mn = f"main_rec_{p_name}_{pol_name}"
                if k_sb in st.session_state:
                    del st.session_state[k_sb]
                if k_mn in st.session_state:
                    del st.session_state[k_mn]
        st.rerun()

st.title(t["title"])
st.caption(t["caption"])

plant_keys = list(st.session_state.rec_radius_map.keys())
default_plant_idx = plant_keys.index("Plant 4") if "Plant 4" in plant_keys else 0

col_a, col_b, col_c = st.columns(3)
with col_a:
    plant_choice = st.selectbox(t["plant_lbl"], plant_keys, index=default_plant_idx)
with col_b:
    pol_idx = st.selectbox(
        t["pol_lbl"],
        options=[0, 1],
        format_func=lambda i: t["pol_opts"][i],
        index=1,
    )
with col_c:
    logic_idx = st.selectbox(
        t["logic_lbl"],
        options=[0, 1],
        format_func=lambda i: t["logic_opts"][i],
        index=0,
    )

pol_key = "Cathode" if pol_idx == 0 else "Anode"
is_continuous = logic_idx == 1
main_key = f"main_rec_{plant_choice}_{pol_key}"
current_rec_val = float(st.session_state.rec_radius_map[plant_choice][pol_key])

max_radius_mm = float(
    st.number_input(
        t["cur_r_lbl"],
        min_value=1.0,
        max_value=2000.0,
        value=current_rec_val,
        step=0.5,
        key=main_key,
        on_change=_on_main_change,
        args=(plant_choice, pol_key, main_key),
    )
)

st.info(
    t["rec_r_info"].format(
        r=max_radius_mm,
        plant=plant_choice,
        pol=t["pol_opts"][pol_idx],
        logic=t["logic_opts"][logic_idx],
        d=reel_diameter_mm,
        od=reel_diameter_mm + 2 * max_radius_mm,
    )
)

st.divider()
st.subheader(t["input_sec"])

default_thick = 112.0 if pol_key == "Anode" else 95.0
default_plen = 0.963 if pol_key == "Anode" else 0.856

if not is_continuous:
    c1, c2 = st.columns(2)
    with c1:
        pressing_thickness_um = st.number_input(
            t["thick_lbl"],
            min_value=0.1,
            max_value=2000.0,
            value=default_thick,
            step=0.5,
            help=t["thick_help"],
        )
    with c2:
        coated_piece_length_m = st.number_input(
            t["piece_len_lbl"],
            min_value=0.001,
            max_value=10000.0,
            value=default_plen,
            step=0.001,
            format="%.3f",
            help=t["piece_len_help"],
        )
else:
    pressing_thickness_um = st.number_input(
        t["thick_lbl"],
        min_value=0.1,
        max_value=2000.0,
        value=default_thick,
        step=0.5,
        help=t["thick_help"],
    )
    coated_piece_length_m = None
    st.caption(t["cont_note"])

# L_max = (pi * D * R + pi * R^2) / U (R in mm, D in mm, U in um -> L_max in m)
max_roll_length_m = (
    pi_val * reel_diameter_mm * max_radius_mm + pi_val * (max_radius_mm ** 2)
) / pressing_thickness_um

st.divider()
st.subheader(t["result_sec"])

if not is_continuous:
    exact_piece_float = max_roll_length_m / coated_piece_length_m
    max_piece_count = int(math.floor(exact_piece_float))
    actual_max_used_length_m = max_piece_count * coated_piece_length_m
    remaining_length_m = max_roll_length_m - actual_max_used_length_m

    m1, m2, m3 = st.columns(3)
    m1.metric(t["m_len"], f"{max_roll_length_m:.2f} m")
    m2.metric(t["m_qty"], f"{max_piece_count:,}", t["m_qty_sub"].format(val=exact_piece_float))
    m3.metric(
        t["m_used"],
        f"{actual_max_used_length_m:.2f} m",
        t["m_rem"].format(val=remaining_length_m),
    )
else:
    m1, m2, m3 = st.columns(3)
    m1.metric(t["m_len"], f"{max_roll_length_m:.2f} m")
    m2.metric(t["m_cont_len"], f"{max_roll_length_m:.2f} m", t["m_cont_sub"])
    m3.metric(t["m_cont_mode"], t["m_cont_val"])