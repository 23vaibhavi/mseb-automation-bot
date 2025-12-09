import pyodbc
from Config import DB_CONFIG
from DBCon import connect_to_db
from datetime import datetime

def save_bill_data(data):
    """Save extracted bill details into the `mseb_bill_details` table."""
    conn = connect_to_db()
    if not conn:
        return

    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO mseb_bill_details (
        consumer_number, consumer_name, consumer_address_line_1, consumer_address_line_2, 
        village, pincode, email, mobile_no, activity, meter_number, seasonal, tarif_code, 
        tarif_category, connected_load, urban_rural_flag, express_feeder_flag, contract_demand, 
        feeder_voltage, bill_date, due_date, amount, amount_in_words, date_if_paid_upto, amount_if_paid_upto, 
        date_if_paid_after, amount_if_paid_after, billed_demand_kva, billed_pf, demand_charges, 
        wheeling_charges, energy_charges, tod_tariff_ec, fac, electricity_duty, tax_on_sale, 
        charges_for_excess_demand, debit_bill_adjustment, delayed_payment_charges_rs, 
        principle_arrears, interest_arrears,prompt_payment_discount_before_PPD,prompt_payment_discount_after_PPD,
        incremental_consum_rebate_before_PPD,incremental_consum_Rebate_After_PPD,
        current_KWH,current_KVAH,previous_KWH,previous_KVAH,difference_KWH,difference_KVAH,multiplying_factor_KWH,
        multiplying_factor_KVAH,consumption_KWH,consumption_KVAH,LT_metering_KWH,LT_metering_KVAH,
        adjustment_solar_KWH,adjustment_solar_KVAH,assessed_consumption_KWH,assessed_consumption_KVAH,
        total_consumption_KWH,total_consumption_KVAH, reg_date_time
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 
    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
    ?, ?, ?, ?, ?, ?, ?, GETDATE());
    """, (
        data.get("consumer_number"), data.get("consumer_name"), data.get("consumer_address_line_1"), 
        data.get("consumer_address_line_2"), data.get("village"), data.get("pincode"), data.get("email"), 
        data.get("mobile_no"), data.get("activity"), data.get("meter_number"), data.get("seasonal"), 
        data.get("tarif_code"), data.get("tarif_category"), data.get("connected_load"), 
        data.get("urban_rural_flag"), data.get("express_feeder_flag"), data.get("contract_demand"), 
        data.get("feeder_voltage"), 
        convert_date(data.get("bill_date")),  
        convert_date(data.get("due_date")),
        data.get("amount"), 
        data.get("amount_in_words"),
        convert_date(data.get("date_if_paid_upto")),
        data.get("amount_if_paid_upto"), 
        convert_date(data.get("date_if_paid_after")),
        data.get("amount_if_paid_after"), 
        data.get("billed_demand_kva"), data.get("billed_pf"), 
        data.get("demand_charges"), data.get("wheeling_charges"), data.get("energy_charges"), 
        data.get("tod_tariff_ec"), data.get("fac"), data.get("electricity_duty"), data.get("tax_on_sale"), 
        data.get("charges_for_excess_demand"), data.get("debit_bill_adjustment"), 
        data.get("delayed_payment_charges_rs"), data.get("principle_arrears"), data.get("interest_arrears"),
        data.get("prompt_payment_discount_before_PPD"), data.get("prompt_payment_discount_after_PPD"),
        data.get("incremental_consum_rebate_before_PPD"), data.get("incremental_consum_Rebate_After_PPD"),
        data.get("current_KWH"), data.get("current_KVAH"), data.get("previous_KWH"), data.get("previous_KVAH"),
        data.get("difference_KWH"), data.get("difference_KVAH"), data.get("multiplying_factor_KWH"),
        data.get("multiplying_factor_KVAH"), data.get("consumption_KWH"), data.get("consumption_KVAH"),
        data.get("LT_metering_KWH"), data.get("LT_metering_KVAH"), data.get("adjustment_solar_KWH"),
        data.get("adjustment_solar_KVAH"), data.get("assessed_consumption_KWH"),
        data.get("assessed_consumption_KVAH"), data.get("total_consumption_KWH"), data.get("total_consumption_KVAH")
    ))
    conn.commit()
    conn.close()
    print("✅ Bill data inserted successfully!")
def convert_date(date_str):
    """Convert various date strings to SQL Server format (YYYY-MM-DD)"""
    if date_str:
        date_formats = ["%d/%m/%Y", "%d-%m-%Y", "%d-%b-%y"]  # Added DD-MMM-YY
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue
        print(f"⚠️ Invalid date format: {date_str}")
    return None


