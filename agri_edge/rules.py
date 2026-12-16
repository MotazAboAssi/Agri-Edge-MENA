"""Mock 'backend' for the Results screen. Mirrors the design's V4 result contract
(status_id, rule_id, evidence, warnings, missing fields, next steps) and its 10 preview states.
Replace `evaluate()` with a real API call when the backend is available."""
from dataclasses import dataclass, field

B = lambda en, ar: {"en": en, "ar": ar}  # bilingual text

SCENARIOS = [  # (id, EN, AR) — from the design's #scenario-select inventory
    ("all", "All 3 Services Completed", "اكتمال جميع الخدمات الثلاث"),
    ("no_disease", "Disease Classification Skipped", "تخطي تصنيف الأمراض"),
    ("no_water", "Watering Assessment Skipped", "تخطي تقييم الري"),
    ("no_nutrient", "Nutrient Screening Skipped", "تخطي فحص العناصر الغذائية"),
    ("insufficient", "Insufficient Information", "معلومات غير كافية"),
    ("unsupported", "Unsupported Crop / System", "محصول / نظام زراعة غير مدعوم"),
    ("conflict", "Conflicting Evidence", "أدلة متعارضة"),
    ("mixed", "Multiple Nutrient Patterns (Mixed)", "أنماط عناصر غذائية متعددة (مختلطة)"),
    ("excess", "Excess Moisture Risk", "خطر الرطوبة الزائدة"),
    ("no_signs", "No Obvious Nutrient Signs", "لا توجد علامات واضحة لنقص العناصر"),
]


@dataclass
class Module:
    state: str                      # completed | skipped | alert
    title: dict = field(default_factory=dict)
    status_id: str = ""
    rule_id: str = ""
    kind: str = "info"              # info | warn | err | ok  (card accent)
    text: dict = field(default_factory=dict)
    evidence: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    missing: list = field(default_factory=list)
    steps: list = field(default_factory=list)


def _disease(photo: bool) -> Module:
    if not photo:
        return Module("skipped")
    return Module("completed", B("Late Blight", "اللفحة المتأخرة"), "late_blight", "", "warn",
        B("Visual pattern aligns with Late Blight (backend-reported). Field inspection is needed because lighting and leaf angle can affect classification.",
          "النمط البصري يتوافق مع اللفحة المتأخرة (حسب الخادم). يلزم فحص ميداني لأن الإضاءة وزاوية الورقة قد تؤثران على التصنيف."),
        steps=[B("Inspect neighbouring plants for water-soaked lesions.", "افحص النباتات المجاورة بحثاً عن بقع مشبعة بالماء."),
               B("Confirm with a local extension officer before treating.", "تأكد مع المرشد الزراعي المحلي قبل المعالجة.")])


def _watering(a: dict) -> Module:
    if a.get("_skipped"):
        return Module("skipped")
    # RULE-W-04 text is about *midday* wilting, so W05 must say so
    dry, wilt = a.get("W01") == "dry", a.get("W04") in ("mild", "severe") and a.get("W05") == "midday"
    if a.get("W01") == "saturated" or a.get("W03") == "standing":
        return Module("completed", B("Excess Moisture Risk", "خطر الرطوبة الزائدة"), "excess_moisture_risk", "RULE-W-07", "warn",
            B("Very wet soil or standing water raises root-stress and disease risk.",
              "التربة شديدة الرطوبة أو المياه الراكدة ترفع خطر إجهاد الجذور والأمراض."),
            evidence=[B("Soil moisture / drainage reported as saturated or standing water.", "تم الإبلاغ عن تشبع التربة أو ركود المياه.")],
            steps=[B("Pause irrigation and improve drainage.", "أوقف الري وحسّن التصريف.")])
    if dry and wilt:
        return Module("completed", B("Possible Watering Need", "حاجة محتملة للري"), "possible_watering_need", "RULE-W-04", "info",
            B("Dry root-zone soil paired with midday wilting suggests the plant may need watering.",
              "تربة منطقة الجذور الجافة مع الذبول وقت الظهيرة تشير إلى أن النبات قد يحتاج إلى الري."),
            evidence=[B("Root-zone soil: dry (W01).", "تربة منطقة الجذور: جافة (W01)."),
                      B("Wilting reported (W04/W05).", "تم الإبلاغ عن ذبول (W04/W05).")],
            steps=[B("Irrigate and re-check wilting in the cooler evening hours.", "اروِ النبات وأعد فحص الذبول في ساعات المساء الأبرد.")])
    return Module("completed", B("No Clear Watering Issue", "لا توجد مشكلة ري واضحة"), "no_watering_issue", "RULE-W-00", "ok",
        B("Reported observations do not point to a watering problem.", "لا تشير الملاحظات المبلغ عنها إلى مشكلة في الري."))


