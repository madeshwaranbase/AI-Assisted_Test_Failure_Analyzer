import json, re, zipfile, io
from defusedxml import ElementTree as ET

SUPPORTED = {".xml", ".json", ".txt", ".log", ".md"}

def parse_evidence(filename: str, raw: bytes) -> dict:
    name = filename.lower()
    text = raw.decode("utf-8", errors="replace")
    if name.endswith(".zip"):
        return parse_zip(raw)
    if name.endswith(".xml"):
        return parse_junit(text)
    if name.endswith(".json"):
        try:
            data = json.loads(text)
            return {"framework": data.get("framework", "json"), "test_name": data.get("test_name", data.get("name", "JSON test result")),
                    "status": str(data.get("status", "failed")).lower(), "log": data.get("log", data.get("message", text)),
                    "metadata": data if isinstance(data, dict) else {"raw": data}}
        except json.JSONDecodeError:
            pass
    return {"framework": detect_framework(text), "test_name": extract_test_name(text),
            "status": "failed" if looks_failed(text) else "unknown", "log": text[:100000],
            "metadata": {"bytes": len(raw)}}

def parse_junit(text: str) -> dict:
    root = ET.fromstring(text)
    cases = root.findall(".//testcase")
    failed = next((c for c in cases if c.find("failure") is not None or c.find("error") is not None), None)
    case = failed or (cases[0] if cases else None)
    if case is None:
        return {"framework": "junit", "test_name": "JUnit report", "status": "unknown", "log": text[:100000], "metadata": {"tests": 0}}
    problem = case.find("failure")
    if problem is None:
        problem = case.find("error")
    log = ""
    if problem is not None:
        log = (problem.attrib.get("message", "") + "\n" + (problem.text or ""))[:100000]
    return {"framework": "pytest/junit", "test_name": case.attrib.get("classname", "") + "." + case.attrib.get("name", "unknown"),
            "status": "failed" if failed is not None else "passed", "log": log or text[:100000],
            "metadata": {"tests": len(cases), "classname": case.attrib.get("classname", "")}}

def parse_zip(raw: bytes) -> dict:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = [n for n in z.namelist() if not n.startswith("/") and ".." not in n.split("/") and not n.endswith("/")]
        candidates = [n for n in names if n.lower().endswith((".xml", ".json", ".log", ".txt"))]
        if not candidates:
            raise ValueError("ZIP contains no supported evidence files")
        selected = candidates[0]
        return parse_evidence(selected, z.read(selected))

def detect_framework(text: str) -> str:
    t = text.lower()
    if "playwright" in t or "locator." in t: return "playwright"
    if "selenium" in t or "webdriver" in t: return "selenium"
    if "pytest" in t: return "pytest"
    return "text-log"

def extract_test_name(text: str) -> str:
    for pattern in (r"FAILED\s+([^\s]+)", r"::([^\s]+)", r"test[_\w]+"):
        match = re.search(pattern, text, re.I)
        if match: return match.group(1)
    return "Unknown test"

def looks_failed(text: str) -> bool:
    t = text.lower()
    return any(x in t for x in ("assertionerror", "traceback", "failed", "exception", "timeout"))
