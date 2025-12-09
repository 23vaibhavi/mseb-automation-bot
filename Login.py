import time
import base64
import requests
import json 
from io import BytesIO
from selenium import webdriver
from Config import OCR_API_KEY
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from PIL import Image, ImageEnhance, ImageFilter
from Downloder import fetch_pdf_url_490019042060
from Downloder2 import fetch_pdf_url_490019043360
from Downloder3 import fetch_pdf_url_490019046570
from Downloder4 import fetch_pdf_url_490019009790
from Downloder5 import fetch_pdf_url_176099064250
from Downloder6 import fetch_pdf_url_490019045900
from LTDownloder1 import fetch_pdf_url_490018589203
from LTDownloder import fetch_pdf_url_170016649824
from LTDownloder2 import fetch_pdf_url_186840537907
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoAlertPresentException, TimeoutException

def preprocess_captcha(captcha_image):
    """Ensure CAPTCHA has a white background and improve text visibility."""
    
    # Convert RGBA (with transparency) to RGB (white background)
    if captcha_image.mode == "RGBA":
        white_bg = Image.new("RGB", captcha_image.size, (255, 255, 255))
        white_bg.paste(captcha_image, mask=captcha_image.split()[3])  # Apply alpha mask
        captcha_image = white_bg

    # Convert to grayscale
    captcha_image = captcha_image.convert("L")  # Grayscale
    
    # Increase contrast
    enhancer = ImageEnhance.Contrast(captcha_image)
    captcha_image = enhancer.enhance(2.5)  # Adjust contrast level
    
    # Save debug image to check output
    captcha_image.save("captcha_debug_fixed.png")

    return captcha_image

def get_captcha_from_canvas(driver):
    """Extract CAPTCHA from <canvas> or fallback to screenshot."""
    try:
        captcha_base64 = driver.execute_script("""
            var canvas = document.getElementById('captcha');
            return canvas.toDataURL('image/png').substring(22);
        """)
        captcha_image = Image.open(BytesIO(base64.b64decode(captcha_base64)))
        captcha_image.save("captcha_debug.png")  # Save for debugging
        return preprocess_captcha(captcha_image)
    except:
        return get_captcha_from_element(driver)

def get_captcha_from_element(driver):
    """Extract CAPTCHA using a screenshot."""
    try:
        captcha_element = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, "captcha")))
        captcha_element.screenshot("captcha_debug.png")
        captcha_image = Image.open("captcha_debug.png")
        return preprocess_captcha(captcha_image)
    except:
        return None

def solve_captcha_api(captcha_image):
    """Send CAPTCHA image to OCR.space for recognition with enhanced error handling."""
    if not captcha_image:
        print("⚠️ No CAPTCHA image to process.")
        return ""

    buffered = BytesIO()
    captcha_image.save(buffered, format="PNG")
    buffered.seek(0)

    try:
        response = requests.post(
            "https://api.ocr.space/parse/image",
            files={"filename": ("captcha.png", buffered, "image/png")},
            data={
                "apikey": OCR_API_KEY,
                "language": "eng",
                "OCREngine": "2",  # Engine 2 is better for CAPTCHAs
                "scale": "true",  # Increases OCR accuracy
                "detectOrientation": "true"
            },
        )
        response.raise_for_status()

        result = response.json()

        # Check for API errors
        if result.get("IsErroredOnProcessing", False):
            print(f"❌ Error from OCR API: {result.get('ErrorMessage', 'Unknown Error')}")
            return ""

        # Extract and return parsed text
        parsed_text = result.get("ParsedResults", [{}])[0].get("ParsedText", "").strip()
        if not parsed_text:
            print("⚠️ No text detected from CAPTCHA.")
        else:
            print(f"✅ Detected CAPTCHA: {parsed_text}")

        return parsed_text
    except requests.RequestException as e:
        print(f"🚨 HTTP Error: {e}")
        return ""
    except json.JSONDecodeError:
        print("🚨 Error decoding JSON response.")
        return ""

def refresh_captcha(driver):
    """Refresh CAPTCHA and ensure it changes."""
    try:
        old_captcha = get_captcha_from_element(driver)  # Get existing CAPTCHA before refresh
        refresh_button = driver.find_element(By.ID, "refreshCaptcha")
        refresh_button.click()
        time.sleep(2)  # Wait for new CAPTCHA to load

        # Ensure the CAPTCHA has changed
        new_captcha = get_captcha_from_element(driver)
        if new_captcha == old_captcha:
            print("⚠️ CAPTCHA did not refresh, trying again...")
            refresh_button.click()
            time.sleep(2)  # Try again
    except Exception as e:
        print(f"⚠️ Error refreshing CAPTCHA: {e}")

