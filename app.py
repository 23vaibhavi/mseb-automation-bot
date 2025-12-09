import pyodbc
import Main  # Importing main.py
import subprocess
from DBCon import connect_to_db
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# ✅ Helper function to handle NULL values
def safe_value(value):
    return value if value is not None else ""

# ✅ API Route to Fetch Bill Data Based on Date
@app.route('/api/bills', methods=['GET'])
def get_bills():
    selected_date = request.args.get('date')
    
    if not selected_date:
        return jsonify({"error": "Date parameter is required"}), 400

    conn = connect_to_db()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()

        # ✅ Execute Query with the selected date
        cursor.execute("""
            SELECT consumer_number, consumer_name, consumer_address_line_1, consumer_address_line_2, 
                   village, pincode, email, mobile_no, activity, meter_number, seasonal, tarif_code, 
                   tarif_category, connected_load, urban_rural_flag, express_feeder_flag, contract_demand, 
                   feeder_voltage, bill_date, due_date, amount, amount_in_words, date_if_paid_upto, amount_if_paid_upto, 
                   date_if_paid_after, amount_if_paid_after, billed_demand_kva, billed_pf, demand_charges, 
                   wheeling_charges, energy_charges, tod_tariff_ec, fac, electricity_duty, tax_on_sale, 
                   charges_for_excess_demand, debit_bill_adjustment, delayed_payment_charges_rs, 
                   principle_arrears, interest_arrears, prompt_payment_discount_before_PPD,prompt_payment_discount_after_PPD,
                   incremental_consum_rebate_before_PPD,incremental_consum_Rebate_After_PPD,
                   current_KWH,current_KVAH,previous_KWH,previous_KVAH,difference_KWH,difference_KVAH,multiplying_factor_KWH,
                   multiplying_factor_KVAH,consumption_KWH,consumption_KVAH,LT_metering_KWH,LT_metering_KVAH,
                   adjustment_solar_KWH,adjustment_solar_KVAH,assessed_consumption_KWH,assessed_consumption_KVAH,
                   total_consumption_KWH,total_consumption_KVAH, reg_date_time 
            FROM mseb_bill_details 
            WHERE CAST(reg_date_time AS DATE) = ?
        """, (selected_date,))

        # ✅ Convert results to a JSON response
        bills = [
            {desc[0]: safe_value(value) for desc, value in zip(cursor.description, row)}
            for row in cursor.fetchall()
        ]
        # print(bills)
        if not bills:
            return jsonify({"message": "No bills found for the selected date."})

        return jsonify(bills)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

# ✅ Endpoint to Trigger Python Script
@app.route('/fetch_and_store', methods=['GET'])
def fetch_and_store():
    try:
        subprocess.run(["python", "main.py"], check=True)
        return jsonify({"message": "Data fetched and stored successfully"})
    except subprocess.CalledProcessError as e:
        return jsonify({"error": str(e)})

# ✅ Route to Render HTML
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
