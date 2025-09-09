#!/usr/bin/env python3
"""
PNG File Generator with Auto-Upload
Creates 80 MB fake PNG files and automatically uploads them to ghostfiles.uk
"""

import os
import sys
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
import undetected_chromedriver as uc

def create_fake_png(filename, target_size_mb=80):
    """
    Create a fake PNG file of exactly the target size in MB
    """
    target_size_bytes = target_size_mb * 1024 * 1024
    
    # Create a simple PNG header (8 bytes)
    png_header = b'\x89PNG\r\n\x1a\n'
    
    # Calculate how much data we need to add
    data_size = target_size_bytes - len(png_header)
    
    # Generate random data to fill the file
    chunk_size = 1024 * 1024  # 1 MB chunks for efficiency
    
    with open(filename, 'wb') as f:
        # Write PNG header
        f.write(png_header)
        
        # Fill the rest with random data
        remaining = data_size
        while remaining > 0:
            chunk_to_write = min(chunk_size, remaining)
            # Generate random data
            data = os.urandom(chunk_to_write)
            f.write(data)
            remaining -= chunk_to_write
    
    return os.path.getsize(filename)

def setup_browser():
    """
    Setup undetected Chrome browser for file uploads
    """
    try:
        # Use undetected-chromedriver for maximum stealth
        options = uc.ChromeOptions()
        
        # Basic options
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--start-maximized")
        
        # Create undetected driver
        driver = uc.Chrome(options=options, version_main=None)
        
        print("  Undetected Chrome browser initialized successfully!")
        return driver
        
    except Exception as e:
        print(f"Error setting up undetected browser: {e}")
        print("Falling back to regular Chrome...")
        
        # Fallback to regular Chrome with stealth options
        try:
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Hide automation properties
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            return driver
        except Exception as e2:
            print(f"Error setting up fallback browser: {e2}")
            return None

def check_for_captcha(driver):
    """
    Check if there's a Cloudflare CAPTCHA on the page
    """
    try:
        page_source = driver.page_source.lower()
        
        # More specific CAPTCHA detection - look for actual CAPTCHA elements
        captcha_indicators = [
            "checking your browser",
            "please wait",
            "ddos protection",
            "security check",
            "cloudflare challenge",
            "turnstile",
            "cf-challenge"
        ]
        
        # Check for specific CAPTCHA elements
        captcha_elements = [
            "cf-challenge-running",
            "cf-challenge-form",
            "turnstile-wrapper",
            "cf-turnstile"
        ]
        
        for indicator in captcha_indicators:
            if indicator in page_source:
                return True
                
        for element in captcha_elements:
            if element in page_source:
                return True
                
        return False
    except:
        return False

def check_for_verified(driver):
    """
    Check if the page shows 'verified' status
    """
    try:
        page_source = driver.page_source
        return "verified." in page_source and "verifiedText" in page_source
    except:
        return False

def check_for_upload_success(driver):
    """
    Check if upload was successful by looking for success message and download links
    """
    try:
        page_source = driver.page_source
        # Check for both success message and download links
        has_success_message = "Upload successful!" in page_source and "messageDiv" in page_source
        has_download_links = "Preview URL:" in page_source and "Direct URL:" in page_source
        has_upload_another = "Upload Another File" in page_source
        
        return has_success_message and has_download_links and has_upload_another
    except:
        return False

def check_upload_progress(driver):
    """
    Check upload progress percentage
    """
    try:
        page_source = driver.page_source
        if "progressText" in page_source and "% uploaded" in page_source:
            # Extract the percentage
            import re
            match = re.search(r'(\d+)%\s+uploaded', page_source)
            if match:
                return int(match.group(1))
        return 0
    except:
        return 0

