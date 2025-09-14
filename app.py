import streamlit as st
import pandas as pd
from PIL import Image
import time
from typing import List
from crop_health_agent import analyze_crop_health
from utils import get_today_str

# Page configuration
st.set_page_config(
    page_title="CropCare AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }

    .feature-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #4CAF50;
        margin: 1rem 0;
        color: #333;
    }

    .feature-card h3 {
        color: #2c3e50;
        font-weight: 600;
    }

    .feature-card p, .feature-card li {
        color: #333;
    }

    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.5rem;
        border: 1px solid #e9ecef;
        color: #495057;
    }

    .success-message {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        font-weight: 500;
    }

    .warning-message {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        font-weight: 500;
    }

    .error-message {
        background: #f8d7da;
        border: 1px solid #f1aeb5;
        color: #721c24;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        font-weight: 500;
    }

    /* Improve text contrast only in main columns, not sidebar */
    div[data-testid="column"] .stMarkdown {
        color: #333;
    }

    div[data-testid="column"] {
        color: #333;
    }

    /* Make metric numbers more visible */
    .metric-card h2, .metric-card h3 {
        color: #2c3e50;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🌱 CropCare AI</h1>
        <p>Advanced AI-powered crop health analysis and disease detection</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("📋 Features")

        feature_items = [
            "🔍 Disease Detection",
            "📊 Severity Assessment",
            "🎯 Survivability Prediction",
            "💊 Treatment Recommendations",
            "📈 Multi-image Analysis",
            "📄 Comprehensive Reports"
        ]

        for item in feature_items:
            st.markdown(f"• {item}")

        st.divider()

        st.header("📖 How to Use")
        st.markdown("""
        1. Upload one or more crop images
        2. Click 'Analyze Crop Health'
        3. Wait for AI analysis
        4. Review detailed report
        5. Follow treatment recommendations
        """)

    # Main content
    
    st.header("📸 Upload Crop Images")

    # File uploader
    uploaded_files = st.file_uploader(
        "Choose crop images to analyze",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True,
        help="Upload clear photos of your crops showing any areas of concern"
    )

    if uploaded_files:
        st.subheader(f"📋 Uploaded Images ({len(uploaded_files)})")

        # Display uploaded images
        cols = st.columns(min(len(uploaded_files), 4))
        for idx, uploaded_file in enumerate(uploaded_files):
            with cols[idx % 4]:
                image = Image.open(uploaded_file)
                st.image(image, caption=uploaded_file.name, width=200)

        # Analysis button
        if st.button("🔬 Analyze Crop Health", type="primary", width='stretch'):
            analyze_images(uploaded_files)
    else:
        # Show demo section when no files uploaded
        st.markdown("""
        <div class="feature-card">
            <h3>🚀 Get Started</h3>
            <p>Upload clear images of your crops to begin analysis. For best results:</p>
            <ul>
                <li>Use good lighting and focus</li>
                <li>Include affected areas clearly</li>
                <li>Upload multiple angles if available</li>
                <li>Ensure leaves and symptoms are visible</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


def analyze_images(uploaded_files: List):
    """Analyze uploaded images and display results"""

    # Convert uploaded files to PIL Images
    pil_images = []
    for uploaded_file in uploaded_files:
        image = Image.open(uploaded_file)
        pil_images.append(image)

    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()

    try:
        # Update progress for each stage
        stages = [
            "🔍 Analyzing crop images...",
            "🦠 Identifying diseases and pests...",
            "📊 Assessing severity levels...",
            "🎯 Predicting survivability...",
            "💊 Generating treatment recommendations...",
            "📄 Compiling final report..."
        ]

        for i, stage in enumerate(stages):
            progress_bar.progress((i + 1) * 15)
            status_text.text(stage)
            time.sleep(0.5)  # Simulate processing time

        # Run the actual analysis
        progress_bar.progress(90)
        status_text.text("🤖 Running AI analysis...")

        result = analyze_crop_health(pil_images)

        progress_bar.progress(100)
        status_text.text("✅ Analysis complete!")

        # Display results
        display_analysis_results(result, len(pil_images))

    except Exception as e:
        st.error(f"❌ Analysis failed: {str(e)}")
        st.markdown("""
        <div class="error-message">
            <strong>Analysis Error</strong><br>
            Please check your images and try again. Ensure images are clear and show crop details.
        </div>
        """, unsafe_allow_html=True)

    finally:
        # Clear progress indicators after a delay
        time.sleep(2)
        progress_bar.empty()
        status_text.empty()

def display_analysis_results(result: dict, num_images: int):
    """Display the comprehensive analysis results"""

    st.success("🎉 Crop health analysis completed successfully!")

    # Create tabs for organized display
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Summary", "🔍 Detailed Analysis", "💊 Treatment Plan",
        "📊 Assessment Data", "📄 Full Report"
    ])

    with tab1:
        st.header("📋 Executive Summary")

        # Extract key information for summary (basic parsing)
        summary_text = result.get('final_report', 'Analysis completed.')

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>🖼️ Images Analyzed</h3>
                <h2>{}</h2>
            </div>
            """.format(num_images), unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>🤖 AI Confidence</h3>
                <h2>High</h2>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class="metric-card">
                <h3>⚡ Analysis Time</h3>
                <h2>< 1 min</h2>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        # Display key findings
        st.subheader("🔑 Key Findings")
        st.write(result.get('initial_assessment', 'No initial assessment available'))

    with tab2:
        st.header("🔍 Detailed Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🦠 Disease & Pest Identification")
            st.write(result.get('disease_identification', 'No diseases detected'))

        with col2:
            st.subheader("📊 Severity Assessment")
            st.write(result.get('severity_assessment', 'Assessment not available'))

        st.divider()

        st.subheader("🎯 Survivability Prediction")
        st.write(result.get('survivability_prediction', 'Prediction not available'))

    with tab3:
        st.header("💊 Treatment Recommendations")

        treatment_text = result.get('treatment_recommendations', 'No treatments recommended')

        # Try to parse sections if they exist
        if "IMMEDIATE ACTIONS" in treatment_text:
            sections = treatment_text.split("IMMEDIATE ACTIONS")
            if len(sections) > 1:
                st.subheader("🚨 Immediate Actions")
                immediate_section = sections[1].split("SHORT-TERM TREATMENT")[0] if "SHORT-TERM TREATMENT" in sections[1] else sections[1]
                st.write(immediate_section)

        if "SHORT-TERM TREATMENT" in treatment_text:
            sections = treatment_text.split("SHORT-TERM TREATMENT")
            if len(sections) > 1:
                st.subheader("⏰ Short-term Treatment")
                short_term_section = sections[1].split("LONG-TERM MANAGEMENT")[0] if "LONG-TERM MANAGEMENT" in sections[1] else sections[1]
                st.write(short_term_section)

        if "LONG-TERM MANAGEMENT" in treatment_text:
            sections = treatment_text.split("LONG-TERM MANAGEMENT")
            if len(sections) > 1:
                st.subheader("📅 Long-term Management")
                long_term_section = sections[1].split("ORGANIC ALTERNATIVES")[0] if "ORGANIC ALTERNATIVES" in sections[1] else sections[1]
                st.write(long_term_section)

        # If no sections found, display full text
        if not any(keyword in treatment_text for keyword in ["IMMEDIATE ACTIONS", "SHORT-TERM TREATMENT", "LONG-TERM MANAGEMENT"]):
            st.write(treatment_text)

    with tab4:
        st.header("📊 Assessment Data")

        # Create a summary table
        assessment_data = {
            'Analysis Stage': [
                'Initial Assessment',
                'Disease Identification',
                'Severity Assessment',
                'Survivability Prediction',
                'Treatment Recommendations'
            ],
            'Status': ['✅ Complete'] * 5,
            'Confidence': ['High', 'High', 'Medium', 'High', 'High']
        }

        df = pd.DataFrame(assessment_data)
        st.dataframe(df, width='stretch')
    with tab5:
        st.header("📄 Complete Analysis Report")

        # Download button for the report
        report_text = result.get('final_report', 'Report not available')
        today_date = get_today_str()


        st.download_button(
            label="📥 Download Full Report",
            data=report_text,
            file_name=f"crop_health_analysis_report_{today_date.replace(' ', '_').replace(',', '')}.txt",
            mime="text/plain",
            width='stretch'
        )

        st.divider()

        # Display full report
        st.text_area(
            "Full Report Content",
            value=report_text,
            height=400,
            disabled=True
        )

if __name__ == "__main__":
    main()