from typing import TypedDict, List, Union
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langchain_tavily import TavilySearch
from utils import create_llm, get_today_str
import base64
import io
from PIL import Image


class CropAnalysisState(TypedDict):
    """State object for the crop analysis workflow"""
    images: List[Union[str, Image.Image]]
    image_data_urls: List[str]
    initial_assessment: str
    disease_identification: str
    severity_assessment: str
    survivability_prediction: str
    treatment_recommendations: str
    final_report: str


def prepare_image_from_path(image_path: str) -> str:
    """Convert image file to base64 data URL for ChatGoogleGenerativeAI"""
    img = Image.open(image_path)
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"


def prepare_image_from_pil(pil_image: Image.Image) -> str:
    """Convert PIL Image object to base64 data URL for ChatGoogleGenerativeAI"""
    buffer = io.BytesIO()
    pil_image.save(buffer, format='JPEG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"


def prepare_image(image: Union[str, Image.Image]) -> str:
    """Convert image (file path or PIL object) to base64 data URL"""
    if isinstance(image, str):
        return prepare_image_from_path(image)
    elif isinstance(image, Image.Image):
        return prepare_image_from_pil(image)
    else:
        raise ValueError(f"Unsupported image type: {type(image)}")


def prepare_images(images: List[Union[str, Image.Image]]) -> List[str]:
    """Convert multiple images (file paths or PIL objects) to base64 data URLs"""
    return [prepare_image(img) for img in images]


def image_preparation_node(state: CropAnalysisState) -> CropAnalysisState:
    """Prepare images for analysis - runs first to avoid concurrent updates"""
    if not state.get("image_data_urls"):
        state["image_data_urls"] = prepare_images(state["images"])
    return state


def image_analysis_node(state: CropAnalysisState) -> CropAnalysisState:
    """Initial comprehensive crop health assessment from multiple images"""
    vision_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    # Images are already prepared by image_preparation_node
    # Create a copy to avoid modifying shared state
    current_state = dict(state)

    if len(current_state["image_data_urls"]) == 1:
        prompt = """Analyze this crop image and provide a comprehensive initial assessment. Include:

        1. Crop type identification
        2. Overall health status (healthy/moderate/poor)
        3. Growth stage assessment
        4. Environmental conditions visible (lighting, soil, spacing)
        5. Any visible abnormalities or concerns
        6. General crop vigor and appearance

        Provide detailed observations in a structured format."""
    else:
        prompt = f"""Analyze these {len(state["image_data_urls"])} crop images and provide a comprehensive initial assessment. Include:

        1. Crop type identification (consistent across images?)
        2. Overall health status comparison across images
        3. Growth stage assessment
        4. Environmental conditions visible
        5. Any visible abnormalities or concerns in each image
        6. General crop vigor patterns across images
        7. Consistency or variations between images

        Number each image analysis (Image 1, Image 2, etc.) and provide detailed observations."""

    content = [{"type": "text", "text": prompt}]
    for image_url in current_state["image_data_urls"]:
        content.append({
            "type": "image_url",
            "image_url": {"url": image_url}
        })

    message = HumanMessage(content=content)

    result = vision_llm.invoke([message])

    # Update state normally since we're now sequential
    state["initial_assessment"] = result.content
    return state


def disease_identification_node(state: CropAnalysisState) -> CropAnalysisState:
    """Focused disease and pest detection from multiple images"""

    vision_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    # Images should already be prepared by image_preparation_node
    # Create a copy to avoid modifying shared state
    current_state = dict(state)

    if len(current_state["image_data_urls"]) == 1:
        prompt = """Focus specifically on disease and pest identification in this crop image. Look for:

        DISEASES:
        - Fungal infections (spots, blights, rusts, powdery mildew)
        - Bacterial diseases (bacterial spots, wilts, cankers)
        - Viral infections (mosaic patterns, stunting, yellowing)

        PESTS:
        - Insect damage (holes, chewing marks, discoloration)
        - Mite damage (stippling, webbing)
        - Other pest indicators

        DEFICIENCIES:
        - Nutrient deficiency symptoms (yellowing patterns, necrosis)
        - Water stress indicators

        For each issue identified, specify:
        - Type and name of disease/pest/deficiency
        - Affected areas of the plant
        - Visible symptoms and severity
        - Confidence level in identification

        If no issues are detected, state "No significant diseases, pests, or deficiencies detected."
        """
    else:
        prompt = f"""Focus specifically on disease and pest identification across these {len(state["image_data_urls"])} crop images. Look for:

        DISEASES:
        - Fungal infections (spots, blights, rusts, powdery mildew)
        - Bacterial diseases (bacterial spots, wilts, cankers)
        - Viral infections (mosaic patterns, stunting, yellowing)

        PESTS:
        - Insect damage (holes, chewing marks, discoloration)
        - Mite damage (stippling, webbing)
        - Other pest indicators

        DEFICIENCIES:
        - Nutrient deficiency symptoms (yellowing patterns, necrosis)
        - Water stress indicators

        For each image and each issue identified, specify:
        - Image number where the issue appears
        - Type and name of disease/pest/deficiency
        - Affected areas of the plant
        - Visible symptoms and severity
        - Confidence level in identification
        - Consistency across multiple images

        Compare findings across images and note any progression or variation patterns.
        """

    content = [{"type": "text", "text": prompt}]
    for image_url in current_state["image_data_urls"]:
        content.append({
            "type": "image_url",
            "image_url": {"url": image_url}
        })

    message = HumanMessage(content=content)

    result = vision_llm.invoke([message])

    # Update state normally since we're now sequential
    state["disease_identification"] = result.content
    return state


def severity_assessment_node(state: CropAnalysisState) -> CropAnalysisState:
    """Assess severity of identified issues using text LLM"""
    text_llm = create_llm()

    # Extract key points to reduce context size
    initial_summary = state['initial_assessment'][:500] + "..." if len(state['initial_assessment']) > 500 else state['initial_assessment']
    disease_summary = state['disease_identification'][:800] + "..." if len(state['disease_identification']) > 800 else state['disease_identification']

    prompt = f"""Assess severity of crop issues based on analysis:

    Health Status: {initial_summary}

    Diseases Found: {disease_summary}

    Provide concise assessment:
    • Severity score (0-100)
    • Affected area %
    • Stage: early/moderate/advanced
    • Urgency: low/medium/high/critical
    • Survival risk level

    Format: Brief structured metrics only."""

    result = text_llm.invoke(prompt)
    state["severity_assessment"] = result.content

    return state


def survivability_prediction_node(state: CropAnalysisState) -> CropAnalysisState:
    """Predict crop survivability and recovery probability"""
    text_llm = create_llm()

    # Use only severity assessment for focused analysis
    severity_summary = state['severity_assessment'][:400] + "..." if len(state['severity_assessment']) > 400 else state['severity_assessment']

    prompt = f"""Predict crop survivability based on severity analysis:

    Severity Data: {severity_summary}

    Provide key metrics:
    • Survivability: __%
    • Recovery timeline: __ days/weeks
    • With treatment: __%
    • Without treatment: __%
    • Critical factors (max 3)
    • Point of no return signs

    Format: Concise data points only."""

    result = text_llm.invoke(prompt)

    # Return partial update for parallel execution
    return {"survivability_prediction": result.content}


def treatment_recommendation_node(state: CropAnalysisState) -> CropAnalysisState:
    """Generate comprehensive treatment recommendations with current research"""
    text_llm = create_llm()
    search_tool = TavilySearch(max_results=3)

    # Use focused context - only disease and severity data
    disease_summary = state['disease_identification'][:600] + "..." if len(state['disease_identification']) > 600 else state['disease_identification']
    severity_summary = state['severity_assessment'][:300] + "..." if len(state['severity_assessment']) > 300 else state['severity_assessment']

    # Get current date for up-to-date searches
    current_date = get_today_str()
    current_year = current_date.split()[-1]  # Extract year from date string

    # Extract key diseases for search with current year
    disease_keywords = ""
    if "fungal" in disease_summary.lower() or "blight" in disease_summary.lower():
        disease_keywords = f"crop fungal disease treatment {current_year}"
    elif "bacterial" in disease_summary.lower():
        disease_keywords = f"crop bacterial disease treatment {current_year}"
    elif "pest" in disease_summary.lower() or "insect" in disease_summary.lower():
        disease_keywords = f"crop pest control treatment {current_year}"
    else:
        disease_keywords = f"crop disease treatment recommendations {current_year}"

    # Search for current treatment information
    search_results = ""
    try:
        current_treatments = search_tool.invoke(disease_keywords)
        search_results = "\n".join([f"• {result['content'][:200]}" for result in current_treatments])
    except Exception:
        search_results = "Current research not available"

    prompt = f"""Generate treatment plan based on findings and current research as of {current_date}:

    Diseases: {disease_summary}
    Severity: {severity_summary}

    Current Research ({current_year}): {search_results}

    Provide structured plan with current {current_year} methods:

    IMMEDIATE (0-24h):
    • Top 2-3 urgent actions

    SHORT-TERM (1-7 days):
    • Specific treatments with current {current_year} best practices
    • Application details

    LONG-TERM:
    • Monitoring plan
    • Prevention steps

    ORGANIC OPTIONS:
    • Natural alternatives based on latest {current_year} research

    Format: Bullet points, actionable steps with current {current_year} methods."""

    result = text_llm.invoke(prompt)

    # Return partial update for parallel execution
    return {"treatment_recommendations": result.content}


def report_generation_node(state: CropAnalysisState) -> CropAnalysisState:
    """Generate comprehensive final report"""
    text_llm = create_llm()

    # Get current date for report header
    current_date = get_today_str()

    # Use summaries instead of full content
    initial_key = state['initial_assessment'][:300] + "..." if len(state['initial_assessment']) > 300 else state['initial_assessment']
    disease_key = state['disease_identification'][:400] + "..." if len(state['disease_identification']) > 400 else state['disease_identification']

    prompt = f"""Create crop health analysis report dated {current_date}:

    FINDINGS:
    Crop Status: {initial_key}
    Diseases: {disease_key}
    Severity: {state['severity_assessment']}
    Prognosis: {state['survivability_prediction']}
    Treatment: {state['treatment_recommendations']}

    Generate professional report with current date {current_date}:

    CROP HEALTH ANALYSIS REPORT
    Date: {current_date}

    EXECUTIVE SUMMARY
    • Health status & key concerns
    • Priority actions

    FINDINGS
    • Disease identification
    • Severity levels

    PROGNOSIS
    • Recovery outlook
    • Timeline

    TREATMENT PLAN
    • Immediate steps
    • Ongoing care

    PREVENTION
    • Future strategies

    Format: Professional, concise, actionable with proper date references."""

    result = text_llm.invoke(prompt)
    state["final_report"] = result.content

    return state

workflow = StateGraph(CropAnalysisState)

# Add nodes
workflow.add_node("image_preparation", image_preparation_node)
workflow.add_node("image_analysis", image_analysis_node)
workflow.add_node("disease_identification", disease_identification_node)
workflow.add_node("severity_assessment", severity_assessment_node)
workflow.add_node("survivability_prediction", survivability_prediction_node)
workflow.add_node("treatment_recommendations", treatment_recommendation_node)
workflow.add_node("report_generation", report_generation_node)

workflow.add_edge(START, "image_preparation")
workflow.add_edge("image_preparation", "image_analysis")
workflow.add_edge("image_analysis", "disease_identification")
workflow.add_edge("disease_identification", "severity_assessment")
workflow.add_edge("severity_assessment", "survivability_prediction")
workflow.add_edge("severity_assessment", "treatment_recommendations")
workflow.add_edge(["survivability_prediction", "treatment_recommendations"], "report_generation")
workflow.add_edge("report_generation", END)

agent =  workflow.compile()


def analyze_crop_health(images: Union[str, Image.Image, List[Union[str, Image.Image]]]) -> dict:
    """Main function to analyze crop health from single or multiple images (file paths or PIL objects)"""

    if isinstance(images, (str, Image.Image)):
        images = [images]

    initial_state = CropAnalysisState(
        images=images,
    )
    result = agent.invoke(initial_state)

    return result

