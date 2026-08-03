# from flask import Flask, render_template
# import sqlite3
# import pandas as pd
from flask import Flask, render_template, request
import sqlite3
import pandas as pd

app = Flask(__name__)

DATABASE = "database/customer_churn.db"


# --------------------------
# Helper Function
# --------------------------
def run_query(query):
    conn = sqlite3.connect(DATABASE)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# --------------------------
# Chart Data
# --------------------------
def get_contract_data():

    query = """
    SELECT
        contract,
        COUNT(*) AS total
    FROM subscriptions
    GROUP BY contract
    ORDER BY total DESC;
    """

    df = run_query(query)

    return df["contract"].tolist(), df["total"].tolist()


def get_payment_data():

    query = """
    SELECT
        payment_method,
        ROUND(SUM(total_charges),2) AS revenue
    FROM billing
    GROUP BY payment_method
    ORDER BY revenue DESC;
    """

    df = run_query(query)

    return df["payment_method"].tolist(), df["revenue"].tolist()


# --------------------------
# Dashboard
# --------------------------
@app.route("/")
def dashboard():

    total_customers = run_query(
        "SELECT COUNT(*) AS total FROM customers"
    )["total"][0]

    revenue = run_query(
        "SELECT ROUND(SUM(total_charges),2) AS revenue FROM billing"
    )["revenue"][0]

    avg_bill = run_query(
        "SELECT ROUND(AVG(monthly_charges),2) AS avg_bill FROM billing"
    )["avg_bill"][0]

    churn_rate = run_query("""
        SELECT ROUND(
            100.0 *
            SUM(CASE WHEN churn_status='Yes' THEN 1 ELSE 0 END)
            / COUNT(*), 2
        ) AS churn
        FROM churn
    """)["churn"][0]

    contract_labels, contract_values = get_contract_data()

    payment_labels, payment_values = get_payment_data()

    return render_template(
        "dashboard.html",
        total_customers=total_customers,
        revenue=revenue,
        avg_bill=avg_bill,
        churn_rate=churn_rate,
        contract_labels=contract_labels,
        contract_values=contract_values,
        payment_labels=payment_labels,
        payment_values=payment_values
    )


# --------------------------
# Customers Page
# --------------------------
@app.route("/customers")
def customers():

    query = """
    SELECT

        c.customer_id,

        c.gender,

        s.contract,

        b.monthly_charges,

        ch.churn_status

    FROM customers c

    JOIN subscriptions s
        ON c.customer_id = s.customer_id

    JOIN billing b
        ON c.customer_id = b.customer_id

    JOIN churn ch
        ON c.customer_id = ch.customer_id

    ORDER BY b.monthly_charges DESC;
    """

    customers = run_query(query)

    return render_template(
        "customers.html",
        customers=customers.to_dict(orient="records")
    )


# --------------------------
# Analytics Page
# --------------------------
@app.route("/analytics")
def analytics():

    revenue_by_payment = run_query("""
        SELECT
            payment_method,
            ROUND(SUM(total_charges),2) AS revenue
        FROM billing
        GROUP BY payment_method
        ORDER BY revenue DESC;
    """)

    churn_by_contract = run_query("""
        SELECT
            s.contract,
            COUNT(*) AS churned
        FROM subscriptions s
        JOIN churn c
        ON s.customer_id = c.customer_id
        WHERE c.churn_status = 'Yes'
        GROUP BY s.contract;
    """)

    return render_template(
        "analytics.html",
        payment_labels=revenue_by_payment["payment_method"].tolist(),
        payment_values=revenue_by_payment["revenue"].tolist(),
        contract_labels=churn_by_contract["contract"].tolist(),
        contract_values=churn_by_contract["churned"].tolist()
    )


from flask import request

@app.route("/queries", methods=["GET", "POST"])
def queries():

    sql_queries = {

        "Total Customers":
        """
        SELECT COUNT(*) AS Total_Customers
        FROM customers;
        """,

        "Revenue":
        """
        SELECT
        ROUND(SUM(total_charges),2) AS Revenue
        FROM billing;
        """,

        "Average Monthly Charge":
        """
        SELECT
        ROUND(AVG(monthly_charges),2)
        AS Average_Monthly_Charge
        FROM billing;
        """,

        "Top 10 Highest Paying Customers":
        """
        SELECT
        customer_id,
        total_charges
        FROM billing
        ORDER BY total_charges DESC
        LIMIT 10;
        """,

        "Gender Distribution":
        """
        SELECT
        gender,
        COUNT(*) AS Customers
        FROM customers
        GROUP BY gender;
        """,

        "Contract Distribution":
        """
        SELECT
        contract,
        COUNT(*) AS Customers
        FROM subscriptions
        GROUP BY contract;
        """,

        "Payment Method Revenue":
        """
        SELECT

        payment_method,

        ROUND(SUM(total_charges),2)
        AS Revenue

        FROM billing

        GROUP BY payment_method;

        """,

        "Overall Churn Rate":
        """
        SELECT

        ROUND(

        100.0*

        SUM(

        CASE

        WHEN churn_status='Yes'

        THEN 1

        ELSE 0

        END

        )

        /COUNT(*),2)

        AS Churn_Rate

        FROM churn;

        """
    }

    selected_query = None
    result_table = None

    if request.method == "POST":

        selected_query = request.form["query"]

        df = run_query(sql_queries[selected_query])

        result_table = df.to_html(
            classes="table table-striped table-hover",
            index=False
        )

    return render_template(

        "queries.html",

        queries=list(sql_queries.keys()),

        selected_query=selected_query,

        result_table=result_table

    )
    
    # --------------------------
# About Page
# --------------------------
@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)