# 🌱 CropCare AI

## Advanced AI-Powered Crop Health Analysis and Disease Detection System

CropCare AI is a comprehensive agricultural technology solution that uses state-of-the-art AI models to analyze crop health, detect diseases, assess severity, predict survivability, and provide actionable treatment recommendations.

![CropCare AI Interface](resources/screen.png)

## ✨ Features

### 🔍 Multi-Modal Analysis

- **Image Analysis**: Comprehensive crop health assessment from photos
- **Disease Detection**: Identifies fungal, bacterial, and viral infections
- **Pest Identification**: Detects insect damage and pest-related issues
- **Severity Assessment**: Quantifies damage levels and urgency

### 🎯 AI-Powered Insights

- **Survivability Prediction**: Calculates recovery probability with/without treatment
- **Treatment Recommendations**: Provides immediate, short-term, and long-term action plans
- **Current Research Integration**: Uses TavilySearch for up-to-date treatment methods
- **Organic Alternatives**: Suggests natural and sustainable treatment options

### 📊 Professional Reporting

- **Comprehensive Reports**: Detailed analysis with executive summaries
- **Date-Stamped Documentation**: Properly timestamped for record-keeping
- **Downloadable Reports**: Export analysis results for sharing
- **Multi-Image Support**: Analyze single images or image sets

## 🏗️ Architecture

![Workflow Architecture](resources/workflow.png)

### LangGraph Workflow

```text
START → Image Preparation → Image Analysis → Disease Identification →
Severity Assessment → [Survivability Prediction ‖ Treatment Recommendations] →
Report Generation → END
```

### Key Components

- **Vision Models**: ChatGoogleGenerativeAI for image analysis
- **Text Processing**: Configurable LLM backend via utils
- **Search Integration**: TavilySearch for current research
- **Web Interface**: Streamlit-based user interface
- **Parallel Processing**: Optimized for performance

## 🤖 AI Agent Architecture

### Multi-Agent System

The CropCare AI system is built as a sophisticated multi-agent workflow using LangGraph, where each agent specializes in a specific aspect of crop health analysis:

#### Agent Nodes

1. **Image Preparation Agent**
   - Converts PIL images and file paths to base64 format
   - Handles multiple image formats (JPG, PNG, TIFF, etc.)
   - Prepares images for vision model processing

2. **Image Analysis Agent**
   - **Model**: ChatGoogleGenerativeAI (Gemini 2.5 Flash)
   - **Task**: Comprehensive crop health assessment
   - **Output**: Overall health status, crop type, growth stage, environmental conditions

3. **Disease Identification Agent**
   - **Model**: ChatGoogleGenerativeAI (Gemini 2.5 Flash)
   - **Task**: Focused disease and pest detection
   - **Output**: Specific diseases, pests, symptoms, confidence levels

4. **Severity Assessment Agent**
   - **Model**: Configurable LLM via `utils.create_llm()`
   - **Task**: Quantify damage levels and urgency
   - **Output**: Severity scores (0-100), affected area %, progression stage

5. **Survivability Prediction Agent**
   - **Model**: Configurable LLM via `utils.create_llm()`
   - **Task**: Predict recovery probability
   - **Output**: Survivability %, recovery timeline, critical factors

6. **Treatment Recommendation Agent**
   - **Model**: Configurable LLM via `utils.create_llm()`
   - **Research**: TavilySearch for current treatment methods
   - **Task**: Generate actionable treatment plans
   - **Output**: Immediate/short-term/long-term treatments, organic alternatives

7. **Report Generation Agent**
   - **Model**: Configurable LLM via `utils.create_llm()`
   - **Task**: Compile comprehensive analysis report
   - **Output**: Professional report with executive summary, findings, recommendations

### Agent Coordination

#### Execution Flow
- **Sequential Vision Processing**: Image agents run sequentially to avoid conflicts
- **Parallel Text Analysis**: Survivability and treatment agents run concurrently
- **State Management**: Each agent updates specific state keys to prevent conflicts
- **Context Optimization**: Agents receive summarized context to improve performance

#### Communication Pattern
```python
state = {
    "images": [PIL_objects_or_paths],
    "image_data_urls": ["base64_encoded_images"],
    "initial_assessment": "Agent 2 output",
    "disease_identification": "Agent 3 output",
    "severity_assessment": "Agent 4 output",
    "survivability_prediction": "Agent 5 output",
    "treatment_recommendations": "Agent 6 output",
    "final_report": "Agent 7 output"
}
```

### Agent Capabilities

#### Vision Agents (Nodes 2-3)
- **Multi-modal Analysis**: Process multiple images simultaneously
- **Contextual Understanding**: Analyze crop health from different perspectives
- **Disease Recognition**: Identify fungal, bacterial, viral, and pest-related issues
- **Environmental Assessment**: Evaluate growing conditions and stress factors

