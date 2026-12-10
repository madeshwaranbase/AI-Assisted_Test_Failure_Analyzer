def create_jira_draft(analysis) -> dict:
    return {
        "summary": f"[Test Failure] {analysis.test_name} - {analysis.category}",
        "description": (
            f"Automated failure analysis (draft; not submitted to Jira)\n\n"
            f"Test: {analysis.test_name}\nFramework: {analysis.framework}\n"
            f"Category: {analysis.category}\nConfidence: {analysis.confidence:.0%}\n\n"
            f"Likely root cause:\n{analysis.root_cause}\n\n"
            f"Suggested next steps:\n{analysis.recommendation}\n"
        ),
        "issue_type": "Bug", "status": "DRAFT"
    }
