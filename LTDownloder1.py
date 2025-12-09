import time
import io 
import requests
import re
import pdfplumber
from bs4 import BeautifulSoup  
from SaveDetails import save_bill_data
from selenium.webdriver.common.by import By
from decimal import Decimal, InvalidOperation
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
def fetch_pdf_url_490018589203(driver):
    """Extracts bill data directly from the HTML page."""
    try:
        print("🔍 Locating the 'View Bill' button...")
        view_bill_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "grdCustList_ctl02_viewHTMLBill"))
        )
        view_bill_button.click()
        print("✅ Clicked 'View Bill' button!")

        print("⏳ Waiting for the bill content to load...")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "HTEnergyBillForm"))
        )

        print("📄 Extracting bill text from the page...")
        bill_div = driver.find_element(By.ID, "HTEnergyBillForm")
        bill_html = bill_div.get_attribute('innerHTML')

        soup = BeautifulSoup(bill_html, "html.parser")
        bill_text = soup.get_text(separator="\n")

        # Extracted lines from the bill text
        extracted_lines = []
        for i, line in enumerate(bill_text.splitlines(), start=1):
            cleaned = line.strip()
            if cleaned:  # Avoid adding empty lines
                extracted_lines.append(cleaned)

        # # Print all the extracted lines
        # print("🔍 Cleaned Bill Text Lines:")
        # for line in extracted_lines:
        #     print(line)

        # Initialize a dictionary for the structured data
        structured_data = {
            "Consumer Number": "", "Consumer Name": "", "Consumer Address Line 1": "", "Consumer Address Line 2": "",
            "Village": "", "Pincode": "", "Email": "acounts@yeshshree.com", "Mobile No": "1234567890", "Bill Date": "",
            "Due Date": "", "Total Current Bill": "", "Amount In Words": "", "If Paid Upto Date": "", "If Paid Upto Amount": "",
            "If Paid After Date": "", "If Paid After Amount": "", "Tariff Code": "", "Tariff Category": "",
            "Meter No": "", "Contract Demand (KVA)": "", "Connected Load (KW)": "", "Urban/Rural": "",
            "Feeder Voltage (KV)": "", "Express Feeder": "", "Seasonal": "", "Activity": "", "Billed PF": "",
            "Billed Demand (KVA)": "", "Demand Charges": "", "Wheeling Charge": "", "Energy Charges": "",
            "TOD Tariff EC": "", "FAC": "", "Electricity Duty": "", "Tax on Sale": "", "Charges For Excess Demand": "",
            "Debit Bill Adjustment": "", "Delay Payment Charges": "", "Principal Arrears": "", "Interest Arrears": "",
            "Prompt Payment Discount Before PPD": "-", "Prompt Payment Discount After PPD": "-",
            "Incremental Consum. Rebate Before PPD": "", "Incremental Consum. Rebate After PPD": "-", "Current KWH": "",
            "Current KVAH": "", "Previous KWH": "", "Previous KVAH": "", "Difference KWH": "", "Difference KVAH": "",
            "Multiplying Factor KWH": "", "Multiplying Factor KVAH": "", "Consumption KWH": "", "Consumption KVAH": "",
            "L.T. Metering KWH": "", "L.T. Metering KVAH": "", "Adjustment KWH": "", "Adjustment KVAH": "",
            "Assessed Consumption KWH": "", "Assessed Consumption KVAH": "", "Total Consumption KWH": "", "Total Consumption KVAH": ""
        }
        for i in range(len(extracted_lines)):
            line = extracted_lines[i].strip()
            if "Consumer No." in line:
                structured_data["Consumer Number"] = extracted_lines[i + 1].strip()
            elif "Consumer Name" in line:
                structured_data["Consumer Name"] = extracted_lines[i + 1].strip()
            elif "Adresss" in line:
                full_address = extracted_lines[i + 1].strip()
                words = full_address.split()
                mid_index = len(words) // 2
                structured_data["Consumer Address Line 1"] = " ".join(words[:mid_index])
                structured_data["Consumer Address Line 2"] = " ".join(words[mid_index:])
            elif "Village" in line:
                structured_data["Village"] = extracted_lines[i - 1].strip()
            elif "Pincode" in line:
                structured_data["Pincode"] = extracted_lines[i + 1].strip()
            elif "BILL DATE" in line:
                structured_data["Bill Date"] = extracted_lines[i + 1].strip()
                structured_data["Total Current Bill"] = extracted_lines[i + 2].strip()
            elif "Amount in Words" in line:
                structured_data["Amount In Words"] = extracted_lines[i + 1].strip() 
            elif "DUE DATE" in line:
                structured_data["Due Date"] = extracted_lines[i + 1].strip()
            elif "IF PAID UPTO" in line:
                structured_data["If Paid Upto Date"] = extracted_lines[i + 1].strip()
                structured_data["If Paid Upto Amount"] = extracted_lines[i + 2].strip()
            elif "IF PAID AFTER" in line:
                structured_data["If Paid After Date"] = extracted_lines[i + 1].strip()
                structured_data["If Paid After Amount"] = extracted_lines[i + 2].strip()
            elif "Activity" in line:
                structured_data["Activity"] = extracted_lines[i + 1].strip()
            elif "Meter No." in line: 
                structured_data["Meter No"] = extracted_lines[i + 1].strip()
            elif "Seasonal" in line:
                structured_data["Seasonal"] = extracted_lines[i + 1].strip()
            elif "Tariff :" in line:
                structured_data["Tariff Code"] = extracted_lines[i + 1].strip()
                structured_data["Tariff Category"] = extracted_lines[i + 2].strip()
            elif "Connected Load (KW)" in line:
                structured_data["Connected Load (KW)"] = extracted_lines[i + 1].strip()
            elif "Urban/Rural Flag" in line:
                structured_data["Urban/Rural"] = extracted_lines[i + 1].strip()
            elif "Express Feeder Flag" in line:
                structured_data["Express Feeder"] = extracted_lines[i + 1].strip()
            elif "Contract Demand (KVA)" in line:
                structured_data["Contract Demand (KVA)"] = extracted_lines[i + 1].strip()
            elif "Feeder Voltage (KV)" in line:
                structured_data["Feeder Voltage (KV)"] = extracted_lines[i + 1].strip()
            elif "KVA (MD)" in line:
                structured_data["Current KWH"] = extracted_lines[i + 3].strip()
                structured_data["Current KVAH"] = extracted_lines[i + 4].strip()

            elif "Previous" in line:
                structured_data["Previous KWH"] = extracted_lines[i + 2].strip()
                structured_data["Previous KVAH"] = extracted_lines[i + 3].strip()
            elif "Difference" in line:
                structured_data["Difference KWH"] = extracted_lines[i + 1].strip()
                structured_data["Difference KVAH"] = extracted_lines[i + 2].strip()
            elif "Multiplying Factor" in line:
                structured_data["Multiplying Factor KWH"] = extracted_lines[i + 1].strip()
                structured_data["Multiplying Factor KVAH"] = extracted_lines[i + 2].strip()
            elif "Consumption" in line:
                if i + 2 < len(extracted_lines):
                    next_line_1 = extracted_lines[i + 1].strip()
                    next_line_2 = extracted_lines[i + 2].strip()
                    if re.match(r'^[\d.]+$', next_line_1):
                        structured_data["Consumption KWH"] = next_line_1
                    if re.match(r'^[\d.]+$', next_line_2):
                        structured_data["Consumption KVAH"] = next_line_2
            elif "LT Metering" in line:
                structured_data["L.T. Metering KWH"] = extracted_lines[i + 1].strip()
                structured_data["L.T. Metering KVAH"] = extracted_lines[i + 2].strip()
                structured_data["Adjustment KWH"] = extracted_lines[i + 8].strip()
                structured_data["Adjustment KVAH"] = extracted_lines[i + 9].strip()
            elif "Assessed Consump" in line:
                structured_data["Assessed Consumption KWH"] = extracted_lines[i + 1].strip()
                structured_data["Assessed Consumption KVAH"] = extracted_lines[i + 2].strip()
            elif "Billed Demand (KVA)" in line:
                structured_data["Billed Demand (KVA)"] = extracted_lines[i + 3].strip()
            elif "Billed P.F." in line:
                structured_data["Billed PF"] = extracted_lines[i + 1].strip()
            elif "Demand Charges" in line:
                structured_data["Demand Charges"] = extracted_lines[i + 1].strip()
            elif "Wheeling Charge @" in line:
                structured_data["Wheeling Charge"] = extracted_lines[i + 2].strip()
            elif "Energy Charges" in line:
                structured_data["Energy Charges"] = extracted_lines[i + 1].strip()
            elif "TOD Tariff EC" in line:
                structured_data["TOD Tariff EC"] = extracted_lines[i + 1].strip()
            elif "FAC" in line:
                structured_data["FAC"] = extracted_lines[i + 3].strip()
            elif "Electricity Duty" in line:
                structured_data["Electricity Duty"] = extracted_lines[i + 3].strip()
            elif "Tax on Sale" in line:
                structured_data["Tax on Sale"] = extracted_lines[i + 3].strip()
            elif "Charges For Excess Demand" in line: 
                structured_data["Charges For Excess Demand"] = extracted_lines[i + 1].strip()
                rebate = extracted_lines[i + 3].strip() + "" + extracted_lines[i + 4].strip()
                structured_data["Incremental Consum. Rebate Before PPD"] = rebate
            elif "Debit Bill Adjustment" in line:
                structured_data["Debit Bill Adjustment"] = extracted_lines[i + 1].strip()
            elif "Principle Arrears" in line:
                structured_data["Principal Arrears"] = extracted_lines[i + 1].strip()
            elif "Interest Arrears" in line:
                structured_data["Interest Arrears"] = extracted_lines[i + 1].strip()
            elif "Delayed Payment Charges Rs." in line:
                structured_data["Delay Payment Charges"] = extracted_lines[i + 1].strip()
        try:
            current_kwh_str = structured_data.get("Current KWH", "0").replace(",", "").strip()
            previous_kwh_str = structured_data.get("Previous KWH", "0").replace(",", "").strip()
            current_kvah_str = structured_data.get("Current KVAH","0").replace(",","").strip()
            previous_kvah_str = structured_data.get("Previous KVAH","0").replace(",", "").strip()
            current_kwh = Decimal(current_kwh_str)
            previous_kwh = Decimal(previous_kwh_str)
            current_kvah = Decimal(current_kvah_str)
            previous_Kvah = Decimal(previous_kvah_str)
            total_consumption_kwh = current_kwh - previous_kwh
            total_consumption_Kvah = current_kvah - previous_Kvah
            structured_data["Total Consumption KWH"] = format(total_consumption_kwh, ".3f")
            structured_data["Total Consumption KVAH"] = format(total_consumption_Kvah, ".3f")
        except (InvalidOperation, ValueError):
            structured_data["Total Consumption KWH"] = "Error calculating consumption"
            structured_data["Total Consumption KVAH"] = "Error calculating consumption"
                        
        print("\n🔍 Extracted Data:\n", structured_data)
        data = {
                "consumer_number": structured_data.get("Consumer Number"),
                "consumer_name": structured_data.get("Consumer Name"),
                "consumer_address_line_1": structured_data.get("Consumer Address Line 1"),
                "consumer_address_line_2": structured_data.get("Consumer Address Line 2"),
                "village": structured_data.get("Village"),
                "pincode": structured_data.get("Pincode"),
                "email": structured_data.get("Email"),
                "mobile_no": structured_data.get("Mobile No"),
                "activity": structured_data.get("Activity"),
                "meter_number": structured_data.get("Meter No"),
                "seasonal": structured_data.get("Seasonal"),
                "tarif_code": structured_data.get("Tariff Code"),
                "tarif_category": structured_data.get("Tariff Category"),
                "connected_load": structured_data.get("Connected Load (KW)"),
                "urban_rural_flag": structured_data.get("Urban/Rural"),
                "express_feeder_flag": structured_data.get("Express Feeder"),
                "contract_demand": structured_data.get("Contract Demand (KVA)"),
                "feeder_voltage": structured_data.get("Feeder Voltage (KV)"),
                "bill_date": structured_data.get("Bill Date"),
                "due_date": structured_data.get("Due Date"),
                "amount": structured_data.get("Total Current Bill"),
                "amount_in_words": structured_data.get("Amount In Words"),
                "date_if_paid_upto": structured_data.get("If Paid Upto Date"),
                "amount_if_paid_upto": structured_data.get("If Paid Upto Amount"),
                "date_if_paid_after": structured_data.get("If Paid After Date"),
                "amount_if_paid_after": structured_data.get("If Paid After Amount"),
                "billed_demand_kva": structured_data.get("Billed Demand (KVA)"),
                "billed_pf": structured_data.get("Billed PF"),
                "demand_charges": structured_data.get("Demand Charges"),
                "wheeling_charges": structured_data.get("Wheeling Charge"),
                "energy_charges": structured_data.get("Energy Charges"),
                "tod_tariff_ec": structured_data.get("TOD Tariff EC"),
                "fac": structured_data.get("FAC"),
                "electricity_duty": structured_data.get("Electricity Duty"),
                "tax_on_sale": structured_data.get("Tax on Sale"),
                "charges_for_excess_demand": structured_data.get("Charges For Excess Demand"),
                "debit_bill_adjustment": structured_data.get("Debit Bill Adjustment"),
                "delayed_payment_charges_rs": structured_data.get("Delay Payment Charges"),
                "principle_arrears": structured_data.get("Principal Arrears"),
                "interest_arrears": structured_data.get("Interest Arrears"),
                "prompt_payment_discount_before_PPD": structured_data.get("Prompt Payment Discount Before PPD"),
                "prompt_payment_discount_after_PPD": structured_data.get("Prompt Payment Discount After PPD"),
                "incremental_consum_rebate_before_PPD": structured_data.get("Incremental Consum. Rebate Before PPD"),
                "incremental_consum_Rebate_After_PPD": structured_data.get("Incremental Consum. Rebate After PPD"),
                "current_KWH": structured_data.get("Current KWH"),
                "current_KVAH": structured_data.get("Current KVAH"),
                "previous_KWH": structured_data.get("Previous KWH"),
                "previous_KVAH": structured_data.get("Previous KVAH"),
                "difference_KWH": structured_data.get("Difference KWH"),
                "difference_KVAH": structured_data.get("Difference KVAH"),
                "multiplying_factor_KWH": structured_data.get("Multiplying Factor KWH"),
                "multiplying_factor_KVAH": structured_data.get("Multiplying Factor KVAH"),
                "consumption_KWH": structured_data.get("Consumption KWH"),
                "consumption_KVAH": structured_data.get("Consumption KVAH"),
                "LT_metering_KWH": structured_data.get("L.T. Metering KWH"),
                "LT_metering_KVAH": structured_data.get("L.T. Metering KVAH"),
                "adjustment_solar_KWH": structured_data.get("Adjustment KWH"),
                "adjustment_solar_KVAH": structured_data.get("Adjustment KVAH"),
                "assessed_consumption_KWH": structured_data.get("Assessed Consumption KWH"),
                "assessed_consumption_KVAH": structured_data.get("Assessed Consumption KVAH"),
                "total_consumption_KWH": structured_data.get("Total Consumption KWH"),
                "total_consumption_KVAH": structured_data.get("Total Consumption KVAH")
            }
            # Now pass `data` to the save_bill_data function
        save_bill_data(data)

    except Exception as e:
        print(f"❌ Error while fetching/extracting bill data: {str(e)}")
