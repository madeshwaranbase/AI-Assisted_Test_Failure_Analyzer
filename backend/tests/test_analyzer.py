from app.services.analyzer import rule_analysis

def test_assertion_is_functional():
    result = rule_analysis({"status":"failed", "framework":"pytest", "log":"AssertionError: expected 200 actual 500"})
    assert result["category"] == "functional"
    assert result["confidence"] > 0.5

def test_locator_is_script():
    result = rule_analysis({"status":"failed", "framework":"playwright", "log":"strict mode violation locator"})
    assert result["category"] == "script"

def test_passed_is_not_failure():
    result = rule_analysis({"status":"passed", "framework":"pytest", "log":""})
    assert result["confidence"] == 0.99