def wait_for_captcha_solve(driver, max_wait=300):
    """
    Wait for user to solve CAPTCHA manually
    """
    print(f"  ⚠️  CAPTCHA detected! Please solve it manually in the browser window.")
    print(f"  The script will wait up to {max_wait//60} minutes for you to complete it.")
    print(f"  Press Enter in this terminal when you've solved the CAPTCHA...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait:
        if not check_for_captcha(driver):
            print(f"  ✅ CAPTCHA appears to be solved!")
            return True
        
        # Check if user pressed Enter (non-blocking)
        try:
            import select
            import sys
            if sys.platform != "win32" and select.select([sys.stdin], [], [], 1)[0]:
                input()  # Consume the input
                print(f"  Checking if CAPTCHA is solved...")
        except:
            time.sleep(2)
    
    print(f"  ⏰ CAPTCHA wait timed out after {max_wait//60} minutes")
    return False

def human_like_delay():
    """
    Add human-like random delays
    """
    import random
    delay = random.uniform(1, 3)
    time.sleep(delay)

def upload_file(driver, file_path):
    """
    Upload a file to ghostfiles.uk
    """
    try:
        print(f"  Navigating to ghostfiles.uk...")
        # Navigate to ghostfiles.uk
        driver.get("https://ghostfiles.uk/")
        
        # Human-like delay
        human_like_delay()
        
        print(f"  Page loaded, checking for CAPTCHA...")
        
        # Check for CAPTCHA
        if check_for_captcha(driver):
            print(f"  ⚠️  CAPTCHA detected! Please solve it manually in the browser window.")
            print(f"  The script will wait for you to complete it.")
            print(f"  After solving, the upload will continue automatically...")
            input("  Press Enter when you've solved the CAPTCHA...")
            
            # Wait for verified status
            print(f"  Waiting for verification...")
            max_wait = 60
            start_wait = time.time()
            while time.time() - start_wait < max_wait:
                if check_for_verified(driver):
                    print(f"  ✅ Verified! Proceeding with upload...")
                    break
                time.sleep(1)
            else:
                print(f"  ⏰ Verification timeout, proceeding anyway...")
        
        print(f"  Waiting for file input...")
        # Wait for the file input to be present
        wait = WebDriverWait(driver, 30)
        
        # Look for file input element (common selectors for file uploads)
        file_input_selectors = [
            "input[type='file']",
            "input[accept*='image']",
            "input[accept*='png']",
            ".file-input",
            "#file-input",
            "#file"
        ]
        
        file_input = None
        for i, selector in enumerate(file_input_selectors):
            try:
                print(f"  Trying selector {i+1}/{len(file_input_selectors)}: {selector}")
                file_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                print(f"  Found file input with selector: {selector}")
                break
            except TimeoutException:
                print(f"  Selector {selector} not found, trying next...")
                continue
        
        if not file_input:
            print("  Could not find file input element with any selector")
            print(f"  Page source preview: {driver.page_source[:500]}...")
            return False
        
        print(f"  Uploading file: {os.path.abspath(file_path)}")
        # Upload the file
        file_input.send_keys(os.path.abspath(file_path))
        print(f"  File path sent to input element")
        
        # Human-like delay
        human_like_delay()
        
        # Look for upload/submit button
        upload_button_selectors = [
            "button[type='submit']",
            "input[type='submit']",
            "button:contains('Upload')",
            "button:contains('Submit')",
            ".upload-button",
            "#upload-button",
            ".submit-button"
        ]
        
        upload_button = None
        for i, selector in enumerate(upload_button_selectors):
            try:
                print(f"  Looking for upload button with selector: {selector}")
                if ":contains(" in selector:
                    # Use XPath for text-based selectors
                    xpath = f"//button[contains(text(), 'Upload') or contains(text(), 'Submit')]"
                    upload_button = driver.find_element(By.XPATH, xpath)
                else:
                    upload_button = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"  Found upload button with selector: {selector}")
                break
            except Exception as e:
                print(f"  Selector {selector} not found: {e}")
                continue
        
        if upload_button:
            print(f"  Clicking upload button...")
            upload_button.click()
            print(f"  Upload button clicked, waiting for upload to start...")
            human_like_delay()  # Give upload time to start
            print(f"  Waiting for completion...")
            
            # Wait for upload to complete with better detection
            try:
                print(f"  Waiting for upload to complete...")
                
                # Wait for upload progress indicators or completion
                upload_completed = False
                start_wait = time.time()
                max_wait = 120  # 2 minutes max wait
                
                last_progress = 0
                while time.time() - start_wait < max_wait:
                    try:
                        current_url = driver.current_url
                        page_source = driver.page_source.lower()
                        
                        # Check for CAPTCHA during upload (disabled for debugging)
                        # if check_for_captcha(driver):
                        #     print(f"  ⚠️  CAPTCHA detected during upload! Please solve it...")
                        #     print(f"  Page source preview: {driver.page_source[:200]}...")
                        #     if not wait_for_captcha_solve(driver, 60):  # 1 minute timeout for upload CAPTCHA
                        #         return False
                        #     continue
                        
                        # Check upload progress
                        progress = check_upload_progress(driver)
                        if progress > last_progress:
                            print(f"  Upload progress: {progress}%")
                            last_progress = progress
                        
                        # Check if upload is 100% complete
                        if progress >= 100:
                            print(f"  Upload reached 100%! Waiting for confirmation page...")
                            # Wait a bit more for the confirmation page to load
                            time.sleep(3)
                            # Check for the actual success confirmation
                            if check_for_upload_success(driver):
                                print(f"  Success confirmation page loaded!")
                                upload_completed = True
                                break
                            else:
                                print(f"  Still waiting for confirmation page...")
                                continue
                        
                        # Check for specific upload success message
                        if check_for_upload_success(driver):
                            print(f"  Found upload success message!")
                            upload_completed = True
                            break
                        
                        # Check for URL change (common after successful upload)
                        if current_url != "https://ghostfiles.uk/":
                            print(f"  URL changed to: {current_url}")
                            upload_completed = True
                            break
                        
                        if upload_completed:
                            break
                            
                        # Check for specific error indicators (disabled for debugging)
                        # error_indicators = [
                        #     "upload failed",
                        #     "file too large",
                        #     "invalid file",
                        #     "not allowed",
                        #     "error occurred",
                        #     "upload error"
                        # ]
                        
                        # for error in error_indicators:
                        #     if error in page_source:
                        #         print(f"  Found error indicator: '{error}'")
                        #         print(f"  Page context around error: {page_source[page_source.find(error)-50:page_source.find(error)+50]}")
                        #         return False
                        
                        # Wait a bit before checking again
                        time.sleep(2)
                        
                    except Exception as e:
                        print(f"  Error during upload wait: {e}")
                        break
                
                if upload_completed:
                    print(f"  Upload completed successfully!")
                    # Reload the page for the next upload
                    print(f"  Reloading page for next upload...")
                    driver.refresh()
                    human_like_delay()
                    
                    # Check for CAPTCHA after reload
                    if check_for_captcha(driver):
                        print(f"  ⚠️  CAPTCHA appeared after reload! Please solve it...")
                        input("  Press Enter when you've solved the CAPTCHA...")
                        
                        # Wait for verified status after CAPTCHA
                        print(f"  Waiting for verification...")
                        max_wait = 60
                        start_wait = time.time()
                        while time.time() - start_wait < max_wait:
                            if check_for_verified(driver):
                                print(f"  ✅ Verified! Ready for next upload...")
                                break
                            time.sleep(1)
                        else:
                            print(f"  ⏰ Verification timeout, proceeding anyway...")
                    
                    return True
                else:
                    print(f"  Upload timed out after {max_wait} seconds")
                    print(f"  Current URL: {driver.current_url}")
                    print(f"  Page source preview: {driver.page_source[:500]}...")
                    return False
                    
            except Exception as e:
                print(f"  Error waiting for upload: {e}")
                return False
        else:
            print("  Could not find upload button")
            print(f"  Page source preview: {driver.page_source[:500]}...")
            return False
            
    except Exception as e:
        print(f"Upload error: {e}")
        return False

