import streamlit as st
from supabase import create_client
from engine import analyze_event, DEMO_SCENARIOS

# --------------------------------------------------
# إعداد الصفحة
# --------------------------------------------------
st.set_page_config(
    page_title="MED-SENTINEL ANSI",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ MED-SENTINEL ANSI")
st.caption("نموذج أولي تجريبي لحماية بيانات المرضى ومؤسسات الرعاية الصحية")

st.warning(
    "هذا نموذج توضيحي ببيانات اصطناعية فقط. "
    "ليس نظاماً إنتاجياً ولا يراقب مستشفى حقيقياً."
)

# --------------------------------------------------
# الاتصال بقاعدة البيانات
# --------------------------------------------------
try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
except Exception:
    st.error("تعذر الاتصال بإعدادات قاعدة البيانات. راجعي Streamlit Secrets.")
    st.stop()

# --------------------------------------------------
# تهيئة بيانات الجلسة
# --------------------------------------------------
session_defaults = {
    "access_token": None,
    "refresh_token": None,
    "last_result": None,
    "last_scenario": None
}

for key, default_value in session_defaults.items():
    if key not in st.session_state:
        st.session_state[key] = default_value

# --------------------------------------------------
# تسجيل الدخول
# --------------------------------------------------
user = None
user_id = None

if st.session_state["access_token"] and st.session_state["refresh_token"]:
    try:
        supabase.auth.set_session(
            st.session_state["access_token"],
            st.session_state["refresh_token"]
        )
        user_response = supabase.auth.get_user()
        user = user_response.user

        if user is not None:
            user_id = str(user.id)

    except Exception:
        st.session_state["access_token"] = None
        st.session_state["refresh_token"] = None
        st.session_state["last_result"] = None
        st.session_state["last_scenario"] = None
        st.rerun()

if user is None:
    st.subheader("🔐 تسجيل الدخول")
    st.write("سجّلي الدخول للوصول إلى ذاكرة ANSI الخاصة بك.")

    with st.form("login_form"):
        email = st.text_input("البريد الإلكتروني")
        password = st.text_input("كلمة المرور", type="password")
        login_clicked = st.form_submit_button("تسجيل الدخول")

    if login_clicked:
        try:
            login_response = supabase.auth.sign_in_with_password({
                "email": email.strip(),
                "password": password
            })

            if login_response.session:
                st.session_state["access_token"] = login_response.session.access_token
                st.session_state["refresh_token"] = login_response.session.refresh_token
                st.success("تم تسجيل الدخول بنجاح.")
                st.rerun()
            else:
                st.error("لم يتم إنشاء جلسة دخول. حاولي مرة أخرى.")

        except Exception:
            st.error("تعذر تسجيل الدخول. تحققي من البريد وكلمة المرور.")

    st.stop()

st.caption("تم تسجيل الدخول بنجاح.")

# --------------------------------------------------
# تسجيل الخروج
# --------------------------------------------------
if st.button("تسجيل الخروج"):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    for key in session_defaults:
        st.session_state[key] = None

    st.rerun()

# --------------------------------------------------
# التبويبات الرئيسية
# --------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "نظرة عامة",
    "محاكاة تهديد",
    "ذاكرة ANSI",
    "استمرارية الخدمات الصحية HCRI"
])

# --------------------------------------------------
# التبويب الأول: نظرة عامة
# --------------------------------------------------
with tab1:
    st.subheader("لوحة المراقبة التجريبية")

    col1, col2, col3 = st.columns(3)
    col1.metric("حالة المنصة", "تجريبية")
    col2.metric("مصادر البيانات", "اصطناعية")
    col3.metric("الإجراءات الذاتية", "معطلة")

    st.write(
        "تجمع الفكرة بين مؤشرات تهديد خارجية وسجلات أمن داخلية "
        "مصرح بها، ثم تربط الأدلة وتعرض تنبيهاً قابلاً للمراجعة البشرية."
    )

