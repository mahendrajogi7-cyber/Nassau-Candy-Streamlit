
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px
# Page configuration
st.set_page_config(
    page_title="Nassau Candy Dashboard",
    page_icon="🍬",
    layout="wide"
)

# Dataset location
DATA_FILE = Path(__file__).parent / "Nassau Candy Distributor - Adjusted.csv"

# Dashboard title
st.title("🍬 Nassau Candy Distributor")
st.subheader("Business Performance Dashboard")

st.info(
    "Shipping lead times use simulated adjustments "
    "based on the mentor's 1–2 week average guidance. "
    "Original shipping dates are preserved separately."
)

st.write(
    "Explore sales, products, orders and business performance."
)


# Dataset Upload and Loading

st.markdown("### Dataset")

uploaded_file = st.file_uploader(
    "Upload Adjusted Nassau Candy Dataset",
    type=["csv"],
    help="Upload the adjusted CSV generated using prepare_data.py."
)

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.success("Uploaded dataset loaded successfully!")

    except Exception as error:
        st.error(f"Unable to read uploaded CSV: {error}")
        st.stop()

elif DATA_FILE.exists():
    try:
        df = pd.read_csv(DATA_FILE)
        st.success("Local adjusted dataset loaded successfully!")

    except Exception as error:
        st.error(f"Unable to load dataset: {error}")
        st.stop()

else:
    st.info("Please upload the adjusted CSV dataset to continue.")
    st.stop()


# Check required columns
required_columns = ["Order ID", "Sales", "Gross Profit"]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()


# Load adjusted shipping data for analysis
df["Adjusted Shipping Lead Time"] = pd.to_numeric(
    df["Adjusted Shipping Lead Time"],
    errors="coerce"
)

df["Adjusted Ship Date"] = pd.to_datetime(
    df["Adjusted Ship Date"],
    format="%d-%m-%Y",
    errors="coerce"
)

# Check required columns
required_columns = ["Order ID", "Sales", "Gross Profit"]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

# Convert numeric columns safely
df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
df["Gross Profit"] = pd.to_numeric(
    df["Gross Profit"], errors="coerce"
)


# Factory Mapping

factory_mapping = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar - Scrumdiddlyumptious": "Lot's O' Nuts",

    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",

    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",

    "Everlasting Gobstopper": "Secret Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",

    "Hair Toffee": "The Other Factory",
    "Kazookles": "The Other Factory"
}

# Normalize product names for consistent matching
df["Product Name"] = (
    df["Product Name"]
    .astype("string")
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
    .str.replace(r"\s*-\s*", " - ", regex=True)
)

# Assign factory names
df["Factory Name"] = df["Product Name"].map(factory_mapping)

# Create Factory-to-Customer Shipping Route

df["Shipping Route"] = (
    df["Factory Name"].astype("string").str.strip()
    + " → "
    + df["State/Province"].astype("string").str.strip()
)
# Check whether all products are mapped
unmapped_products = sorted(
    df.loc[
        df["Factory Name"].isna(),
        "Product Name"
    ].dropna().unique().tolist()
)

if unmapped_products:
    st.warning(f"Unmapped products: {unmapped_products}")
else:
    st.success("All products successfully mapped to factories.")

# Sidebar Filters
st.sidebar.title("Dashboard Filters")

filtered_df = df.copy()

filter_columns = [
    "Country/Region",
    "Region",
    "Division",
    "Ship Mode",
    "Factory Name"
]

