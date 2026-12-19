def classify_ticket(text):

    text = text.lower()

    # 1. Application Detection
    applications = {

        "HRMS": [
            "attendance", "leave", "employee",
            "hrms", "human resource"
        ],

        "CRM": [
            "customer", "crm", "client",
            "lead", "sales record"
        ],

        "PAYROLL": [
            "salary", "payslip", "payroll",
            "deduction", "bank details"
        ],

        "ERP": [
            "inventory", "purchase order",
            "stock", "erp", "procurement"
        ]
    }

    application = "Other"

    for app, keywords in applications.items():

        if any(word in text for word in keywords):
            application = app
            break

    # 2. Issue Classification

    if any(word in text for word in [
        "login", "log in", "sign in",
        "password", "authentication",
        "access denied", "locked account"
    ]):

        category = "Authentication"

    elif application == "PAYROLL" and any(
        word in text for word in [
            "salary", "payslip", "deduction",
            "payment", "bank details",
            "incorrect amount"
        ]
    ):

        category = "Payment Issue"

    elif any(word in text for word in [
        "system down", "system is down",
        "system outage", "not loading",
        "application failed", "application failure",
        "application error", "crash",
        "purchase order creation is failing",
        "leave application failed",
        "failed to submit", "unable to apply",
        "not opening", "server error",
        "production down"
    ]):

        category = "Application Error"

    elif any(word in text for word in [
        "missing", "not updated", "mismatch",
        "incorrect", "wrong record",
        "record not found"
    ]):

        category = "Data Issue"

    else:

        category = "General Query"

    # 3. Priority Detection

    high_priority = [
        "system down",
        "system is down",
        "security breach",
        "data loss",
        "all users",
        "critical",
        "system outage",
        "production down"
    ]

    low_priority = [
        "how to",
        "information",
        "suggestion",
        "general inquiry"
    ]

    if any(word in text for word in high_priority):

        priority = "High"

    elif any(word in text for word in low_priority):

        priority = "Low"

    else:

        priority = "Medium"

    return {
        "application": application,
        "category": category,
        "priority": priority
    }