# --------------------------------------------------
# التبويب الثاني: محاكاة التهديد
# --------------------------------------------------
with tab2:
    st.subheader("اختاري سيناريو محاكاة")

    scenario_names = list(DEMO_SCENARIOS.keys())

    if scenario_names:
        selected_scenario = st.selectbox(
            "السيناريو",
            scenario_names
        )

        if st.button("حلّل السيناريو", key="analyze_scenario_button"):
            try:
                analysis_result = analyze_event(
                    DEMO_SCENARIOS[selected_scenario]
                )

                if isinstance(analysis_result, dict) and "risk_score" in analysis_result:
                    st.session_state["last_result"] = analysis_result
                    st.session_state["last_scenario"] = selected_scenario
                    st.success("اكتمل تحليل السيناريو.")
                else:
                    st.session_state["last_result"] = None
                    st.session_state["last_scenario"] = None
                    st.error("نتيجة التحليل غير مكتملة أو بصيغة غير متوقعة.")

            except Exception as error:
                st.error("تعذر تحليل السيناريو.")
                st.caption(str(error))

    else:
        st.warning("لا توجد سيناريوهات محاكاة في engine.py حالياً.")

    saved_result = st.session_state.get("last_result")

    if isinstance(saved_result, dict) and "risk_score" in saved_result:
        st.metric(
            "درجة الخطر التوضيحية",
            f'{saved_result["risk_score"]}/100'
        )

        st.write(
            "**التصنيف:**",
            saved_result.get("level", "غير محدد")
        )

        evidence_items = saved_result.get("evidence", [])
        if isinstance(evidence_items, list):
            evidence_text = "، ".join(str(item) for item in evidence_items)
        else:
            evidence_text = str(evidence_items)

        st.write("**الأدلة:**", evidence_text)
        st.write(
            "**التوصية:**",
            saved_result.get("recommendation", "لا توجد توصية.")
        )

        st.caption(
            "الدرجة ناتجة عن قواعد تجريبية وليست احتمالاً إحصائياً "
            "أو حكماً أمنياً مؤكداً."
        )
    else:
        st.info("اختاري سيناريو واضغطي «حلّل السيناريو» لعرض النتيجة.")

# --------------------------------------------------
# التبويب الثالث: ذاكرة ANSI
# --------------------------------------------------
with tab3:
    st.subheader("🧠 ذاكرة ANSI الدائمة")

    st.write(
        "تُحفظ ملاحظات التحقق في قاعدة البيانات "
        "وتُربط بحساب المستخدم المسجل."
    )

    note_text = st.text_input(
        "اكتبي ملاحظة التحقق",
        key="memory_note_input"
    )

    if st.button("حفظ الملاحظة في ذاكرة ANSI", key="save_memory_button"):
        try:
            latest_result = st.session_state.get("last_result")

            if not isinstance(latest_result, dict):
                latest_result = {}

            memory_record = {
                "user_id": user_id,
                "note": note_text.strip() or "تمت إضافة ملاحظة تحقق.",
                "scenario": st.session_state.get("last_scenario"),
                "risk_score": latest_result.get("risk_score"),
                "level": latest_result.get("level")
            }

            supabase.table("ansi_memory").insert(
                memory_record
            ).execute()

            st.success("تم حفظ الملاحظة في قاعدة البيانات.")
            st.rerun()

        except Exception:
            st.error(
                "تعذر حفظ الملاحظة. تحققي من وجود الأعمدة "
                "وسياسات الحماية في Supabase."
            )

    st.divider()
    st.subheader("الملاحظات المحفوظة")

    try:
        memory_response = (
            supabase.table("ansi_memory")
            .select("note, scenario, risk_score, level, created_at")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(50)
            .execute()
        )

        saved_memories = memory_response.data or []

        if saved_memories:
            for memory_item in saved_memories:
                st.write("📝", memory_item.get("note", ""))

                if memory_item.get("scenario"):
                    st.caption(
                        f'السيناريو: {memory_item.get("scenario")} | '
                        f'درجة الخطر: {memory_item.get("risk_score")} | '
                        f'التصنيف: {memory_item.get("level")}'
                    )

                st.caption(
                    f'تاريخ الحفظ: {memory_item.get("created_at", "غير متاح")}'
                )
                st.divider()
        else:
            st.info("لا توجد ملاحظات محفوظة حتى الآن.")

    except Exception:
        st.error("تعذر تحميل الذاكرة. تحققي من إعدادات قاعدة البيانات.")