def login_to_mseb(consumer):
    """Automates login and solves CAPTCHA dynamically for LT/HT users."""
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_experimental_option("detach", True)
    chrome_options.set_capability("goog:loggingPrefs", {"performance": "ALL"})


    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    login_url = "https://wss.mahadiscom.in/wss/wss?uiActionName=getCustAccountLogin"
    driver.get(login_url)
    time.sleep(2)

    # Common login logic for both LT and HT consumers
    driver.find_element(By.ID, "loginId").send_keys(consumer["username"])
    driver.find_element(By.ID, "password").send_keys(consumer["password"])
    driver.find_element(By.ID, "lblLoginButton").click()
    login_button_id = "lblLoginButton"

    for attempt in range(5):
        print(f"🔄 Attempt {attempt + 1}: Trying CAPTCHA...")

        # Refresh CAPTCHA
        try:
            refresh_button = driver.find_element(By.ID, "btnCaptchaRefLogin")
            refresh_button.click()
            time.sleep(2)  # Allow new CAPTCHA to load
        except:
            print("⚠️ Could not refresh CAPTCHA, retrying anyway.")

       # Extract and solve CAPTCHA with retry logic
        captcha_image = get_captcha_from_canvas(driver)

        for _ in range(3):  # Retry CAPTCHA extraction up to 3 times
            captcha_text = solve_captcha_api(captcha_image)
            if len(captcha_text) == 6 and captcha_text.isalnum():
                print(f"✅ Valid CAPTCHA extracted: {captcha_text}")
                break
            print("⚠️ Invalid or incomplete CAPTCHA detected, retrying...")
            time.sleep(2)
        else:
            print("❌ Failed to extract valid CAPTCHA.")
            continue  # Retry login attempt
        # Enter CAPTCHA
        captcha_input = driver.find_element(By.ID, "txtInput")
        captcha_input.clear()
        captcha_input.send_keys(captcha_text)

        # Click Login Button
        try:
            login_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, login_button_id))
            )
            login_button.click()
            print(f"✅ Clicked {login_button_id}")
        except:
            print(f"❌ Failed to click login button {login_button_id}, retrying...")
            continue

        time.sleep(3)

        # Handle alert if CAPTCHA is incorrect
        try:
            WebDriverWait(driver, 2).until(EC.alert_is_present())
            alert = driver.switch_to.alert
            print(f"⚠️ Alert detected: {alert.text}")
            alert.accept()
            print("🔄 Retrying login with a new CAPTCHA...")
            continue  # Restart loop
        except (NoAlertPresentException, TimeoutException):
            pass  # No alert, continue checking login status

        try:
            WebDriverWait(driver, 5).until(EC.visibility_of_element_located((By.ID, "grdCustList_ctl02_viewHTMLBill")))
            print(f"🎉 Login successful for {consumer['consumer_no']}! Proceeding to fetch PDF.")
            # Fetch function mapping
            fetch_functions = {
                490019042060: fetch_pdf_url_490019042060,
                490019043360: fetch_pdf_url_490019043360,
                490019046570: fetch_pdf_url_490019046570,
                490019009790: fetch_pdf_url_490019009790,
                176099064250: fetch_pdf_url_176099064250,
                490019045900: fetch_pdf_url_490019045900,
                490018589203: fetch_pdf_url_490018589203,
                490014656011: fetch_pdf_url_490018589203,
                176862608292: fetch_pdf_url_490018589203,
                490010872020: fetch_pdf_url_490018589203,
                170016649824: fetch_pdf_url_170016649824,
                186840537907: fetch_pdf_url_186840537907
            }

            fetch_function = fetch_functions.get(int(consumer['consumer_no']))
            if fetch_function:
                print(f"ℹ️ Calling {fetch_function.__name__}()")
                fetch_function(driver)
            else:
                print("❌ No fetch function defined for this consumer number.")

            return driver
        except Exception as e:
            print(f"❌ Login failed for {consumer['consumer_no']}, retrying CAPTCHA... Error: {e}")

    print("❌ Maximum retries reached. Login failed.")
    driver.quit()
    return None