def main():
    """
    Main function to generate fake PNG files and upload them automatically
    """
    print("Fake PNG File Generator with Auto-Upload")
    print("Creating 80 MB fake PNG files and uploading to ghostfiles.uk")
    print("Press Ctrl+C to stop")
    print("-" * 60)
    
    # Setup browser
    print("Setting up headless browser...")
    driver = setup_browser()
    if not driver:
        print("Failed to setup browser. Continuing without upload functionality...")
        upload_enabled = False
    else:
        upload_enabled = True
        print("Browser setup successful!")
    
    file_count = 0
    total_size = 0
    upload_success_count = 0
    upload_fail_count = 0
    
    try:
        while True:
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"fake_image_{timestamp}_{file_count:04d}.png"
            
            print(f"Generating {filename}...", end=" ", flush=True)
            start_time = time.time()
            
            # Create the fake PNG file
            actual_size = create_fake_png(filename, 80)
            actual_size_mb = actual_size / (1024 * 1024)
            
            generation_time = time.time() - start_time
            file_count += 1
            total_size += actual_size
            
            print(f"✓ {actual_size_mb:.2f} MB ({generation_time:.2f}s)", end=" ")
            
            # Upload the file if browser is available
            if upload_enabled:
                print("Uploading...", end=" ", flush=True)
                upload_start = time.time()
                
                try:
                    if upload_file(driver, filename):
                        upload_success_count += 1
                        upload_time = time.time() - upload_start
                        print(f"✓ Uploaded ({upload_time:.2f}s)")
                    else:
                        upload_fail_count += 1
                        print("✗ Upload failed")
                except Exception as e:
                    if "no such window" in str(e) or "target window already closed" in str(e) or "Connection refused" in str(e) or "Max retries exceeded" in str(e):
                        print("✗ Browser session lost, attempting to restart...")
                        try:
                            driver.quit()
                        except:
                            pass
                        driver = setup_browser()
                        if driver:
                            print("  Browser restarted successfully")
                            upload_enabled = True
                        else:
                            print("  Failed to restart browser, disabling uploads")
                            upload_enabled = False
                        upload_fail_count += 1
                        print("✗ Upload failed (browser restarted)")
                    else:
                        upload_fail_count += 1
                        print(f"✗ Upload failed: {e}")
            else:
                print("(Upload disabled)")
            
            # Clean up the local file after upload (optional)
            if upload_enabled and os.path.exists(filename):
                os.remove(filename)
                print(f"  Local file {filename} removed")
            
            # Add random delay between uploads to avoid detection
            if upload_enabled:
                import random
                delay = random.uniform(5, 15)  # Random delay between 5-15 seconds
                print(f"  Waiting {delay:.1f}s before next upload...")
                time.sleep(delay)
            
            # Show statistics every 10 files
            if file_count % 10 == 0:
                total_size_mb = total_size / (1024 * 1024)
                print(f"\n--- Statistics ---")
                print(f"Files generated: {file_count}")
                print(f"Total size: {total_size_mb:.2f} MB")
                print(f"Average generation time: {generation_time:.2f}s")
                if upload_enabled:
                    print(f"Uploads successful: {upload_success_count}")
                    print(f"Uploads failed: {upload_fail_count}")
                    success_rate = (upload_success_count / (upload_success_count + upload_fail_count)) * 100 if (upload_success_count + upload_fail_count) > 0 else 0
                    print(f"Upload success rate: {success_rate:.1f}%")
                print("-" * 40)
            
    except KeyboardInterrupt:
        print(f"\n\nStopped by user (Ctrl+C)")
        print(f"Final statistics:")
        print(f"Total files generated: {file_count}")
        print(f"Total size: {total_size / (1024 * 1024):.2f} MB")
        if upload_enabled:
            print(f"Uploads successful: {upload_success_count}")
            print(f"Uploads failed: {upload_fail_count}")
        print(f"Files saved in: {os.getcwd()}")
        
    except Exception as e:
        print(f"\nError occurred: {e}")
        sys.exit(1)
    
    finally:
        # Clean up browser
        if driver:
            driver.quit()
            print("Browser closed.")

if __name__ == "__main__":
    main()
