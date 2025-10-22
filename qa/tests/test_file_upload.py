import os
from selenium.webdriver.common.by import By

def test_file_upload_send_keys(driver, base_url, tmp_path):
    # Use "Contact Us" which has a file input
    driver.get(base_url + "/contact_us")
    file_input = driver.find_element(By.NAME, "upload_file")
    f = tmp_path / "note.txt"
    f.write_text("hello from automation")
    file_input.send_keys(str(f))
    # No assert on server processing (site uses form submission), ensure path was set on input
    assert file_input.get_attribute("value") != ""
