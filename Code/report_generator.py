from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
import matplotlib.pyplot as plt
import os
import numpy as np
import datetime

def generate_pdf_report(report_path: str, transcript: str, reference: str, score_data: dict, y, sr, ai_feedback: dict):
    """
    Generate a highly professional PDF report with the evaluation summary and waveform.
    Priority 9: PDF Improvement
    """
    waveform_path = "waveform_temp.png"
    plt.figure(figsize=(8, 3))
    plt.plot(np.linspace(0, len(y)/sr, len(y)), y, color=score_data['color_hex'])
    plt.title("Acoustic Waveform Profile")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.tight_layout()
    plt.savefig(waveform_path)
    plt.close()
    
    doc = SimpleDocTemplate(report_path, pagesize=letter)
    styles = getSampleStyleSheet()
    Story = []
    
    # Title & Timestamp
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    Story.append(Paragraph("<b>VBCUA Enterprise Assessment Report</b>", styles['Title']))
    Story.append(Paragraph(f"Generated At: {current_time}", styles['Normal']))
    Story.append(Spacer(1, 12))
    
    # Concept & Transcript
    Story.append(Paragraph(f"<b>Reference Concept:</b> {reference}", styles['Normal']))
    Story.append(Spacer(1, 12))
    Story.append(Paragraph(f"<b>Student Transcript:</b> {transcript}", styles['Normal']))
    Story.append(Spacer(1, 12))
    
    # Scores
    Story.append(Paragraph(f"<b>Classification:</b> {score_data['classification']} (Voice Quality: {score_data.get('voice_quality', 'N/A')})", styles['Heading3']))
    Story.append(Paragraph(f"<b>Final Score:</b> {score_data['final_score']}/100", styles['Normal']))
    
    # Detailed Breakdown
    if 'breakdown' in score_data:
        Story.append(Paragraph("<b>Detailed Breakdown:</b>", styles['Heading4']))
        for k, v in score_data['breakdown'].items():
            Story.append(Paragraph(f" - {k}: {v}", styles['Normal']))
            
    Story.append(Spacer(1, 12))
    
    # AI Tutor Summary
    if isinstance(ai_feedback, dict) and "strengths" in ai_feedback:
        Story.append(Paragraph("<b>AI Tutor Feedback:</b>", styles['Heading3']))
        Story.append(Paragraph(f"<b>Strengths:</b> {ai_feedback.get('strengths', '')}", styles['Normal']))
        Story.append(Paragraph(f"<b>Weaknesses:</b> {ai_feedback.get('weaknesses', '')}", styles['Normal']))
        Story.append(Paragraph(f"<b>Missing Concepts:</b> {ai_feedback.get('missing_concepts', '')}", styles['Normal']))
        Story.append(Paragraph(f"<b>Real World Example:</b> {ai_feedback.get('real_world_example', '')}", styles['Normal']))
        Story.append(Spacer(1, 12))
        Story.append(Paragraph(f"<b>Tutor's Follow-up Question:</b> {ai_feedback.get('follow_up_question', '')}", styles['Heading4']))
    
    Story.append(Spacer(1, 12))
    
    # Waveform Image
    Story.append(Paragraph("<b>Audio Acoustic Analysis:</b>", styles['Normal']))
    Story.append(Spacer(1, 12))
    Story.append(Image(waveform_path, width=400, height=150))
    
    # Footer
    Story.append(Spacer(1, 30))
    Story.append(Paragraph("<i>Report generated automatically by VBCUA Engine.</i>", styles['Normal']))
    
    # Build PDF
    doc.build(Story)
    
    # Cleanup temp image
    if os.path.exists(waveform_path):
        os.remove(waveform_path)
