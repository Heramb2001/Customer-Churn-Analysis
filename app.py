import streamlit as st
import pandas as pd

# ==============================
# PAGE NAVIGATION
# ==============================

if "page" not in st.session_state:
    st.session_state.page = "dq"

# ==============================
# PAGE 1 - DATA QUALITY CHECKER
# ==============================

if st.session_state.page == "dq":

    # 1. App Interface
    st.title("🛡️ Targeted Data Quality Checker")
    st.write("Upload a CSV file, pick a column, and choose your check.")

    # Navigation Button
    if st.button("➡️ Go To Analysis Dashboard"):
        st.session_state.page = "analysis"
        st.rerun()

    # 2. File Upload
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded_file is not None:

        if uploaded_file.type == "text/csv":
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.success("File uploaded successfully!")

        # Show data preview
        st.subheader("📋 Data Preview")
        st.dataframe(df.head())

        st.subheader("⚙️ Agent Configuration")

        # Column Selection Dropdown
        selected_column = st.selectbox(
            "1. Choose a column to analyze:",
            df.columns
        )

        # Check Selection Dropdown
        check_option = st.selectbox(
            "2. Which check would you like to run?",
            [
                "Select a check...",
                "Check Missing Values",
                "Check Duplicate Rows",
                "Check Data Type"
            ]
        )

        # Missing Values Check
        if check_option == "Check Missing Values":

            st.subheader(
                f"🔍 Missing Values Result for '{selected_column}'"
            )

            missing_count = df[selected_column].isnull().sum()

            if missing_count == 0:
                st.success(
                    f"🎉 Perfect! No missing values found in the '{selected_column}' column."
                )

            else:
                st.warning(
                    f"⚠️ Column '{selected_column}' has {missing_count} missing value(s)."
                )

                missing_rows = df[df[selected_column].isnull()]
                st.dataframe(missing_rows)

        # Duplicate Rows Check


        elif check_option == "Check Duplicate Rows":
            st.subheader("👯 Duplicate Rows Result (Whole Sheet)")
            # Note: Duplicates check the entire row structure rather than a single column
            duplicate_count = df.duplicated().sum()
            
            if duplicate_count == 0:
                st.success("🎉 No duplicate rows found in the file!")
            else:
                st.warning(f"⚠️ Found {duplicate_count} exact duplicate row(s) in your data.")
                st.dataframe(df[df.duplicated()])

        elif check_option == "Check Data Type":
            st.subheader(f"📊 Data Type Result for '{selected_column}'")
            
            # Check type for the single chosen column
            raw_type = str(df[selected_column].dtype)
            
            # Simplify the type name for the user
            if "object" in raw_type:
                readable_type = "Text / Words"
            elif "int" in raw_type:
                readable_type = "Integer (Whole Number)"
            elif "float" in raw_type:
                readable_type = "Decimal Number"
            elif "datetime" in raw_type:
                readable_type = "Date / Time"
            else:
                readable_type = raw_type
                
            st.info(f"🔹 Column '{selected_column}' is recognized as: **{readable_type}**")
    
elif st.session_state.page == "analysis":

    import numpy as np

    st.title("📊 Customer Churn Analysis Dashboard")

    if st.button("⬅️ Back To Data Quality Checker"):
        st.session_state.page = "dq"
        st.rerun()

    st.write("Upload Customer Churn Excel Workbook")

    uploaded_churn_file = st.file_uploader(
        "Upload Churn Dataset",
        type=["xlsx"],
        key="churn_file"
    )

    if uploaded_churn_file is not None:

        # Read all sheets
        customer_df = pd.read_excel(
            uploaded_churn_file,
            sheet_name="db_customer"
        )

        subscription_df = pd.read_excel(
            uploaded_churn_file,
            sheet_name="db_subscription"
        )

        support_df = pd.read_excel(
            uploaded_churn_file,
            sheet_name="db_support"
        )

        # Clean support table
        support_df = support_df.drop_duplicates(
            subset=["customerid"],
            keep="last"
        )

        # Merge all tables
        df = (
            subscription_df
            .merge(customer_df, on="customerid", how="left")
            .merge(support_df, on="customerid", how="left")
        )

        # Create churn flag
        df["churn_flag"] = (
            df["cancellation_date"]
            .notna()
            .astype(int)
        )

        # Dashboard Preview
        st.subheader("📋 Merged Dataset Preview")
        st.dataframe(df.head())

        # =======================
        # KPI Metrics
        # =======================

        churn_rate = df["churn_flag"].mean() * 100
        retention_rate = 100 - churn_rate
        arpu = df["monthly_charges"].mean()

        revenue_at_risk = df.loc[
            df["churn_flag"] == 1,
            "monthly_charges"
        ].sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Churn Rate",
            f"{churn_rate:.2f}%"
        )

        col2.metric(
            "Retention Rate",
            f"{retention_rate:.2f}%"
        )

        col3.metric(
            "ARPU",
            f"{arpu:.2f}"
        )

        col4.metric(
            "Revenue At Risk",
            f"{revenue_at_risk:.2f}"
        )

        # =======================
        # Churn by Plan Type
        # =======================

        st.subheader("📈 Churn Rate by Plan Type")

        churn_by_plan = (
            df.groupby("plan_type")["churn_flag"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )

        st.bar_chart(churn_by_plan)

        # =======================
        # Churn by State
        # =======================

        st.subheader("🌍 Churn Rate by State")

        churn_by_state = (
            df.groupby("state")["churn_flag"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )

        st.bar_chart(churn_by_state)

        # =======================
        # Churn Risk Categories
        # =======================

        conditions = [
            (df["churn_score"] < 50),
            ((df["churn_score"] >= 50) &
             (df["churn_score"] < 70)),
            (df["churn_score"] >= 70)
        ]

        choices = [
            "Low",
            "Medium",
            "High"
        ]

        df["churn_risk"] = np.select(
            conditions,
            choices,
            default="Unknown"
        )

        st.subheader("⚠️ Churn Risk Distribution")

        risk_counts = df["churn_risk"].value_counts()

        st.bar_chart(risk_counts)

        # =======================
        # Customer Details
        # =======================

        st.subheader("📋 Complete Customer Dataset")

        st.dataframe(df)

    else:
        st.info("Please upload the churn Excel workbook.")