# qa/keywords.py
# Tiny keyword-driven layer you can call from tests to demonstrate a hybrid approach.

def keyword_open(page_obj, path="/"):
    page_obj.open_path(path)

def keyword_type(page_obj, locator, text):
    el = page_obj.wait_visible(locator)
    el.clear()
    el.send_keys(text)

def keyword_click(page_obj, locator):
    page_obj.wait_clickable(locator).click()
