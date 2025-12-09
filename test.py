import time
import io
import re
import requests
import pdfplumber
from tabulate import tabulate
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def fetch_pdf_url490019043360(driver):
    try:
        print("📥 Entering bill fetch flow...")

        # Wait and click on 'View Bill'
        print("🔍 Waiting for 'View Bill' button...")
        view_bill_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "grdCustList_ctl02_viewHTMLBill"))
        )
        view_bill_button.click()
        print("✅ 'View Bill' clicked!")

        # Allow time for the PDF network request
        time.sleep(5)

        # Check performance logs for the PDF URL
        print("📡 Scanning browser logs for PDF URL...")
        logs = driver.get_log("performance")
        pdf_url = None

        for log in logs:
            msg = log.get("message", "")
            if "HTBillPDF" in msg:
                start = msg.find("https://wss.mahadiscom.in/wss/HTBillPDF")
                end = msg.find(".PDF") + 4
                pdf_url = msg[start:end]
                break

        if not pdf_url:
            print("❌ PDF URL not found in logs.")
            return

        print(f"🔗 PDF URL found: {pdf_url}")

        # Fetch cookies and headers
        cookies = {cookie['name']: cookie['value'] for cookie in driver.get_cookies()}
        headers = {
            "User-Agent": driver.execute_script("return navigator.userAgent;"),
            "Referer": driver.current_url,
            "Accept": "application/pdf",
        }

        # Download and open the PDF
        print("📥 Downloading PDF and parsing...")
        with requests.Session() as session:
            session.cookies.update(cookies)
            response = session.get(pdf_url, headers=headers, stream=True)

            if response.status_code != 200:
                print(f"❌ Failed to download PDF! HTTP {response.status_code}")
                return

            pdf_bytes = io.BytesIO(response.content)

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

    except Exception as e:
        print(f"❌ Exception occurred: {str(e)}")
