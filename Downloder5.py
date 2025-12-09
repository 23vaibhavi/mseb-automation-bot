import time
import io 
import requests
import re
import pdfplumber
from SaveDetails import save_bill_data
from decimal import Decimal, InvalidOperation
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def normalize_value(value_list):
    if len(value_list) == 2 and value_list[0] == '-':
        return f"-{value_list[1]}"
    elif len(value_list) == 1:
        return value_list[0]
    return "0.00"  

def fetch_pdf_url_176099064250(driver):
    """Captures PDF URL, downloads the file, and extracts data without saving."""
    try:
        print("🔍 Locating the 'View Bill' button...")
        view_bill_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "grdCustList_ctl02_viewHTMLBill"))
        )
        view_bill_button.click()
        print("✅ Clicked 'View Bill' button!")
        time.sleep(5)  # Allow network request to be captured
        print("📡 Capturing network requests for PDF URL...")
        logs = driver.get_log("performance")  # Capture network logs
        pdf_url = None
        for log in logs:
            message = log.get("message", "")
            if "HTBillPDF" in message:  # Match the PDF URL pattern
                url_start = message.find("https://wss.mahadiscom.in/wss/HTBillPDF")
                url_end = message.find(".PDF") + 4
                pdf_url = message[url_start:url_end]
                break
        if not pdf_url:
            print("❌ PDF URL not found in network logs!")
            return
        print(f"📄 Found PDF URL: {pdf_url}")
        # Capture session cookies
        cookies = {cookie['name']: cookie['value'] for cookie in driver.get_cookies()}
        headers = {
            "User-Agent": driver.execute_script("return navigator.userAgent;"),
            "Referer": driver.current_url,
            "Accept": "application/pdf",
        }
        print(f"📥 Downloading PDF from {pdf_url} and extracting data...")
        with requests.Session() as session:
            session.cookies.update(cookies)
            response = session.get(pdf_url, headers=headers, stream=True, allow_redirects=True)

            if response.status_code == 200:
                # Convert the streamed response into a BytesIO object
                pdf_bytes = io.BytesIO(response.content)
                extracted_lines = []
                with pdfplumber.open(pdf_bytes) as pdf:
                    for page_number, page in enumerate(pdf.pages, start=1):
                        text = page.extract_text()
                        if text:
                            lines = text.split("\n")
                            for line_num, line in enumerate(lines, start=1):
                                formated_line = f"{page_number:02d}:{line_num:02d}➝ {line.strip()}"
                                print(formated_line)
                                extracted_lines.append(line.strip())
                        else: 
                            print(f"No Text extracted on page{page_number}")
                # Extract required fields
                structured_data = {
                    "Consumer Number": "","Consumer Name": "","Consumer Address Line 1": "","Consumer Address Line 2": "",
                    "Village": "","Pincode": "","Email": "acounts@yeshshree.com","Mobile No": "1234567890","Bill Date": "",
                    "Due Date": "","Total Current Bill": "","Amount In Words": "","If Paid Upto Date": "","If Paid Upto Amount": "",
                    "If Paid After Date": "","If Paid After Amount": "","Tariff Code": "","Tariff Category": "",
                    "Meter No": "","Contract Demand (KVA)": "","Connected Load (KW)": "","Urban/Rural": "",
                    "Feeder Voltage (KV)": "","Express Feeder": "","Seasonal": "N","Activity": "","Billed PF": "",
                    "Billed Demand (KVA)": "","Demand Charges": "","Wheeling Charge": "","Energy Charges": "",
                    "TOD Tariff EC": "","FAC": "","Electricity Duty": "","Tax on Sale": "","Charges For Excess Demand": "",
                    "Debit Bill Adjustment": "","Delay Payment Charges": "","Principal Arrears": "","Interest Arrears": "",
                    "Prompt Payment Discount Before PPD": "","Prompt Payment Discount After PPD": "",
                    "Incremental Consum. Rebate Before PPD":"","Incremental Consum. Rebate After PPD":"","Current KWH": "",
                    "Current KVAH": "","Previous KWH": "","Previous KVAH": "","Difference KWH": "","Difference KVAH": "",
                    "Multiplying Factor KWH": "","Multiplying Factor KVAH": "","Consumption KWH":"","Consumption KVAH": "",
                    "L.T. Metering KWH": "","L.T. Metering KVAH": "", "Adjustment Solar KWH": "", "Adjustment Solar KVAH": "",
                    "Assessed Consumption KWH": "0.00", "Assessed Consumption KVAH": "0.00",
                    "Total Consumption KWH": "","Total Consumption KVAH": ""
                }
                for i, line in enumerate(extracted_lines):
                    if "Consumer No." in line and "BILL DATE" in line:
                        # ✅ Handle multiple values on the same line
                        parts = line.split("BILL DATE")
                        structured_data["Consumer Number"] = parts[0].split(":")[-1].strip()
                        structured_data["Bill Date"] = parts[1].strip()
                        # ✅ Check the next line for "Total Current Bill"
                        if i + 1 < len(extracted_lines) and extracted_lines[i + 1].strip().replace(",", "").isdigit():
                            structured_data["Total Current Bill"] = extracted_lines[i + 1].strip()
                    elif "Consumer Name" in line:
                        structured_data["Consumer Name"] = line.split(":")[-1].strip()
                    elif "Address :" in line:
                        structured_data["Consumer Address Line 1"] = line.split(":")[-1].strip()
                    elif "Tal. Khed, Dist. Pune" in line and "IF PAID UPTO" in line:
                        parts = line.split("IF PAID UPTO")
                        structured_data["Consumer Address Line 2"] = parts[0].strip()
                        paid_upto_parts = parts[1].strip().split()
                        structured_data["If Paid Upto Date"] = paid_upto_parts[0].strip()
                        structured_data["If Paid Upto Amount"] = " ".join(paid_upto_parts[1:]).strip()
                    elif "Village :" in line and "Pin Code" in line:
                        parts = line.split("Pin Code")
                        structured_data["Village"] = parts[0].split(":")[-1].strip()
                        structured_data["Pincode"] = parts[1].split(":")[-1].strip()
                    elif "DUE DATE" in line:
                        structured_data["Due Date"] = line.split()[-1].strip()
                    elif "Amount In Words" in line:
                        structured_data["Amount In Words"] = line.split("Amount In Words")[-1].strip()   
                    elif "IF PAID AFTER" in line:
                        parts = line.split("IF PAID AFTER")
                        paid_after_parts = parts[1].strip().split()
                        structured_data["If Paid After Date"] = paid_after_parts[0].strip()
                        structured_data["If Paid After Amount"] = " ".join(paid_after_parts[1:]).strip()
                    elif "Tariff" in line and "Meter No" in line:
                        parts = line.split("Tariff :")    
                        tariff_parts = parts[1].split("Meter No :")
                        tariff_details = tariff_parts[0].strip().split()
                        structured_data["Tariff Code"] = tariff_details[0] if len(tariff_details) > 0 else ""
                        structured_data["Tariff Category"] = " ".join(tariff_details[1:]) if len(tariff_details) > 1 else ""
                        structured_data["Meter No"] = tariff_parts[1].strip() if len(tariff_parts) > 1 else ""
                    elif "Contract Demand (KVA)" in line: 
                        structured_data["Contract Demand (KVA)"] = line.split()[3].strip(":")
                    elif "Connected Load (KW)" in line: 
                        structured_data["Connected Load (KW)"] = line.split()[4].strip()
                    elif "Urban/Rural" in line:
                        structured_data["Urban/Rural"] = line.split()[5].strip()
                    elif "Feeder Voltage (KV)" in line:
                        structured_data["Feeder Voltage (KV)"] = line.split()[4].strip()
                    elif "Express Feeder" in line: 
                        structured_data["Express Feeder"] = line.split()[-1].strip()
                    elif "Activity:" in line:
                        activity_text = line.split("Activity:")[-1].strip()
                        if "INCLUDING" in activity_text:
                            activity_text = activity_text.split("INCLUDING")[0].strip()
                        structured_data["Activity"] = activity_text
                    elif "Billed Demand (KVA)" in line:
                        if i + 1 < len(extracted_lines):
                            structured_data["Billed Demand (KVA)"] = extracted_lines[i + 1].strip()
                    elif "Billed PF" in line:
                        structured_data["Billed PF"] =line.split()[-1].strip()
                    elif "Demand Charges" in line and "Prompt Payment Discount" in line:
                        parts = line.split("Prompt Payment Discount")
                        demand_charges = parts[0].split("Demand Charges @ Rs. 549")[-1].strip()
                        discount_values = parts[1].strip().split()
                        discount_before_ppd = normalize_value(discount_values[0:2]) if len(discount_values) >= 2 else normalize_value(discount_values[0:1])
                        discount_after_ppd = normalize_value(discount_values[2:4]) if len(discount_values) >= 4 else normalize_value(discount_values[2:3]) if len(discount_values) >= 3 else "0.00"
                        structured_data["Demand Charges"] = demand_charges
                        structured_data["Prompt Payment Discount Before PPD"] = discount_before_ppd
                        structured_data["Prompt Payment Discount After PPD"] = discount_after_ppd                    
                    elif "Wheeling Charge" in line:
                        structured_data["Wheeling Charge"] = line.split()[4].strip()
                    elif "Energy Charges" in line and "Incremental Consum. Rebate" in line:
                        parts = line.split("Incremental Consum. Rebate")
                        energy_charges = parts[0].split("Energy Charges")[-1].strip()
                        rebate_values = parts[1].strip().split()
                         # Handle Before PPD and After PPD using normalize_value
                        rebate_before_ppd = normalize_value(rebate_values[0:2]) if len(rebate_values) >= 2 else normalize_value(rebate_values[0:1])
                        rebate_after_ppd = normalize_value(rebate_values[2:4]) if len(rebate_values) >= 4 else normalize_value(rebate_values[2:3]) if len(rebate_values) >= 3 else "0.00"
                        structured_data["Energy Charges"] = energy_charges
                        structured_data["Incremental Consum. Rebate Before PPD"] = rebate_before_ppd
                        structured_data["Incremental Consum. Rebate After PPD"] = rebate_after_ppd
                    elif "FAC" in line and "Ps./U" in line:
                        structured_data["FAC"] = line.split()[-1].strip()
                    elif "Electricity Duty" in line:
                        structured_data["Electricity Duty"] = line.split()[-1].strip()
                    elif "Tax on Sale" in line and "Ps./U" in line:
                        structured_data["Tax on Sale"] = line.split()[-1].strip()
                    elif "Charges For Excess Demand" in line:
                        structured_data["Charges For Excess Demand"] = line.split()[-1].strip()
                    elif "Debit Bill Adjustment" in line:
                        structured_data["Debit Bill Adjustment"]=line.split()[-1].strip()
                    elif "Delay Payment Charges" in line:
                        structured_data["Delay Payment Charges"] = line.split()[-1].strip()
                    elif "TOD Tariff EC" in line:
                        structured_data["TOD Tariff EC"] = line.split("TOD Tariff EC")[-1].strip()
                    elif "Principal Arrears" in line and "Interest Arrears" in line:
                        parts = line.split("Interest Arrears")
                        principal_part = parts[0].split("Principal Arrears")[-1].strip()
                        interest_part = parts[1].split("Current Interest")[0].strip()
                        structured_data["Principal Arrears"] = principal_part
                        structured_data["Interest Arrears"] = interest_part
                    elif "Current" in line:
                        match = re.search(r"Current\s+\d{2}/\d{2}/\d{4}\s+([\d.]+)\s+([\d.]+)", line)
                        if match:
                            structured_data["Current KWH"] = match.group(1)
                            structured_data["Current KVAH"] = match.group(2)
                    elif "Previous" in line:
                        match = re.search(r"Previous\s+\d{2}/\d{2}/\d{4}\s+([\d.]+)\s+([\d.]+)", line)
                        if match:
                            structured_data["Previous KWH"] = match.group(1)
                            structured_data["Previous KVAH"] = match.group(2)
                    elif "Difference" in line:
                        match = re.search(r"Difference\s+([\d.]+)\s+([\d.]+)", line)
                        if match:
                            structured_data["Difference KWH"] = match.group(1)
                            structured_data["Difference KVAH"] = match.group(2)
                    elif "Multiplying Factor" in line:
                        match = re.search(r"Multiplying Factor\s+([\d.]+)\s+([\d.]+)", line)
                        if match:
                            structured_data["Multiplying Factor KWH"] = match.group(1)
                            structured_data["Multiplying Factor KVAH"] = match.group(2)
                    elif "Consumption" in line:
                        match = re.search(r"Consumption\s+([\d.]+)\s+([\d.]+)", line)
                        if match:
                            structured_data["Consumption KWH"] = match.group(1)
                            structured_data["Consumption KVAH"] = match.group(2)
                    elif "L.T. Metering" in line:
                        match = re.search(r"L.T. Metering\s+([\d.]+)\s+([\d.]+)", line)
                        if match:
                            structured_data["L.T. Metering KWH"] = match.group(1)
                            structured_data["L.T. Metering KVAH"] = match.group(2)
                    elif "Adjustment" in line:
                        match = re.search(r"Adjustment\s+(-?[\d.]+)\s+(-?[\d.]+)", line)
                        if match:
                            structured_data["Adjustment Solar KWH"] = match.group(1)
                            structured_data["Adjustment Solar KVAH"] = match.group(2)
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
                # Convert extracted keys to match the expected database keys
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
                    "adjustment_solar_KWH": structured_data.get("Adjustment Solar KWH"),
                    "adjustment_solar_KVAH": structured_data.get("Adjustment Solar KVAH"),
                    "assessed_consumption_KWH": structured_data.get("Assessed Consumption KWH"),
                    "assessed_consumption_KVAH": structured_data.get("Assessed Consumption KVAH"),
                    "total_consumption_KWH": structured_data.get("Total Consumption KWH"),
                    "total_consumption_KVAH": structured_data.get("Total Consumption KVAH")
                }
                # Now pass `data` to the save_bill_data function
                save_bill_data(data)
            else:
                print(f"❌ Failed to download PDF! HTTP Status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error while fetching/extracting PDF data: {str(e)}")