def _nutrient(a: dict) -> Module:
    if a.get("_skipped"):
        return Module("skipped")
    yellow = "yellow" in a.get("N03", [])
    if a.get("N01") == "no":
        return Module("completed", B("No Obvious Nutrient Signs", "لا توجد علامات واضحة لنقص العناصر"), "no_nutrient_signs", "RULE-N-00", "ok",
            B("No abnormal leaf symptoms were reported.", "لم يتم الإبلاغ عن أعراض غير طبيعية على الأوراق."))
    if a.get("N01") == "yes" and a.get("N02") == "older" and yellow and a.get("N04") == "between_veins" and a.get("N05") == "greener":
        return Module("completed", B("Possible Mg Symptoms", "أعراض محتملة لنقص المغنيسيوم"), "possible_mg_symptoms", "RULE-MG-01", "warn",
            B("Possible Magnesium (Mg) symptoms. Visual patterns are not a confirmed nutrient deficiency.",
              "أعراض محتملة لنقص المغنيسيوم (Mg). الأنماط البصرية ليست نقصاً غذائياً مؤكداً."),
            evidence=[B("Older lower leaves (N02), yellow (N03), between veins (N04), greener veins (N05).",
                        "الأوراق السفلية الأكبر سناً (N02)، أصفر (N03)، بين العروق (N04)، عروق أكثر خضرة (N05).")],
            warnings=[B("Alternative causes (such as root stress or disease) remain possible when unknown answers are present.",
                        "تبقى أسباب بديلة (مثل إجهاد الجذور أو المرض) ممكنة عند وجود إجابات غير معروفة.")],
            missing=[B("Soil pH (N18) and lab tissue test (N19) not provided.", "لم يتم تقديم pH التربة (N18) ولا فحص الأنسجة (N19).")],
            steps=[B("Confirm soil moisture, then arrange a lab tissue test.", "تأكد من رطوبة التربة ثم رتّب فحصاً مخبرياً للأنسجة."),
                   B("Consult an agronomist before applying magnesium.", "استشر مهندساً زراعياً قبل إضافة المغنيسيوم.")])
    if a.get("N01") == "yes" and not a.get("N02") and not a.get("N03"):
        return Module("alert", B("Insufficient Information", "معلومات غير كافية"), "insufficient_info", "RULE-N-98", "warn",
            B("Missing leaf-age or pattern.", "نقص في عمر الورقة أو النمط."))
    return Module("completed", B("Possible Nutrient Pattern", "نمط غذائي محتمل"), "possible_nutrient_pattern", "RULE-N-10", "info",
        B("Symptoms may relate to nutrition, but the pattern is not specific enough for a single likely cause.",
          "قد ترتبط الأعراض بالتغذية لكن النمط غير محدد بما يكفي لسبب واحد محتمل."),
        warnings=[B("Alternative causes (root / water stress, disease) remain possible.", "تبقى أسباب بديلة (إجهاد الجذور أو الماء، المرض) ممكنة.")])


SKIPPED = Module("skipped")

# Answers behind the design's "All 3 Services Completed" reference screen (watering need + Mg pattern)
REFERENCE = {"W01": "dry", "W04": "mild", "W05": "midday", "N01": "yes", "N02": "older",
             "N03": ["yellow"], "N04": "between_veins", "N05": "greener"}


def evaluate(answers: dict, skipped: set, has_photo: bool, scenario: str | None) -> dict:
    """Return {'scenario': id, 'banner': (kind, text)|None, 'disease':Module, 'watering':..., 'nutrient':...}."""
    a_w = dict(answers, _skipped="watering" in skipped)
    a_n = dict(answers, _skipped="nutrient" in skipped)
    d = _disease(has_photo and "disease" not in skipped)
    w, n = _watering(a_w), _nutrient(a_n)

    auto = "all"
    if answers.get("C01") == "other":
        auto = "unsupported"
    elif d.state == "skipped":
        auto = "no_disease"
    elif w.state == "skipped":
        auto = "no_water"
    elif n.state == "skipped":
        auto = "no_nutrient"
    elif w.status_id == "excess_moisture_risk":
        auto = "excess"
    elif n.status_id == "no_nutrient_signs":
        auto = "no_signs"
    elif n.state == "alert":
        auto = "insufficient"
    sc = scenario or auto

    # QA switcher shows the design's reference mock data; the automatic state uses the real answers
    src = REFERENCE if scenario else answers
    d0, w0, n0 = _disease(True), _watering(dict(src, _skipped=False)), _nutrient(dict(src, _skipped=False))
    out = {"scenario": sc, "auto": auto, "banner": None}
    if sc == "all":
        out |= {"disease": d0, "watering": w0, "nutrient": n0}
    elif sc == "no_disease":
        out |= {"disease": SKIPPED, "watering": w0, "nutrient": n0}
    elif sc == "no_water":
        out |= {"disease": d0, "watering": SKIPPED, "nutrient": n0}
    elif sc == "no_nutrient":
        out |= {"disease": d0, "watering": w0, "nutrient": SKIPPED}
    else:
        out |= {"disease": d0, "watering": w0, "nutrient": n0}
    # scenario-specific overlays
    if sc == "insufficient":
        out["banner"] = ("warn", B("Insufficient Information — Missing leaf-age or pattern.", "معلومات غير كافية — نقص في عمر الورقة أو النمط."))
    elif sc == "unsupported":
        out["banner"] = ("err", B("Unsupported Scope — Outside V4 tomato scope.", "نطاق غير مدعوم — خارج نطاق V4 للطماطم."))
        out["disease"] = out["watering"] = out["nutrient"] = SKIPPED
    elif sc == "conflict":
        out["banner"] = ("warn", B("Conflicting Evidence — Soil is reported dry while leaf signs point to excess moisture. Confirm moisture & lab test.",
                                   "أدلة متعارضة — التربة جافة حسب التقرير بينما تشير الأوراق إلى رطوبة زائدة. تأكد من الرطوبة وأجرِ فحصاً مخبرياً."))
    elif sc == "mixed":
        out["banner"] = ("info", B("Multiple Nutrient Patterns — more than one pattern matches; no single cause is selected.",
                                   "أنماط غذائية متعددة — يتطابق أكثر من نمط ولم يُحدد سبب واحد."))
    elif sc == "excess":
        out["watering"] = _watering({"W01": "saturated"})
    elif sc == "no_signs":
        out["nutrient"] = _nutrient({"N01": "no"})
    return out