# --------------------------------------------------
# التبويب الرابع: استمرارية الخدمات الصحية HCRI
# --------------------------------------------------
with tab4:
    st.subheader("🏥 مؤشر استمرارية الخدمات الصحية HCRI")

    st.write(
        "تقييم توضيحي للخدمات الصحية التي قد تتأثر "
        "بتهديد أو تعطل نظام رقمي."
    )

    service_options = [
        "الطوارئ",
        "المختبر",
        "الصيدلية",
        "سجلات المرضى"
    ]

    hcri_result = st.session_state.get("last_result")

    if not isinstance(hcri_result, dict) or "risk_score" not in hcri_result:
        st.info(
            "ابدئي أولاً بمحاكاة تهديد حتى يمكن تقييم "
            "تأثيره المحتمل على الخدمات الصحية."
        )
    else:
        st.write(
            "**السيناريو:**",
            st.session_state.get("last_scenario", "غير محدد")
        )

        st.metric(
            "درجة الخطر التوضيحية",
            f'{hcri_result["risk_score"]}/100'
        )

        st.divider()
        st.markdown("### خريطة اعتماد الخدمات الصحية")

        digital_system = st.text_input(
            "النظام الرقمي محل التقييم",
            value="نظام رقمي تجريبي",
            key="hcri_digital_system"
        )

        dependency_status = st.radio(
            "حالة المعلومات عن ارتباط النظام بالخدمات:",
            [
                "غير مكتملة",
                "تم التحقق من وجود علاقة",
                "لم تُثبت علاقة حتى الآن"
            ],
            key="hcri_dependency_status"
        )

        selected_services = st.multiselect(
            "الخدمات الصحية محل المراجعة",
            service_options,
            key="hcri_selected_services"
        )

        st.divider()

        if dependency_status == "غير مكتملة":
            st.warning(
                "تحذير احترازي مؤقت: المعلومات غير كافية "
                "لتحديد الخدمات المتأثرة. يجب التحقق البشري."
            )

            if selected_services:
                st.write("**الخدمات التي تحتاج إلى مراجعة:**")
                for service in selected_services:
                    st.write("•", service)

        elif dependency_status == "تم التحقق من وجود علاقة":
            if selected_services:
                st.warning(
                    "تأثير تشغيلي محتمل على الخدمات التالية:"
                )

                for service in selected_services:
                    st.write("•", service)

                st.info(
                    "هذه نتيجة تقييم افتراضي، وليست تأكيداً "
                    "على حدوث تعطّل فعلي."
                )
            else:
                st.info("حددي الخدمات المرتبطة بالنظام.")

        else:
            st.info(
                "لم تُثبت علاقة بين النظام والخدمات المختارة. "
                "هذا لا يعني أن الخدمات آمنة أو خالية من المخاطر."
            )

    st.caption(
        "HCRI Prototype: بيانات اصطناعية وتقييم توضيحي فقط. "
        "جميع النتائج تحتاج إلى مراجعة بشرية."
    )

# --------------------------------------------------
# نهاية التطبيق
# --------------------------------------------------
st.divider()
st.caption(
    "MED-SENTINEL ANSI Prototype 1.0 | "
    "لا تستخدم بيانات مرضى حقيقية."
)