#### Text Processing Agents (Nodes 4-7)
- **Reasoning and Analysis**: Complex decision-making based on visual findings
- **Research Integration**: Access to current agricultural research via TavilySearch
- **Knowledge Synthesis**: Combine multiple information sources
- **Professional Output**: Generate actionable, farmer-friendly recommendations

### Performance Optimizations

#### Parallel Execution
- **Vision nodes**: Sequential (avoid concurrent image processing conflicts)
- **Text nodes**: Parallel where possible (survivability + treatment)
- **Overall speedup**: ~40% faster than fully sequential processing

#### Context Management
- **Input summarization**: Truncate long contexts to essential information
- **Focused prompts**: Each agent receives only relevant data
- **Memory efficiency**: Reduced token usage across the workflow

#### Error Handling
- **Graceful degradation**: Agents continue if optional components fail
- **Retry mechanisms**: Automatic retry for transient failures
- **Fallback options**: Alternative processing paths for edge cases

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- UV package manager (recommended) or pip
- Google AI API key
- Tavily API key (optional, for treatment research)

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/crop-care-ai.git
cd crop-care-ai
```

2. **Install dependencies**

```bash
# Using UV (recommended)
uv sync

# Or using pip
pip install -r requirements.txt
```

3. **Set up environment variables**

```bash
cp .env.example .env
# Edit .env with your API keys
```

Required environment variables:

```env
GOOGLE_API_KEY=your_google_ai_api_key
TAVILY_API_KEY=your_tavily_api_key 
LLM_PROVIDER=google_genai
LLM_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.1
```

### Running the Application

#### Web Interface (Recommended)

```bash
streamlit run app.py
```

Access the application at `http://localhost:8501`

#### Direct API Usage

```python
from crop_health_agent import analyze_crop_health
from PIL import Image

# Single image analysis
result = analyze_crop_health("path/to/crop_image.jpg")

# Multiple images
images = ["image1.jpg", "image2.jpg"]
result = analyze_crop_health(images)

# PIL Image objects
pil_image = Image.open("crop.jpg")
result = analyze_crop_health(pil_image)

# Access results
print(result["final_report"])
```

## 📋 Usage Examples

### Single Image Analysis

```python
from crop_health_agent import analyze_crop_health

# Analyze a crop image
result = analyze_crop_health("diseased_tomato.jpg")

# Get specific analyses
initial_assessment = result["initial_assessment"]
disease_identification = result["disease_identification"]
severity_assessment = result["severity_assessment"]
treatment_plan = result["treatment_recommendations"]
full_report = result["final_report"]
```

### Multi-Image Analysis

```python
# Analyze multiple views of the same crop
crop_images = [
    "overview.jpg",
    "leaf_closeup.jpg",
    "stem_damage.jpg"
]

result = analyze_crop_health(crop_images)
print(result["final_report"])
```

### Mixed Input Types

```python
from PIL import Image

# Mix file paths and PIL objects
pil_image = Image.open("crop1.jpg")
mixed_inputs = [pil_image, "crop2.jpg", "crop3.png"]

result = analyze_crop_health(mixed_inputs)
```

## 🔧 Configuration

### Model Configuration

Configure the LLM backend in your `.env` file:

```env
# Google Gemini (default)
LLM_PROVIDER=google_genai
LLM_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.1

# OpenAI (alternative)
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.1
```

### Customization

- **Prompts**: Modify analysis prompts in `crop_health_agent.py`
- **UI Styling**: Customize Streamlit interface in `app.py`
- **Workflow**: Adjust LangGraph workflow structure
- **Search Queries**: Customize TavilySearch terms for different crops

## 📊 Analysis Output

### Comprehensive Report Structure

```text
CROP HEALTH ANALYSIS REPORT
Date: [Current Date]

EXECUTIVE SUMMARY
• Overall health status and key concerns
• Priority action items

FINDINGS
• Crop type identification
• Disease and pest identification
• Environmental condition assessment

SEVERITY ASSESSMENT
• Damage severity score (0-100)
• Affected area percentage
• Progression stage and urgency level

PROGNOSIS
• Survivability percentage
• Recovery timeline
• Success factors

TREATMENT PLAN
• Immediate actions (0-24 hours)
• Short-term treatment (1-7 days)
• Long-term management
• Organic alternatives

PREVENTION STRATEGIES
• Future prevention methods
• Best practices
```


## 📁 Project Structure

```text
crop-care-ai/
├── app.py                 # Streamlit web interface
├── crop_health_agent.py   # Main analysis workflow
├── utils.py               # Utility functions
├── test.py                # Basic functionality tests
├── requirements.txt       # Python dependencies
├── pyproject.toml         # Project configuration
├── .env.example           # Environment template
├── resources/             # Documentation assets
│   ├── screen.png         # App interface screenshot
│   └── workflow.png       # Architecture diagram
├── README.md              # This file
└── sample.jpg             # Example crop image
```
