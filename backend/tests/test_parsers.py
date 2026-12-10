from app.services.parsers import parse_evidence

def test_parse_junit_failure():
    xml = b'''<testsuite tests="1"><testcase classname="tests.test_login" name="test_login"><failure message="AssertionError">expected 200 got 500</failure></testcase></testsuite>'''
    result = parse_evidence("report.xml", xml)
    assert result["status"] == "failed"
    assert "test_login" in result["test_name"]
    assert "AssertionError" in result["log"]

def test_detect_playwright():
    result = parse_evidence("run.log", b"Playwright locator timeout while waiting")
    assert result["framework"] == "playwright"

def test_json_result():
    result = parse_evidence("result.json", b'{"test_name":"test_checkout","status":"failed","log":"AssertionError"}')
    assert result["test_name"] == "test_checkout"
