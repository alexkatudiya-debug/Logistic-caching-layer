
import time
import pandas as pd
import streamlit as st
from cache_layer import get_cache, cached

st.set_page_config(
    page_title="Logistics Caching Layer",
    page_icon="🚚",
    layout="wide"
)

st.title("🚚 Logistics Caching Layer")
st.caption("Stage 3 | Last-Mile Delivery Management")

# Sample delivery records
def seed_deliveries():
    return [
        {"id": "DLV-1001", "customer": "Aarav Shah",
         "area": "Adajan", "status": "Out for delivery",
         "eta": "11:30 AM"},
        {"id": "DLV-1002", "customer": "Diya Patel",
         "area": "Vesu", "status": "Delivered",
         "eta": "10:15 AM"},
        {"id": "DLV-1003", "customer": "Rohan Mehta",
         "area": "Piplod", "status": "Pending",
         "eta": "12:10 PM"}
    ]

if "deliveries" not in st.session_state:
    st.session_state.deliveries = seed_deliveries()

cache = get_cache()

# Cached delivery data
@cached(ttl=60, tags=["deliveries"])

@cached(ttl=60, tags=["deliveries"])
def load_deliveries():

    time.sleep(1)

    columns = [
        "id",
        "customer",
        "area",
        "status",
        "eta"
    ]

    return pd.DataFrame(
        st.session_state.deliveries,
        columns=columns
    )

def load_summary():

    deliveries = st.session_state.deliveries

    if not deliveries:
        return {
            "total": 0,
            "delivered": 0,
            "pending": 0,
            "out": 0
        }

    df = pd.DataFrame(deliveries)

    return {
        "total": len(df),
        "delivered": int(
            (df["status"] == "Delivered").sum()
        ),
        "pending": int(
            (df["status"] == "Pending").sum()
        ),
        "out": int(
            (df["status"] == "Out for delivery").sum()
        )
    }

def invalidate_cache():
    cache.invalidate_tag("deliveries")
    cache.invalidate_tag("summary")

# Sidebar
st.sidebar.title("⚙️ Admin Panel")
st.sidebar.write("Cache:", cache.backend_name)

if st.sidebar.button("Clear Cache"):
    cache.clear()
    st.sidebar.success("Cache cleared!")

# Dashboard
st.header("📊 Delivery Dashboard")

summary = load_summary()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Deliveries", summary["total"])
c2.metric("Delivered", summary["delivered"])
c3.metric("Pending", summary["pending"])
c4.metric("Out for Delivery", summary["out"])

# Delivery table
st.subheader("📦 All Deliveries")
df = load_deliveries()
st.dataframe(df, use_container_width=True, hide_index=True)

# Add delivery
st.divider()
st.subheader("➕ Add New Delivery")

with st.form("add_delivery"):
    customer = st.text_input("Customer Name")
    area = st.text_input("Delivery Area")
    eta = st.text_input("Estimated Delivery Time")
    status = st.selectbox(
        "Status",
        ["Pending", "Out for delivery", "Delivered"]
    )

    add = st.form_submit_button("Add Delivery")

    if add:
        if customer.strip() and area.strip() and eta.strip():
            new_id = f"DLV-{int(time.time())}"
            st.session_state.deliveries.append({
                "id": new_id,
                "customer": customer.strip(),
                "area": area.strip(),
                "status": status,
                "eta": eta.strip()
            })
            invalidate_cache()
            st.success("New delivery added!")
            st.rerun()
        else:
            st.error("Please fill all fields.")

# Update delivery
st.divider()
st.subheader("✏️ Update Delivery")

if st.session_state.deliveries:
    ids = [d["id"] for d in st.session_state.deliveries]

    selected_id = st.selectbox(
        "Select Delivery ID to Update",
        ids,
        key="update_id"
    )

    selected = next(
        d for d in st.session_state.deliveries
        if d["id"] == selected_id
    )

    with st.form("update_delivery"):
        new_status = st.selectbox(
            "Update Status",
            ["Pending", "Out for delivery", "Delivered"],
            index=[
                "Pending", "Out for delivery", "Delivered"
            ].index(selected["status"])
        )

        new_eta = st.text_input(
            "Update ETA",
            value=selected["eta"]
        )

        update = st.form_submit_button("Save Changes")

        if update:
            selected["status"] = new_status
            selected["eta"] = new_eta
            invalidate_cache()
            st.success("Delivery updated successfully!")
            st.rerun()

# Delete delivery
st.divider()
st.subheader("🗑️ Delete Delivery")

if st.session_state.deliveries:
    delete_id = st.selectbox(
        "Select Delivery ID to Delete",
        [d["id"] for d in st.session_state.deliveries],
        key="delete_id"
    )

    confirm = st.checkbox(
        "I confirm that I want to delete this delivery."
    )

    if st.button("Delete Delivery", type="primary"):
        if confirm:
            st.session_state.deliveries = [
                d for d in st.session_state.deliveries
                if d["id"] != delete_id
            ]
            invalidate_cache()
            st.success("Delivery deleted successfully!")
            st.rerun()
        else:
            st.warning("Please confirm before deleting.")

else:
    st.info("No delivery records available.")

# Cache statistics
st.divider()
st.subheader("⚡ Cache Performance")

stats = cache.stats()

a, b, c = st.columns(3)
a.metric("Cache Hits", stats["hits"])
b.metric("Cache Misses", stats["misses"])
c.metric("Hit Rate", f'{stats["hit_rate"]:.1f}%')

st.json(stats)

st.caption(
    "Caching uses TTL and tag-based invalidation. "
    "Redis can be configured for production deployment."
)
