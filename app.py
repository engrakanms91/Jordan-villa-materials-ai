import json
import os
import streamlit as st
from google import genai

st.set_page_config(
    page_title="مستشار مواد بناء الفلل في الأردن",
    page_icon="🏡",
    layout="wide",
)

st.title("🏡 مستشار مواد بناء الفلل في الأردن")
st.caption("مساعد ذكي لمقارنة وخيارات مواد البناء والتشطيب للسوق الأردني")

# قراءة مفتاح Gemini من Secrets أو البيئة
api_key = None
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
elif os.environ.get("GEMINI_API_KEY"):
    api_key = os.environ.get("GEMINI_API_KEY")

# تحميل قاعدة بيانات المواد بأمان
materials_data = None
json_path = "jordan_villa_materials.json"
if os.path.exists(json_path):
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content:
                materials_data = json.loads(content)
    except Exception as e:
        st.warning(f"تعذر قراءة ملف البيانات حالياً: {e}")

with st.sidebar:
    st.header("حالة النظام")
    st.write("مفتاح Gemini:", "✅ متوفر" if api_key else "❌ غير مضاف في Secrets")
    st.write("ملف المواد:", "✅ محمّل" if materials_data else "⚠️ فارغ أو غير مكتمل")

if not api_key:
    st.info("أضف `GEMINI_API_KEY` داخل **Settings -> Secrets** في Streamlit Community Cloud لتفعيل الاستشارات الذكية.")

prompt = st.text_area(
    "اكتب سؤالك حول مواد البناء أو التشطيب لفيلا في الأردن:",
    placeholder="مثال: ما أفضل خيارات العزل الحراري والحجر الأردني لفيلا في عمّان ضمن ميزانية متوسطة؟",
    height=120,
)

if st.button("احصل على الاستشارة", type="primary"):
    if not api_key:
        st.error("يرجى إضافة `GEMINI_API_KEY` في إعدادات Secrets أولاً.")
    elif not prompt.strip():
        st.warning("يرجى كتابة سؤالك أولاً.")
    else:
        try:
            client = genai.Client(api_key=api_key)
            context_text = (
                json.dumps(materials_data, ensure_ascii=False)
                if materials_data
                else "لا توجد بيانات JSON محمّلة حالياً؛ اعتمد على خبرتك في سوق مواد البناء السكنية في الأردن."
            )
            full_prompt = (
                "أنت مهندس ومستشار متخصص في مواد بناء وتشطيب الفلل السكنية في الأردن. "
                "قدّم إجابة عملية، منظمة، وواضحة باللغة العربية.\n\n"
                f"بيانات المواد المرجعية:\n{context_text}\n\n"
                f"سؤال المستخدم:\n{prompt}"
            )
            with st.spinner("جاري إعداد الاستشارة..."):
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=full_prompt,
                )
            st.markdown("### 💡 التوصية والاستشارة")
            st.markdown(response.text)
        except Exception as e:
            st.error(f"حدث خطأ أثناء الاتصال بـ Gemini: {e}")
