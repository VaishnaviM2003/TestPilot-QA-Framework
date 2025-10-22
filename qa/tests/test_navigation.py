def test_navigation_commands(driver, base_url):
    driver.get(base_url)
    driver.get(base_url + "/products")
    assert "Products" in driver.title
    driver.back()
    driver.forward()
    driver.refresh()
