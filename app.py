import streamlit as st
import plotly.express as px
import os 

from dotenv import load_dotenv 
from database import Database
from queries import Queries
from analytics import Analytics

load_dotenv()

def main():

    st.set_page_config(
        page_title="Amazon Return Service",
        layout="wide"
    )

    st.title("Amazon Online Return Service")
    st.caption("IE 6700 | Group 3 | Analytics Application")

    # Database configuration sidebar
    with st.sidebar:

        st.header("Database Configuration")

        st.caption(
            "Enter your MySQL server credentials."
        )

        with st.form("database_config"):

            host = st.text_input(
                "Host / IP Address",
                value=os.getenv("DB_HOST", "127.0.0.1")
            )

            port = st.number_input(
                "Port",
                min_value=1,
                max_value=65535,
                value=int(os.getenv("DB_PORT", "3306")),
                step=1 
            )

            user = st.text_input(
                "Username",
                value=os.getenv("DB_USER", "root")
            )

            password = st.text_input(
                "Password",
                type="password"
            )

            database = st.text_input(
                "Database Name",
                value=os.getenv(
                    "DB_NAME",
                    "AmazonReturnService"
                )
            )

            use_saved_password = st.checkbox(
                "Use password from local .env file",
                value=bool(os.getenv("DB_PASSWORD"))
            )

            connect_button = st.form_submit_button(
                "Connect to Database"
            )

        if connect_button:

            st.session_state["db_config"] = {
                "host": host,
                "port": int(port),
                "user": user,
                "password": (
                    os.getenv("DB_PASSWORD", "")
                    if use_saved_password 
                    else password 
                ),
                "database": database 
            }

    if "db_config" not in st.session_state:

        st.info(
            "Configure your database connection "
            "using the sidebar to begin."
        )

        return

    db = Database(
        **st.session_state["db_config"]
    )

    # Retrieve data from MySQL
    try:
        db.connect()

        return_reasons = db.execute_query(
            Queries.RETURN_REASONS 
        )

        warehouse_intake = db.execute_query(
            Queries.WAREHOUSE_INTAKE 
        )

        top_customers = db.execute_query(
            Queries.TOP_CUSTOMERS
        )

        st.success(f"Connected to MySQL | "
                   f"Databse: {st.session_state['db_config']['database']} | "
                   f"3 SQL queries executed successfully")

    except Exception as error:
        st.error(f"Database error: {error}")
        return

    finally:
        db.disconnect()

    # Perform descriptive analytics
    reason_stats = Analytics.analyze_return_reasons(
        return_reasons
    )

    warehouse_stats = Analytics.analyze_warehouse_intake(
        warehouse_intake 
    )

    customer_stats = Analytics.analyze_top_customers(
        top_customers 
    )

    # Create dashboard tabs
    tab1, tab2, tab3 = st.tabs([
        "Return Reasons",
        "Warehouse Intake",
        "Top Customers"
    ])

    # ==============================================================
    # Tab 1: Return Reason Analysis
    # ==============================================================

    with tab1:

        st.header("Return Reason Analytics")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Return Item Records",
            int(reason_stats["total_items"])
        )

        col2.metric(
            "Total Units Returned",
            int(reason_stats["total_quantity"])
        )

        col3.metric(
            "Most Common Return Reason",
            reason_stats["most_common_reason"]
        )

        fig = px.pie(
            reason_stats["data"],
            names="ReturnReason",
            values="ItemCount",
            title="Return Reason Distribution",
            hole=0.4
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Return Reason Statistics")

        st.dataframe(
            reason_stats["data"],
            hide_index=True 
        )

        with st.expander("View SQL Query"):
            st.code(
                Queries.RETURN_REASONS,
                language="sql"
            )

    # ==============================================================
    # Tab 2: Warehouse Intake Analysis
    # ==============================================================

    with tab2:

        st.header("Warehouse Intake Analysis")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Busiest Warehouse",
            str(warehouse_stats["busiest_warehouse"])
        )

        col2.metric(
            "Maximum Intake",
            int(warehouse_stats["maximum_intake"])
        )

        col3.metric(
            "Average Intake",
            f"{warehouse_stats['average_intake']:.2f}"
        )

        warehouse_chart = warehouse_intake.copy()

        warehouse_chart["WarehouseID"] = (
            warehouse_chart["WarehouseID"].astype(str)
        )

        fig = px.bar(
            warehouse_chart,
            x="WarehouseID",
            y="ItemCount",
            color="ReturnReason",
            title="Warehouse Intake by Return Reason",
            barmode="stack"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Warehouse Intake Totals")

        st.dataframe(
            warehouse_stats["data"],
            hide_index=True     
        )

        with st.expander("View SQL Query"):
            st.code(
                Queries.WAREHOUSE_INTAKE,
                language="sql"
            )

    # ==============================================================
    # Tab 3: Customer Return Analysis
    # ==============================================================

    with tab3:

        st.header("Customer Return Analysis")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Top Customer",
            customer_stats["top_customer"]
        )

        col2.metric(
            "Maximum Return Orders",
            int(customer_stats["maximum_orders"])
        )

        col3.metric(
            "Average Orders Among Top 10",
            f"{customer_stats['average_orders']:.2f}"
        )

        fig = px.bar(
            top_customers,
            x="OrderCount",
            y="CustomerName",
            orientation="h",
            title="Top 10 Customers by Return Order",
            hover_data=["CustomerID"],
            text="OrderCount"
        )

        fig.update_yaxes(
            autorange="reversed"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Customer Return Statistics")

        st.dataframe(
            customer_stats["data"],
            hide_index=True 
        )

        st.write(
            "Total orders among top 10 customers:",
            int(customer_stats["total_orders"])
        )

        with st.expander("View SQL Query"):
            st.code(
                Queries.TOP_CUSTOMERS,
                language="sql"
            )

if __name__ == "__main__":
    main()