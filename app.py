import streamlit as st
from engine import analyze_event, DEMO_SCENARIOS

st.set_page_config(page_title="MED-SENTINEL ANSI", page_icon="🛡️", layout="wide")
st.title("🛡️ MED-SENTINEL ANSI")
st.caption("نموذج أولي تجريبي لحماية بيانات المرضى ومؤسسات الرعاية الصحية")

st.warning("هذا نموذج توضيحي ببيانات اصطناعية فقط. ليس نظاماً إنتاجياً ولا يراقب مستشفى حقيقياً.")
tab1, tab2, tab3 = st.tabs(["نظرة عامة", "محاكاة تهديد", "ذاكرة ANSI"])

with tab1:
    st.subheader("لوحة المراقبة التجريبية")
    c1, c2, c3 = st.columns(3)
    c1.metric("حالة المنصة", "تجريبية")
    c2.metric("مصادر البيانات", "اصطناعية")
    c3.metric("الإجراءات الذاتية", "معطلة")
    st.write("تجمع الفكرة بين مؤشرات تهديد خارجية وسجلات أمن داخلية مصرح بها، ثم تربط الأدلة وتعرض تنبيهاً قابلاً للمراجعة البشرية.")

with tab2:
    st.subheader("اختاري سيناريو محاكاة")
    names = list(DEMO_SCENARIOS.keys())
    selected = st.selectbox("السيناريو", names)
    if st.button("حلّل السيناريو"):
        result = analyze_event(DEMO_SCENARIOS[selected])
        st.session_state["last_result"] = result
    if "last_result" in st.session_state:
        r = st.session_state["last_result"]
        st.metric("درجة الخطر التوضيحية", f'{r["risk_score"]}/100')
        st.write("**التصنيف:**", r["level"])
        st.write("**الأدلة:**", ", ".join(r["evidence"]))
        st.write("**التوصية:**", r["recommendation"])
        st.caption("الدرجة ناتجة عن قواعد تجريبية وليست احتمالاً إحصائياً أو حكماً أمنياً مؤكداً.")

with tab3:
    st.subheader("ذاكرة ANSI التجريبية")
    st.write("يسجل هذا النموذج ملاحظات التحقق داخل جلسة التطبيق فقط. لا يوجد تعلم ذاتي دائم أو تعديل تلقائي للنظام.")
    note = st.text_input("ملاحظة تحقق (اختياري)")
    if st.button("إضافة الملاحظة"):
        st.session_state.setdefault("ansi_notes", []).append(note or "تمت إضافة ملاحظة تحقق.")
    for i, item in enumerate(st.session_state.get("ansi_notes", []), 1):
        st.write(f"{i}. {item}")

st.divider()
st.caption("MED-SENTINEL ANSI Prototype 1.0 | لا تستخدم بيانات مرضى حقيقية.")
