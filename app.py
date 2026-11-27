
import streamlit as st
import pandas as pd
from datetime import datetime
import os

# =========================
# 1. 網頁基本設定
# =========================

st.set_page_config(
    page_title="班級飲料團購系統",
    page_icon="🧋",
    layout="wide"
)

# =========================
# 2. 網頁標題與樣式
# =========================

st.markdown("""
<style>
.main {
    background-color: #FFF9F0;
}
h1 {
    color: #8B5E3C;
}
h2, h3 {
    color: #A66A43;
}
.stButton>button {
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("🧋 班級飲料團購統計系統")
st.write("歡迎使用！在這裡登記飲料訂單，一起完成班級團購。")

st.divider()

# =========================
# 3. 初始化訂單資料
# =========================

DATA_FILE = "orders.csv"

if "orders" not in st.session_state:
    if os.path.exists(DATA_FILE):
        try:
            st.session_state.orders = pd.read_csv(
                DATA_FILE,
                encoding="utf-8-sig"
            ).to_dict("records")
        except Exception:
            st.session_state.orders = []
    else:
        st.session_state.orders = []

def save_orders():
    df = pd.DataFrame(st.session_state.orders)
    df.to_csv(
        DATA_FILE,
        index=False,
        encoding="utf-8-sig"
    )

# =========================
# 4. 新增訂單
# =========================

st.header("📝 新增飲料訂單")

with st.form("order_form", clear_on_submit=True):

    name = st.text_input("訂購人姓名")

    drink = st.selectbox(
        "選擇飲料",
        [
            "珍珠奶茶",
            "紅茶",
            "綠茶",
            "四季春茶",
            "烏龍茶",
            "青茶拿鐵",
            "冬瓜茶",
            "檸檬紅茶",
            "其他"
        ]
    )

    if drink == "其他":
        drink = st.text_input("請輸入飲料名稱")

    col1, col2 = st.columns(2)

    with col1:
        sugar = st.selectbox(
            "甜度",
            ["正常糖", "少糖", "半糖", "微糖", "無糖"]
        )

    with col2:
        ice = st.selectbox(
            "冰塊",
            ["正常冰", "少冰", "微冰", "去冰", "熱飲"]
        )

    price = st.number_input(
        "飲料金額（元）",
        min_value=0,
        max_value=1000,
        value=50,
        step=5
    )

    submitted = st.form_submit_button(
        "➕ 新增訂單",
        use_container_width=True
    )

    if submitted:
        if not name.strip():
            st.error("請輸入訂購人姓名！")

        elif not drink.strip():
            st.error("請輸入飲料名稱！")

        elif price <= 0:
            st.error("金額必須大於 0 元！")

        else:
            new_order = {
                "姓名": name.strip(),
                "飲料": drink.strip(),
                "甜度": sugar,
                "冰塊": ice,
                "金額": int(price),
                "訂購時間": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            st.session_state.orders.append(new_order)
            save_orders()

            st.success("🎉 訂單新增成功！")
            st.rerun()

st.divider()

# =========================
# 5. 訂單統計
# =========================

st.header("📊 團購統計")

orders = st.session_state.orders

total_cups = len(orders)

total_money = sum(
    order["金額"] for order in orders
)

col1, col2, col3 = st.columns(3)

col1.metric("🥤 總杯數", f"{total_cups} 杯")
col2.metric("💰 總金額", f"${total_money:,}")
col3.metric(
    "👥 訂購人數",
    f"{len(set(o['姓名'] for o in orders))} 人"
)

st.divider()

# =========================
# 6. 訂單明細
# =========================

st.header("📋 訂單明細")

if orders:

    df = pd.DataFrame(orders)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # 每人消費統計
    st.subheader("👤 個人訂購統計")

    personal = df.groupby("姓名").agg(
        訂購杯數=("飲料", "count"),
        消費金額=("金額", "sum")
    ).reset_index()

    st.dataframe(
        personal,
        use_container_width=True,
        hide_index=True
    )

    # 飲料銷售統計
    st.subheader("🧋 飲料品項統計")

    drink_stats = df.groupby("飲料").agg(
        訂購杯數=("飲料", "count"),
        總金額=("金額", "sum")
    ).reset_index()

    st.dataframe(
        drink_stats,
        use_container_width=True,
        hide_index=True
    )

    # 圖表
    st.subheader("📈 飲料訂購數量圖表")

    chart_data = df["飲料"].value_counts()
    st.bar_chart(chart_data)

else:
    st.info("目前還沒有訂單，快來新增第一筆訂單吧！")

st.divider()

# =========================
# 7. 修改及刪除訂單
# =========================

st.header("🛠️ 訂單管理")

if orders:

    selected_index = st.selectbox(
        "選擇要管理的訂單",
        range(len(orders)),
        format_func=lambda i: (
            f"{i+1}. {orders[i]['姓名']} - "
            f"{orders[i]['飲料']}"
        )
    )

    selected_order = orders[selected_index]

    with st.expander("✏️ 修改訂單"):

        edit_name = st.text_input(
            "姓名",
            value=selected_order["姓名"],
            key="edit_name"
        )

        edit_drink = st.text_input(
            "飲料",
            value=selected_order["飲料"],
            key="edit_drink"
        )

        edit_sugar = st.selectbox(
            "甜度",
            ["正常糖", "少糖", "半糖", "微糖", "無糖"],
            index=[
                "正常糖", "少糖", "半糖", "微糖", "無糖"
            ].index(selected_order["甜度"]),
            key="edit_sugar"
        )

        edit_ice = st.selectbox(
            "冰塊",
            ["正常冰", "少冰", "微冰", "去冰", "熱飲"],
            index=[
                "正常冰", "少冰", "微冰", "去冰", "熱飲"
            ].index(selected_order["冰塊"]),
            key="edit_ice"
        )

        edit_price = st.number_input(
            "金額",
            min_value=1,
            max_value=1000,
            value=int(selected_order["金額"]),
            key="edit_price"
        )

        if st.button("儲存修改", use_container_width=True):

            if edit_name.strip() and edit_drink.strip():
                st.session_state.orders[selected_index] = {
                    "姓名": edit_name.strip(),
                    "飲料": edit_drink.strip(),
                    "甜度": edit_sugar,
                    "冰塊": edit_ice,
                    "金額": int(edit_price),
                    "訂購時間": selected_order["訂購時間"]
                }

                save_orders()
                st.success("訂單修改成功！")
                st.rerun()
            else:
                st.error("姓名及飲料名稱不能空白！")

    if st.button("🗑️ 刪除此筆訂單", type="secondary"):

        st.session_state.orders.pop(selected_index)
        save_orders()

        st.success("訂單已刪除！")
        st.rerun()

else:
    st.caption("目前沒有可以管理的訂單。")

st.divider()

# =========================
# 8. 匯出 CSV
# =========================

st.header("📥 下載團購資料")

if orders:

    export_df = pd.DataFrame(orders)

    csv = export_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📄 下載訂單 CSV",
        data=csv,
        file_name="班級飲料團購訂單.csv",
        mime="text/csv",
        use_container_width=True
    )

else:
    st.info("尚無資料可以下載。")

# =========================
# 9. 頁尾
# =========================

st.divider()

st.caption(
    "🧋 班級飲料團購統計系統｜"
    "使用 Python + Streamlit 製作"
)
