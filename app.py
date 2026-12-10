

import streamlit as st
from supabase import create_client
from engine import analyze_event, DEMO_SCENARIOS

# إعداد الصفحة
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

# الاتصال بقاعدة البيانات
try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"]
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception:
    st.error("تعذر الاتصال بإعدادات قاعدة البيانات. راجعي Streamlit Secrets.")
    st.stop()

# تسجيل الدخول
if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if st.session_state.access_token and st.session_state.refresh_token:
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
        user_response = supabase.auth.get_user()
        user = user_response.user
        user_id = str(user.id)
    except Exception:
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.rerun()
else:
    user = None
    user_id = None

if user is None:
    st.subheader("🔐 تسجيل الدخول")
    st.write("سجّلي الدخول للوصول إلى ذاكرة ANSI الخاصة بك.")

    with st.form("login_form"):
        email = st.text_input("البريد الإلكتروني")
        password = st.text_input("كلمة المرور", type="password")
        login_clicked = st.form_submit_button("تسجيل الدخول")

    if login_clicked:
        try:
            response = supabase.auth.sign_in_with_password({
                "email": email.strip(),
                "password": password
            })

            if response.session:
                st.session_state.access_token = response.session.access_token
                st.session_state.refresh_token = response.session.refresh_token
                st.success("تم تسجيل الدخول بنجاح.")
                st.rerun()
            else:
                st.error("لم يتم إنشاء جلسة دخول. حاولي مرة أخرى.")

        except Exception:
            st.error("تعذر تسجيل الدخول. تحققي من البريد وكلمة المرور.")

    st.stop()

# عرض المستخدم المسجل
st.caption("تم تسجيل الدخول بنجاح.")

if st.button("تسجيل الخروج"):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.rerun()

# التبويبات الرئيسية
tab1, tab2, tab3 = st.tabs([
    "نظرة عامة",
    "محاكاة تهديد",
    "ذاكرة ANSI"
])

with tab1:
    st.subheader("لوحة المراقبة التجريبية")

    c1, c2, c3 = st.columns(3)
    c1.metric("حالة المنصة", "تجريبية")
    c2.metric("مصادر البيانات", "اصطناعية")
    c3.metric("الإجراءات الذاتية", "معطلة")

    st.write(
        "تجمع الفكرة بين مؤشرات تهديد خارجية وسجلات أمن داخلية "
        "مصرح بها، ثم تربط الأدلة وتعرض تنبيهاً قابلاً للمراجعة البشرية."
    )

with tab2:
    st.subheader("اختاري سيناريو محاكاة")

    names = list(DEMO_SCENARIOS.keys())
    selected = st.selectbox("السيناريو", names)

    if st.button("حلّل السيناريو"):
        result = analyze_event(DEMO_SCENARIOS[selected])
        st.session_state["last_result"] = result
        st.session_state["last_scenario"] = selected

    if "last_result" in st.session_state:
        r = st.session_state["last_result"]

        st.metric(
            "درجة الخطر التوضيحية",
            f'{r["risk_score"]}/100'
        )

        st.write("**التصنيف:**", r["level"])
        st.write("**الأدلة:**", ", ".join(r["evidence"]))
        st.write("**التوصية:**", r["recommendation"])

        st.caption(
            "الدرجة ناتجة عن قواعد تجريبية وليست احتمالاً إحصائياً "
            "أو حكماً أمنياً مؤكداً."
        )

with tab3:
    st.subheader("🧠 ذاكرة ANSI الدائمة")

    st.write(
        "تُحفظ ملاحظات التحقق في قاعدة البيانات "
        "وتُربط بحساب المستخدم المسجل."
    )

    note = st.text_input("اكتبي ملاحظة التحقق")

    if st.button("حفظ الملاحظة في ذاكرة ANSI"):
        try:
            last_result = st.session_state.get("last_result", {})

            memory_record = {
                "user_id": user_id,
                "note": note.strip() or "تمت إضافة ملاحظة تحقق.",
                "scenario": st.session_state.get("last_scenario"),
                "risk_score": last_result.get("risk_score"),
                "level": last_result.get("level")
            }

            supabase.table("ansi_memory").insert(
                memory_record
            ).execute()

            st.success("تم حفظ الملاحظة في قاعدة البيانات.")
            st.rerun()

        except Exception:
            st.error(
                "تعذر حفظ الملاحظة. تحققي من وجود عمود user_id "
                "وسياسات الحماية في Supabase."
            )

    st.divider()
    st.subheader("الملاحظات المحفوظة")

    try:
        result = (
            supabase.table("ansi_memory")
            .select("note, scenario, risk_score, level, created_at")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(50)
            .execute()
        )

        memories = result.data or []

        if memories:
            for item in memories:
                st.write("📝", item["note"])

                if item.get("scenario"):
                    st.caption(
                        f'السيناريو: {item["scenario"]} | '
                        f'درجة الخطر: {item.get("risk_score")} | '
                        f'التصنيف: {item.get("level")}'
                    )

                st.caption(f'تاريخ الحفظ: {item["created_at"]}')
                st.divider()
        else:
            st.info("لا توجد ملاحظات محفوظة حتى الآن.")

    except Exception:
        st.error("تعذر تحميل الذاكرة. تحققي من إعدادات قاعدة البيانات.")

st.divider()
st.caption(
    "MED-SENTINEL ANSI Prototype 1.0 | "
    "لا تستخدم بيانات مرضى حقيقية."
)
