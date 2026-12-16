"""UI strings (EN / AR). Arabic copy taken from the Figma 'Arabic — RTL' canvas where it
exists; entries marked [AR-DRAFT] were not in the design file and need native review."""

S = {
 "app": ("Agri-Edge MENA", "Agri-Edge MENA"),
 "step_of": ("Step {n} of 3", "الخطوة {n} من 3"),
 "common_q": ("Common Questions", "الأسئلة العامة"),
 "continue_disease": ("Continue to Disease Classification", "المتابعة إلى تصنيف الأمراض"),
 "select_err": ("Please select a valid option before continuing.", "يرجى اختيار خيار صالح قبل المتابعة."),  # [AR-DRAFT]
 # nav
 "back": ("Back", "رجوع"), "skip": ("Skip", "تخطي"), "next": ("Next", "التالي"),
 # stepper
 "st_disease": ("Disease Classification", "تصنيف الأمراض"),
 "st_watering": ("Watering Assessment", "تقييم الري"),
 "st_nutrient": ("Nutrient Screening", "فحص العناصر الغذائية"),
 # disease
 "disease_title": ("Disease Classification", "تصنيف الأمراض"),
 "add_photo": ("Add Tomato Leaf Photo", "أضف صورة ورقة طماطم"),
 "take_photo": ("Take Photo", "التقاط صورة"),
 "gallery": ("Choose from Gallery", "اختيار من المعرض"),
 "photo_selected": ("Leaf Photo Selected", "تم اختيار صورة الورقة"),
 "replace": ("Replace Image", "استبدال الصورة"),
 "remove": ("Remove Image", "إزالة الصورة"),
 "photo_required": ("Add a leaf photo or tap Skip to continue.", "أضف صورة ورقة أو اضغط تخطي للمتابعة."),  # [AR-DRAFT]
 "disease_sub": ("Provide a photo of a tomato leaf for disease classification. Your photo stays on this device until the final step.",
                 "قدّم صورة لورقة طماطم لتصنيف الأمراض. تبقى صورتك محفوظة على هذا الجهاز حتى الخطوة النهائية."),  # EN: [EN-DRAFT] (EN frame has no subtitle)
 "photo_hint": ("Choose a clear, well-lit photo of a single tomato leaf.", "اختر صورة واضحة وجيدة الإضاءة لورقة طماطم واحدة."),  # EN: [EN-DRAFT]
 "photo_note": ("Photos are saved locally on your device while you complete the three steps. Final submission happens after Nutrient Screening.",
                "تُحفظ الصور محلياً على جهازك أثناء إكمال الخطوات الثلاث. يتم الإرسال النهائي بعد فحص العناصر الغذائية."),  # EN: [EN-DRAFT]
 "staged_chip": ("Staged", "مجهّزة"),  # EN: [EN-DRAFT]
 "staged_msg": ("Photo staged locally. Tap Next to continue to Watering Assessment.",
                "تم تجهيز الصورة محلياً. اضغط على التالي للمتابعة إلى تقييم الري."),  # EN: [EN-DRAFT]
 "soil_suffix": (" soil", ""),
 "upload_label": ("Upload a leaf photo", "ارفع صورة الورقة"),  # [AR-DRAFT]
 # watering
 "w_title": ("Watering Assessment", "تقييم الري"),
 "w_sub": ("Record your soil, plant, and irrigation observations. All answers stay on this device until the final step.",
           "سجّل ملاحظاتك حول التربة والنبات والري. تبقى جميع الإجابات محفوظة على هذا الجهاز حتى الخطوة النهائية."),
 "ctx_title": ("Shared Context (C01–C04)", "السياق المشترك (C01–C04)"),  # [AR-DRAFT]
 "ctx_reused": ("Reused from session setup:", "مأخوذ من إعداد الجلسة:"),  # [AR-DRAFT]
 "sec_a": ("Section A — Root-Zone Observations", "القسم أ — ملاحظات منطقة الجذور"),
 "sec_a_hint": ("Check soil beneath the surface in the active root zone, not just the dry crust. Inspect a few representative places near plants without damaging roots.",
                "افحص التربة تحت السطح في منطقة الجذور النشطة، وليس القشرة السطحية الجافة فقط. تفقّد عدة مواضع ممثلة بالقرب من النباتات دون إتلاف الجذور."),
 "sec_b": ("Section B — Plant Condition", "القسم ب — حالة النبات"),
 "sec_c": ("Section C — Watering History", "القسم ج — سجل الري"),
 "addl": ("Additional Conditions", "ظروف إضافية"),
 "addl_sub": ("Optional observations that help provide more context.", "ملاحظات اختيارية تساعد في توضيح السياق."),
 "optional": ("OPTIONAL", "اختياري"),
 "local_note": ("Observations are saved locally as you answer. Final submission happens after Nutrient Screening.",
                "تُحفظ الملاحظات محلياً أثناء الإجابة. يتم الإرسال النهائي بعد فحص العناصر الغذائية."),
 # nutrient
 "n_title": ("Nutrient Screening", "فحص العناصر الغذائية"),
 "n_sub": ("Answer a few questions about your tomato plant's leaf symptoms and growing conditions.",
           "أجب عن بعض الأسئلة حول أعراض أوراق نبات الطماطم وظروف الزراعة."),
 "n_sec1": ("Leaf Symptoms", "أعراض الأوراق"),
 "n_sec2": ("Plant Condition", "حالة النبات"),
 "n_sec3": ("Other Possible Causes", "أسباب محتملة أخرى"),
 "n_sec3_hint": ("Checks for non-nutrient explanations such as disease, spread, or root-zone moisture.",
                 "يتحقق من التفسيرات غير الغذائية مثل الأمراض أو الانتشار أو رطوبة منطقة الجذور."),
 "n_sec4": ("Additional Information", "معلومات إضافية"),
 "section": ("SECTION", "القسم"),
 "answered": ("answered", "تمت الإجابة"),  # [AR-DRAFT]
 "guide_symptoms": ("Visual Guide: Leaf Symptom Patterns", "الدليل البصري: أنماط أعراض الأوراق"),
 "guide_yellow": ("Visual Guide: Yellowing Patterns", "الدليل البصري: أنماط الاصفرار"),  # [AR-DRAFT]
 "guide_uniform": ("Uniform Yellowing — the whole leaf turns pale or yellow, veins included.",
                   "اصفرار متجانس — تتحول الورقة بأكملها إلى الشحوب أو الأصفر بما فيها العروق."),  # [AR-DRAFT]
 "guide_between": ("Yellow Between Green Veins — tissue yellows while the veins stay green.",
                   "اصفرار بين العروق الخضراء — يصفر النسيج بينما تبقى العروق خضراء."),  # [AR-DRAFT]
 "guide_text": ("Older lower leaves vs. younger upper leaves · whole-leaf vs. between-veins · edges and tips scorched · curled or distorted new growth.",
                "الأوراق السفلية الأكبر سناً مقابل العلوية الأصغر سناً · الورقة كاملة مقابل بين العروق · حواف وأطراف محترقة · نمو جديد ملتف أو مشوه."),  # [AR-DRAFT]
 "n01_skip": ("Leaf symptom details (N02–N08) skipped automatically.", "تم تخطي تفاصيل أعراض الأوراق (N02–N08) تلقائياً."),
 "reuse_w12": ("Reuses W01/W02 when current and for the same plant.", "تُعاد الاستفادة من إجابات W01/W02 عندما تكون حديثة وللنبات نفسه."),
 "reuse_w3": ("Reuses W03 when current and for the same plant.", "تُعاد الاستفادة من إجابة W03 عندما تكون حديثة وللنبات نفسه."),
 "n11_conflict": ('In N11, "No" cannot be selected together with "Dark/brown spots". Uncheck one to continue.',
                  'في N11، لا يمكن اختيار "لا" مع "بقع داكنة / بنية". ألغِ تحديد أحدهما للمتابعة.'),  # [AR-DRAFT]
 # review
 "ready": ("Ready to Submit", "جاهز للإرسال"),
 "final_sub": ("Final Submission", "الإرسال النهائي"),
 "final_sub_text": ("Only completed modules will be included in your assessment request.",
                    "ستُدرج الوحدات المكتملة فقط في طلب التقييم."),
 "included": ("Included Assessment Modules", "وحدات التقييم المضمنة"),
 "photo_staged": ("Photo staged", "تم تجهيز الصورة"),
 "completed": ("Completed", "مكتمل"),
 "skipped": ("Skipped", "تم التخطي"),
 "skipped_note": ("Skipped modules are excluded from backend analysis.", "تُستبعد الوحدات المتخطاة من التحليل."),
 "crop": ("Crop", "المحصول"),
 "submit": ("Submit Assessment", "إرسال التقييم"),
 "submitting": ("Submitting assessment…", "جارٍ إرسال التقييم…"),
 # results
 "mock_badge": ("MOCK BACKEND DATA", "بيانات تجريبية من الخادم"),
 "r_title": ("Assessment Results", "نتائج التقييم"),
 "r_sub": ("Unified decision-support summary returned by the backend for your submitted modules.",
           "ملخص موحد لدعم القرار أعاده الخادم للوحدات التي أرسلتها."),
 "r_preview": ("Preview Result State (Mock)", "معاينة حالة النتيجة (تجريبي)"),
 "r_summary": ("Assessment Summary", "ملخص التقييم"),
 "r_summary_text": ("Each completed module is reported independently below based on your submitted photo and observations.",
                    "يُعرض كل نموذج مكتمل بشكل مستقل أدناه استناداً إلى صورتك وملاحظاتك."),
 "m_disease": ("Disease", "الأمراض"), "m_watering": ("Watering", "الري"), "m_nutrients": ("Nutrients", "العناصر"),
 "submitted_photo": ("Submitted Photo", "الصورة المرسلة"),
 "gradcam": ("Grad-CAM Overlay", "طبقة Grad-CAM"),
 "r_explain": ("Backend Explanation & Advice", "شرح ونصائح الخادم"),
 "r_evidence": ("Evidence & Next Steps", "الأدلة والخطوات التالية"),
 "r_next": ("Recommended Next Steps", "الخطوات التالية الموصى بها"),
 "r_sources": ("Source References & Submitted Info", "المراجع والمعلومات المرسلة"),
 "r_disclaimer": ("These results provide preliminary decision support based on reported observations. They are not a confirmed agronomic diagnosis. Expert assessment and suitable testing may be required.",
                  "تقدم هذه النتائج دعماً أولياً للقرار استناداً إلى الملاحظات المبلغ عنها، وهي ليست تشخيصاً زراعياً مؤكداً. قد يلزم تقييم خبير وإجراء فحوصات مناسبة."),
 "r_note": ("Note: The proposed V4 screening rules have not been independently expert-validated.",
            "ملاحظة: لم يتم التحقق من قواعد الفحص المقترحة (V4) بشكل مستقل من قبل خبراء."),
 "r_restart": ("Start New Assessment", "بدء تقييم جديد"),
 "observed": ("observed_evidence", "observed_evidence"),
}


def s(key: str, lang: str, **kw) -> str:
    en, ar = S[key]
    txt = ar if lang == "ar" else en
    return txt.format(**kw) if kw else txt
