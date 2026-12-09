DEMO_SCENARIOS = {
    "دخول غير معتاد": {
        "unusual_login": True, "external_indicator": False,
        "internal_evidence": True, "source_reliability": "medium",
        "multiple_signals": False
    },
    "مؤشر خارجي مع دليل داخلي": {
        "unusual_login": True, "external_indicator": True,
        "internal_evidence": True, "source_reliability": "high",
        "multiple_signals": True
    },
    "مصدر خارجي ضعيف الموثوقية": {
        "unusual_login": False, "external_indicator": True,
        "internal_evidence": False, "source_reliability": "low",
        "multiple_signals": False
    },
    "نشاط داخلي متعدد المؤشرات": {
        "unusual_login": True, "external_indicator": False,
        "internal_evidence": True, "source_reliability": "medium",
        "multiple_signals": True
    }
}

def analyze_event(event):
    score = 0
    evidence = []
    if event.get("unusual_login"):
        score += 25
        evidence.append("محاولة دخول غير معتادة")
    if event.get("external_indicator"):
        score += 20
        evidence.append("وجود مؤشر تهديد خارجي")
    if event.get("internal_evidence"):
        score += 30
        evidence.append("وجود دليل أمني داخلي")
    if event.get("multiple_signals"):
        score += 15
        evidence.append("تعدد مؤشرات النشاط")
    reliability = event.get("source_reliability", "low")
    if reliability == "high":
        score += 10
        evidence.append("موثوقية المصدر مرتفعة")
    elif reliability == "low":
        score = max(0, score - 10)
        evidence.append("موثوقية المصدر منخفضة")
    score = min(100, score)
    if score >= 70:
        level = "مرتفع"
        recommendation = "إحالة التنبيه لفريق الأمن للتحقق العاجل؛ لا تنفيذ تلقائي."
    elif score >= 35:
        level = "متوسط"
        recommendation = "مراجعة السجلات ذات الصلة والتحقق من المؤشرات."
    else:
        level = "منخفض"
        recommendation = "مراقبة إضافية وجمع أدلة موثوقة قبل التصعيد."
    return {"risk_score": score, "level": level, "evidence": evidence,
            "recommendation": recommendation}
