"""
Covers:
- Pytest-BDD introduction
- Gherkin syntax mapping to Python
- Behavior Driven Python
"""
import json
from pathlib import Path
from pytest_bdd import scenarios, when, then, parsers

FEATURES_DIR = Path(__file__).resolve().parents[1] / "features"
scenarios("../features/login.feature")

@when(parsers.parse('I POST "{path}" with username_or_email "{user}" and password "{pwd}"'))
def i_post_login(client, path: str, user: str, pwd: str):
    payload = {"username_or_email": user, "password": pwd}
    client._last_response = client.post(path, json=payload)

@then(parsers.parse("the response status should be {code:d}"))
def check_status(client, code: int):
    assert client._last_response.status_code == code
