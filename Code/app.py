import streamlit as st
import os
import requests
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import numpy as np

from audio_utils import extract_audio_features, count_filler_words
from speech_to_text import load_whisper_model, transcribe_audio
from semantic_eval import load_semantic_model, calculate_similarity
from scoring_engine import evaluate_understanding
from report_generator import generate_pdf_report
from ai_feedback import generate_qualitative_feedback
from database import init_db, save_session_detailed, get_history_detailed
from audio_recorder_streamlit import audio_recorder
from streamlit_lottie import st_lottie
from text_utils import extract_and_match_keywords

# API Key
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
init_db()

st.set_page_config(page_title="Ultimate AI Tutor", layout="wide", page_icon="🎓")

def load_lottieurl(url: str):
    try:
        r = requests.get(url)
        return r.json() if r.status_code == 200 else None
    except:
        return None

# Custom CSS
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    html, body, [class*="css"] { font-family: 'Outfit', sans-serif; }
    .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%); color: #f1f5f9; }
    .stButton>button { background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 100%); color: white; border: none; border-radius: 8px; font-weight: 600; }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(139, 92, 246, 0.4); }
    h1, h2, h3 { background: linear-gradient(90deg, #93c5fd 0%, #d8b4fe 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .highlight-match { color: #2ecc71; font-weight: bold; background: rgba(46,204,113,0.1); padding: 2px 6px; border-radius: 4px; }
    .highlight-miss { color: #e74c3c; font-weight: bold; background: rgba(231,76,60,0.1); padding: 2px 6px; border-radius: 4px; }
    </style>
""", unsafe_allow_html=True)

lottie_ai = load_lottieurl("https://lottie.host/9f50f28e-5b12-42c2-b5e1-e613f1eb94be/w7kP8B7WlO.json")

col_title, col_lottie = st.columns([3, 1])
with col_title:
    st.title("🎓 VBCUA: The Ultimate AI Tutor")
with col_lottie:
    if lottie_ai: st_lottie(lottie_ai, height=100, key="ai_brain")

@st.cache_resource(show_spinner="Booting AI Core...")
def load_models():
    return load_whisper_model("base"), load_semantic_model()

if 'whisper_model' not in st.session_state:
    st.session_state.whisper_model, st.session_state.semantic_model = load_models()

tab1, tab2 = st.tabs(["🎙️ Interactive Tutor", "📈 Analytics & Teacher Dashboard"])

with tab1:
    st.sidebar.header("⚙️ Configuration")
    selected_lang_code = st.sidebar.selectbox("Spoken Language", {"English": "en", "Spanish": "es", "French": "fr"}.values())
    
    # Priority 12: Topic Selection
    predefined_topics = {
        "Machine Learning": "Machine Learning is a subset of AI that uses algorithms to allow computers to learn from data without being explicitly programmed.",
        "Cloud Computing": "Cloud computing is the on-demand delivery of IT resources over the Internet with pay-as-you-go pricing.",
        "Operating System": "An operating system is system software that manages computer hardware and software resources and provides common services for computer programs.",
        "Custom": ""
    }
    selected_topic = st.sidebar.selectbox("Select Topic", list(predefined_topics.keys()))
    reference_concept = st.sidebar.text_area("Reference Concept", predefined_topics[selected_topic], height=100)

    col_rec, col_up = st.columns(2)
    with col_rec:
        st.subheader("Direct Voice Input")
        audio_bytes = audio_recorder(text="Record", icon_name="microphone", icon_size="2x")
    with col_up:
        st.subheader("File Upload")
        uploaded_file = st.file_uploader("Upload Audio", type=['wav', 'mp3', 'm4a'])

    selected_audio = audio_bytes if audio_bytes and not uploaded_file else uploaded_file
    is_recorded = bool(audio_bytes and not uploaded_file)
        
    if selected_audio and reference_concept:
        if st.button("🚀 Analyze Explanation", type="primary", use_container_width=True):
            temp_path = "temp_audio.wav"
            try:
                if is_recorded:
                    with open(temp_path, "wb") as f: f.write(selected_audio)
                else:
                    with open("orig.wav", "wb") as f: f.write(selected_audio.getbuffer())
                    import pydub; import imageio_ffmpeg; pydub.AudioSegment.converter = imageio_ffmpeg.get_ffmpeg_exe()
                    pydub.AudioSegment.from_file("orig.wav").export(temp_path, format="wav")
            except Exception as e:
                st.error("Audio format error."); st.stop()

            with st.status("🧠 AI Tutor is analyzing...", expanded=True) as status:
                features = extract_audio_features(temp_path)
                transcript = transcribe_audio(st.session_state.whisper_model, temp_path, selected_lang_code)
                filler_stats = count_filler_words(transcript)
                sim_score = calculate_similarity(st.session_state.semantic_model, transcript, reference_concept)
                
                final_scores = evaluate_understanding(sim_score, filler_stats['filler_ratio'], features)
                ai_feedback = generate_qualitative_feedback(GEMINI_API_KEY, transcript, reference_concept)
                keywords = extract_and_match_keywords(reference_concept, transcript)
                
                report_path = "VBCUA_Report.pdf"
                generate_pdf_report(report_path, transcript, reference_concept, final_scores, features['y'], features['sr'], ai_feedback)
                
                save_session_detailed({'name': 'audio.wav', 'path': temp_path}, reference_concept, transcript, features, filler_stats, sim_score, final_scores, json.dumps(ai_feedback) if isinstance(ai_feedback, dict) else str(ai_feedback), report_path)
                status.update(label="Analysis Complete!", state="complete", expanded=False)
                if final_scores['final_score'] >= 80: st.balloons()
            
            # Display Priority 1: Explainable Score
            st.markdown(f"<h2 style='text-align: center; color: {final_scores['color_hex']}'>Score: {final_scores['final_score']}/100 - {final_scores['classification']}</h2>", unsafe_allow_html=True)
            
            st.markdown("### Score Breakdown")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Semantic Match", final_scores['breakdown']['Semantic Match'])
            c2.metric("Speech Fluency", final_scores['breakdown']['Speech Fluency'])
            c3.metric("Pacing", final_scores['breakdown']['Pacing (Pauses)'])
            c4.metric("Energy", final_scores['breakdown']['Energy & Volume'])

            st.divider()

            col_fb, col_kw = st.columns([2, 1])
            with col_fb:
                # Priority 8 & 16: Structured AI Feedback & Follow-up Tutor
                st.subheader("🎓 AI Tutor Feedback")
                if isinstance(ai_feedback, dict) and 'error' not in ai_feedback:
                    st.success(f"**Strengths:** {ai_feedback.get('strengths', '')}")
                    st.error(f"**Weaknesses:** {ai_feedback.get('weaknesses', '')}")
                    st.info(f"**Missing Concepts:** {ai_feedback.get('missing_concepts', '')}")
                    st.warning(f"**Real-world Analogy:** {ai_feedback.get('real_world_example', '')}")
                    st.markdown("### ❓ Next Challenge:")
                    st.info(f"**{ai_feedback.get('follow_up_question', '')}**")
                else:
                    st.write(ai_feedback)

            with col_kw:
                # Priority 2: Missing Concepts & Keywords
                st.subheader("Expected Concepts")
                for kw, found in keywords.items():
                    if found:
                        st.markdown(f"<span class='highlight-match'>{kw} ✅</span>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<span class='highlight-miss'>{kw} ❌</span>", unsafe_allow_html=True)
                
                # Priority 6 & 14: Confidence and Voice Quality
                st.subheader("Voice Quality Metrics")
                st.markdown(f"**Overall Quality:** {final_scores.get('voice_quality', 'N/A')}")
                st.progress(int(sim_score * 100), text=f"Semantic Confidence: {int(sim_score*100)}%")

            st.divider()
            
            # Priority 10: Audio Timeline
            st.subheader("Audio Activity Timeline")
            st.markdown(features.get('timeline_html', 'N/A'), unsafe_allow_html=True)
            
            with open(report_path, "rb") as f:
                st.download_button("📄 Download Official PDF Report", f, "VBCUA_Report.pdf", "application/pdf")

with tab2:
    st.header("📈 Dashboard")
    is_teacher = st.sidebar.checkbox("Enable Teacher Dashboard (Aggregated View)")
    
    history_data = get_history_detailed()
    if not history_data:
        st.info("No logs found.")
    else:
        df = pd.DataFrame(history_data)
        
        # Priority 3: KPI Cards
        st.subheader("Key Performance Indicators")
        k1, k2, k3 = st.columns(3)
        k1.metric("Total Attempts", len(df))
        k2.metric("Average Score", f"{df['final_score'].mean():.1f}")
        k3.metric("Highest Score", df['final_score'].max())
        
        # Priority 4: Better Charts (Plotly)
        st.subheader("Evaluation Trends")
        fig_line = px.line(df, x='date_time', y=['final_score', 'semantic_score'], markers=True, title="Score History")
        fig_line.update_layout(template="plotly_dark")
        st.plotly_chart(fig_line, use_container_width=True)
        
        c_pie, c_data = st.columns(2)
        with c_pie:
            fig_pie = px.pie(df, names='classification', title="Understanding Levels", hole=0.4, color='classification', 
                             color_discrete_map={'Strong Understanding':'#2ecc71', 'Moderate Understanding':'#f39c12', 'Poor Understanding':'#e74c3c'})
            fig_pie.update_layout(template="plotly_dark")
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with c_data:
            st.markdown("### Raw Data")
            st.dataframe(df[['date_time', 'classification', 'final_score']])
            
            # Priority 13: Download History CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("💾 Download Full History (CSV)", csv, "vbcua_history.csv", "text/csv")
