from selenium.webdriver.common.by import By

def test_window_and_multiple_windows(driver, base_url):
    driver.get(base_url + "/")
    # Open "View Product" in new tab via Ctrl+Enter (fallback: JS)
    link = driver.find_element(By.XPATH, "(//a[contains(@href,'/product_details')])[1]")
    driver.execute_script("window.open(arguments[0].href,'_blank');", link)
    handles = driver.window_handles
    assert len(handles) >= 2
    driver.switch_to.window(handles[-1])
    assert "Product Details" in driver.title or "Automation Exercise" in driver.title
    driver.close()
    driver.switch_to.window(handles[0])
