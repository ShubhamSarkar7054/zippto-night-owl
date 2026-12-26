import pandas as pd, plotly.express as px, streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
s = pd.read_csv("sales (3).csv")
cost = pd.read_csv("store_cost.csv")
exp = pd.read_csv("experiment.csv")
audit = pd.read_csv("audit.csv")
st.title("Zippto Night Owl: do late-night orders make money?")
st.caption("Delivered orders since 28 Sep 2026 (IST). Night = 00:00 to 04:00.")
cities = st.sidebar.multiselect("City", sorted(s.city.unique()), sorted(s.city.unique()))
s, cost = s[s.city.isin(cities)], cost[cost.city.isin(cities)]
if s.empty:
    st.stop()

# Total first, divide after: never average averages
t = s.groupby("period")[["orders", "gmv", "refund", "margin", "on_time"]].sum()
store = cost.cost.sum()
t.loc["night", "margin"] -= store
night, day = t.loc["night"], t.loc["day"]

a, b, c, d = st.columns(4)
a.metric("Orders", f"{t.orders.sum():,.0f}")
b.metric("Net GMV (₹)", f"{(t.gmv - t.refund).sum():,.0f}")
c.metric("Night margin / order (₹)", f"{night.margin / night.orders:,.2f}")
d.metric("Day margin / order (₹)", f"{day.margin / day.orders:,.2f}")

money, habit, ops, trust = st.tabs(["Money", "Habit", "Operations", "Data audit"])
with money:
    m = s[s.period == "night"].groupby("city")[["margin", "orders"]].sum().join(cost.set_index("city"))
    m["margin_per_order"] = (m.margin - m.cost) / m.orders
    st.plotly_chart(px.bar(m.reset_index(), x="city", y="margin_per_order", title="Night margin per order by city"))
    h = s.groupby(["hr", "city"])[["margin", "orders"]].sum().reset_index()
    h["v"] = h.margin / h.orders
    st.plotly_chart(px.line(h, x="hr", y="v", color="city", title="Margin per order by hour (before night store cost)"))
    fee = st.slider("What if each night order paid this much extra? (₹)", 0, 100, 0)
    st.metric("Night margin / order after change (₹)", f"{night.margin / night.orders + fee:,.2f}")
    st.caption("Assumes order volume stays the same, which is optimistic.")
    st.write(f"Break-even needs about ₹{max(0, -night.margin / night.orders):,.2f} more per night order.")
with habit:
    st.plotly_chart(px.bar(exp, x="g", y="per_user", title="Night orders per assigned user (all cities)"))
    st.dataframe(exp, hide_index=True)
    st.caption("The experiment tests free delivery, not whether night delivery itself builds a habit.")
with ops:
    rates = pd.DataFrame({"On-time %": 100 * t.on_time / t.orders, "Refund %": 100 * t.refund / t.gmv})
    st.dataframe(rates.round(2))
with trust:
    st.write("How raw rows became delivered orders (all 16 weeks, all cities)")
    st.dataframe(audit, hide_index=True)
