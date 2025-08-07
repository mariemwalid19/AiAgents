import streamlit as st
import requests

st.set_page_config(
    page_title="Adaptive R&D Ecosystem Dashboard",
    layout="wide",
)

st.title("Adaptive R&D Ecosystem Launcher")
st.write(
    "Type any research question or topic below, hit **Generate Report**, "
    "and watch your agents work together to produce the report on-screen:"
)
st.markdown("---")

user_query = st.text_input("Enter your research prompt", "")
backend_url = st.text_input("Backend URL", "http://localhost:8000").rstrip("/")

if st.button("Generate Report"):
    if not user_query:
        st.error("Please type a prompt first")
    else:
        with st.spinner("Talking to your agents…"):
            try:
                endpoint = f"{backend_url}/generate?query={requests.utils.quote(user_query)}"
                resp = requests.get(endpoint, timeout=60)
                resp.raise_for_status()
                data = resp.json()
            except Exception as e:
                st.error(f"Failed to generate: {e}")
            else:
                st.success("Report generated!")
                report_content = data.get("report", "")
                if report_content:
                    st.markdown(report_content)
                else:
                    st.markdown("**Research Results**")
                    research = data.get("research", {})
                    news = research.get("news", [])
                    if news:
                        st.markdown("**News Articles:**")
                        for art in news:
                            title = art.get("title", "—")
                            source = art.get("source", {}).get("name", "") if isinstance(art.get("source"), dict) else art.get("source", "")
                            st.markdown(f"* {title} — *{source}*")
                    apis = research.get("public_apis", [])
                    if apis:
                        st.markdown("**Public APIs:**")
                        for api in apis:
                            name = api.get("API", "—")
                            desc = api.get("Description", "")
                            st.markdown(f"* **{name}**: {desc}")
                    st.markdown("**Analysis Summary**")
                    analysis = data.get("analysis", {})
                    if analysis:
                        for k, v in analysis.items():
                            key_formatted = k.replace('_', ' ').title()
                            st.markdown(f"* **{key_formatted}:** {v}")

st.markdown("---")