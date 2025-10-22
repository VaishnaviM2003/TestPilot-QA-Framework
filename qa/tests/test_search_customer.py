from qa.pages.products_page import ProductsPage

def test_product_search_basic(driver, base_url):
    pp = ProductsPage(driver, base_url)
    pp.open()
    pp.search("shirt")
    assert pp.result_count() > 0