for column in filter_columns:
    if column in filtered_df.columns:
        options = sorted(
            filtered_df[column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected = st.sidebar.multiselect(
            f"Select {column}",
            options,
            default=options
        )

        filtered_df = filtered_df[
            filtered_df[column].astype(str).isin(selected)
        ]


# KPI Calculations
total_records = len(filtered_df)

unique_orders = filtered_df["Order ID"].nunique()

total_sales = filtered_df["Sales"].sum()

total_profit = filtered_df["Gross Profit"].sum()
average_shipping_lead_time = (
    filtered_df["Adjusted Shipping Lead Time"].mean()
)

# KPI cards
st.markdown("### Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{total_records:,}")
col2.metric("Unique Orders", f"{unique_orders:,}")
col3.metric("Total Sales", f"{total_sales:,.2f}")
col4.metric("Gross Profit", f"{total_profit:,.2f}")
st.markdown("### Shipping Performance")

st.metric(
    "Average Adjusted Shipping Lead Time",
    (
        f"{average_shipping_lead_time:.2f} days"
        if pd.notna(average_shipping_lead_time)
        else "N/A"
    )
)

# Sales and Product Analysis
st.markdown("---")
st.header("Sales & Product Analysis")

if not filtered_df.empty:

    chart_col1, chart_col2 = st.columns(2)

    # Top 10 Products by Sales
    with chart_col1:
        product_sales = (
            filtered_df.groupby("Product Name", as_index=False)["Sales"]
            .sum()
            .nlargest(10, "Sales")
            .sort_values("Sales", ascending=True)
        )

        fig_product = px.bar(
            product_sales,
            x="Sales",
            y="Product Name",
            orientation="h",
            title="Top 10 Products by Sales",
            text="Sales"
        )

        fig_product.update_traces(
            texttemplate="%{x:,.2f}",
            textposition="outside"
        )

        fig_product.update_layout(
            xaxis_title="Total Sales",
            yaxis_title="Product Name"
        )

        st.plotly_chart(fig_product, use_container_width=True)

    # Division-wise Gross Profit
    with chart_col2:
        division_profit = (
            filtered_df.groupby("Division", as_index=False)["Gross Profit"]
            .sum()
        )

        fig_division = px.bar(
            division_profit,
            x="Division",
            y="Gross Profit",
            color="Division",
            title="Division-wise Gross Profit",
            text="Gross Profit"
        )

        fig_division.update_traces(
            texttemplate="%{y:,.2f}",
            textposition="outside"
        )

        fig_division.update_layout(
            xaxis_title="Division",
            yaxis_title="Gross Profit"
        )

        st.plotly_chart(fig_division, use_container_width=True)

else:
    st.warning("No data available for the selected filters.")


# Shipping Mode Performance
st.markdown("---")
st.header("Shipping Mode Performance")

if not filtered_df.empty:

    shipping_performance = (
        filtered_df.groupby("Ship Mode", as_index=False)
        ["Adjusted Shipping Lead Time"]
        .mean()
    )

    shipping_order = [
        "Same Day",
        "First Class",
        "Second Class",
        "Standard Class"
    ]

    fig_shipping = px.bar(
        shipping_performance,
        x="Ship Mode",
        y="Adjusted Shipping Lead Time",
        color="Ship Mode",
        category_orders={"Ship Mode": shipping_order},
        title="Average Adjusted Shipping Lead Time by Ship Mode",
        text="Adjusted Shipping Lead Time"
    )

    fig_shipping.update_traces(
        texttemplate="%{y:.2f} days",
        textposition="outside"
    )

    fig_shipping.update_layout(
        xaxis_title="Shipping Mode",
        yaxis_title="Average Lead Time (Days)",
        showlegend=False
    )

    st.plotly_chart(
        fig_shipping,
        use_container_width=True
    )

else:
    st.warning("No shipping data available.")


# Region-wise Order Analysis
st.markdown("---")
st.header("Region-wise Order Analysis")

if not filtered_df.empty:

    region_orders = (
        filtered_df.groupby("Region", as_index=False)["Order ID"]
        .nunique()
        .rename(columns={"Order ID": "Unique Orders"})
        .sort_values("Unique Orders", ascending=True)
    )

    fig_region = px.bar(
        region_orders,
        x="Unique Orders",
        y="Region",
        orientation="h",
        title="Region-wise Unique Orders",
        text="Unique Orders"
    )

    fig_region.update_traces(
        textposition="outside"
    )

    fig_region.update_layout(
        xaxis_title="Unique Orders",
        yaxis_title="Region"
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )

else:
    st.warning("No regional data available.")


# Division-wise Sales and Profit Analysis
st.markdown("---")
st.header("Division-wise Sales & Profit Analysis")

if not filtered_df.empty:

    division_performance = (
        filtered_df.groupby("Division", as_index=False)
        [["Sales", "Gross Profit"]]
        .sum()
    )

    fig_division = px.bar(
        division_performance,
        x="Division",
        y=["Sales", "Gross Profit"],
        barmode="group",
        title="Division-wise Sales and Gross Profit",
        labels={
            "value": "Amount",
            "variable": "Metric"
        },
        color_discrete_sequence=["#3498DB", "#E67E22"]
    )

    fig_division.update_layout(
        xaxis_title="Division",
        yaxis_title="Amount",
        legend_title="Performance Metric"
    )

    st.plotly_chart(
        fig_division,
        use_container_width=True
    )

else:
    st.warning("No division data available.")


# Factory Performance Analysis
st.markdown("---")
st.header("Factory-wise Performance Analysis")

if not filtered_df.empty:

    factory_performance = (
        filtered_df.groupby("Factory Name", as_index=False)
        .agg({
            "Sales": "sum",
            "Gross Profit": "sum",
            "Units": "sum"
        })
    )

    factory_performance["Gross Profit Margin (%)"] = (
        factory_performance["Gross Profit"]
        / factory_performance["Sales"] * 100
    )

    # Sales and Gross Profit
    fig_factory = px.bar(
        factory_performance,
        x="Factory Name",
        y=["Sales", "Gross Profit"],
        barmode="group",
        title="Factory-wise Sales and Gross Profit",
        labels={
            "value": "Amount",
            "variable": "Metric"
        }
    )

    st.plotly_chart(
        fig_factory,
        use_container_width=True
    )

    # Factory-wise Profit Margin
    fig_margin = px.bar(
        factory_performance.sort_values(
            "Gross Profit Margin (%)",
            ascending=True
        ),
        x="Gross Profit Margin (%)",
        y="Factory Name",
        orientation="h",
        title="Factory-wise Gross Profit Margin",
        text="Gross Profit Margin (%)"
    )

    fig_margin.update_traces(
        texttemplate="%{x:.2f}%",
        textposition="outside"
    )

    st.plotly_chart(
        fig_margin,
        use_container_width=True
    )

    # Factory performance table
    st.subheader("Factory Performance Details")

    st.dataframe(
        factory_performance.round(2),
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning("No factory data available.")


# Top 10 US States by Unique Orders
st.markdown("---")
st.header("Top 10 US States by Order Volume")

us_data = filtered_df[
    filtered_df["Country/Region"] == "United States"
]

if not us_data.empty:

    state_orders = (
        us_data.groupby("State/Province")["Order ID"]
        .nunique()
        .nlargest(10)
        .sort_values(ascending=True)
        .reset_index(name="Unique Orders")
    )

    fig_states = px.bar(
        state_orders,
        x="Unique Orders",
        y="State/Province",
        orientation="h",
        title="Top 10 US States by Unique Orders",
        text="Unique Orders"
    )

    fig_states.update_traces(
        textposition="outside"
    )

    fig_states.update_layout(
        xaxis_title="Unique Orders",
        yaxis_title="US State"
    )

    st.plotly_chart(
        fig_states,
        use_container_width=True
    )

else:
    st.warning(
        "Select United States in the Country/Region filter "
        "to view this chart."
    )


# Top 10 Factory-to-Customer Shipping Routes

st.markdown("---")
st.header("Top 10 Shipping Routes by Unique Orders")

# Focus on United States routes
us_routes = filtered_df[
    filtered_df["Country/Region"] == "United States"
].copy()

if not us_routes.empty:

    route_orders = (
        us_routes.groupby("Shipping Route")["Order ID"]
        .nunique()
        .nlargest(10)
        .sort_values(ascending=True)
        .reset_index(name="Unique Orders")
    )

    fig_routes = px.bar(
        route_orders,
        x="Unique Orders",
        y="Shipping Route",
        orientation="h",
        title="Top 10 Factory-to-Customer Routes",
        text="Unique Orders"
    )

    fig_routes.update_traces(
        textposition="outside"
    )

    fig_routes.update_layout(
        xaxis_title="Unique Orders",
        yaxis_title="Shipping Route"
    )

    st.plotly_chart(
        fig_routes,
        use_container_width=True
    )

    st.subheader("Top 10 Route Details")

    st.dataframe(
        route_orders.sort_values(
            "Unique Orders",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning("Select United States to view shipping routes.")


# Bottom 10 Factory-to-Customer Shipping Routes

st.markdown("---")
st.header("Bottom 10 Shipping Routes by Unique Orders")

us_routes = filtered_df[
    filtered_df["Country/Region"] == "United States"
].copy()

if not us_routes.empty:

    route_counts = (
        us_routes.groupby("Shipping Route")["Order ID"]
        .nunique()
        .reset_index(name="Unique Orders")
    )

    # Sort by lowest order volume
    bottom_routes = (
        route_counts
        .sort_values(
            ["Unique Orders", "Shipping Route"],
            ascending=[True, True]
        )
        .head(10)
    )

    fig_bottom_routes = px.bar(
        bottom_routes.sort_values(
            "Unique Orders",
            ascending=True
        ),
        x="Unique Orders",
        y="Shipping Route",
        orientation="h",
        title="Bottom 10 Factory-to-Customer Routes",
        text="Unique Orders"
    )

    fig_bottom_routes.update_traces(
        textposition="outside"
    )

    fig_bottom_routes.update_layout(
        xaxis_title="Unique Orders",
        yaxis_title="Shipping Route"
    )

    st.plotly_chart(
        fig_bottom_routes,
        use_container_width=True
    )

    st.subheader("Bottom 10 Route Details")

    st.dataframe(
        bottom_routes,
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning("Select United States to view shipping routes.")


# Route-wise Average Adjusted Shipping Lead Time

st.markdown("---")
st.header("Route-wise Shipping Time Analysis")

us_routes = filtered_df[
    filtered_df["Country/Region"] == "United States"
].copy()

if not us_routes.empty:

    route_lead_time = (
        us_routes.groupby("Shipping Route", as_index=False)
        .agg(
            Unique_Orders=("Order ID", "nunique"),
            Average_Lead_Time=(
                "Adjusted Shipping Lead Time", "mean"
            )
        )
    )

    # Select 10 routes with highest adjusted average lead time
    top_slowest_routes = (
        route_lead_time
        .sort_values(
            ["Average_Lead_Time", "Unique_Orders", "Shipping Route"],
            ascending=[False, False, True]
        )
        .head(10)
        .sort_values("Average_Lead_Time", ascending=True)
    )

    fig_route_lead = px.bar(
        top_slowest_routes,
        x="Average_Lead_Time",
        y="Shipping Route",
        orientation="h",
        title="Top 10 Routes by Average Adjusted Shipping Lead Time",
        text="Average_Lead_Time"
    )

    fig_route_lead.update_traces(
        texttemplate="%{x:.2f} days",
        textposition="outside"
    )

    fig_route_lead.update_layout(
        xaxis_title="Average Adjusted Lead Time (Days)",
        yaxis_title="Factory-to-Customer Route"
    )

    st.plotly_chart(
        fig_route_lead,
        use_container_width=True
    )

    st.subheader("Route Shipping Details")

    st.dataframe(
        top_slowest_routes.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Note: Shipping lead times are simulated adjustments, "
        "not actual historical delivery observations."
    )

else:
    st.warning("No US shipping route data available.")


# Original vs Adjusted Shipping Data Comparison

st.markdown("---")
st.header("Original vs Adjusted Shipping Data")

if not filtered_df.empty:

    comparison_df = filtered_df.copy()

    comparison_df["Original Lead Time"] = pd.to_numeric(
        comparison_df["Original Shipping Lead Time"],
        errors="coerce"
    )

    original_avg = comparison_df["Original Lead Time"].mean()
    adjusted_avg = comparison_df["Adjusted Shipping Lead Time"].mean()

    col1, col2 = st.columns(2)

    col1.metric(
        "Original Average Lead Time",
        f"{original_avg:.2f} days"
    )

    col2.metric(
        "Adjusted Average Lead Time",
        f"{adjusted_avg:.2f} days"
    )

    # Compare shipping modes
    mode_comparison = (
        comparison_df.groupby("Ship Mode", as_index=False)
        .agg(
            Original_Average_Days=("Original Lead Time", "mean"),
            Adjusted_Average_Days=(
                "Adjusted Shipping Lead Time", "mean"
            )
        )
    )

    fig_comparison = px.bar(
        mode_comparison,
        x="Ship Mode",
        y=["Original_Average_Days", "Adjusted_Average_Days"],
        barmode="group",
        title="Original vs Adjusted Lead Time by Shipping Mode",
        labels={
            "value": "Average Days",
            "variable": "Dataset"
        }
    )

    st.plotly_chart(
        fig_comparison,
        use_container_width=True
    )

    st.subheader("Shipping Data Comparison Table")

    st.dataframe(
        mode_comparison.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Adjusted lead times are simulated values based on "
        "the proposed shipping-mode assumptions. "
        "They do not represent verified historical delivery times."
    )

else:
    st.warning("No shipping records available for comparison.")

# Dataset preview
st.markdown("---")
st.subheader("Dataset Preview")

st.dataframe(
    filtered_df.head(20),
    use_container_width=True
)

# Dataset information
with st.expander("View Dataset Information"):
    st.write("Total Rows:", df.shape[0])
    st.write("Total Columns:", df.shape[1])
    st.write("Column Names:", df.columns.tolist())
