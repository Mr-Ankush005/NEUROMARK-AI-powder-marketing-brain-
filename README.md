🚀 NEUROMARK AI
 AI-Powered Marketing Campaign Generator

<p align="center">
  <strong>Transform Marketing Data into Intelligent Campaign Strategies.</strong>
</p>

<p align="center">
  An AI-powered marketing platform designed to simplify campaign planning, automate content creation, organize marketing calendars, and analyze campaign performance through an interactive dashboard.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python" alt="Python"/>
  <img src="https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/AI-Groq%20%7C%20Gemini-purple" alt="AI"/>
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite" alt="SQLite"/>
  <img src="https://img.shields.io/badge/Status-Development-orange" alt="Development"/>
</p>

---

📌 Overview

NEUROMARK AI is an intelligent marketing campaign generation platform that combines Artificial Intelligence, data analytics, and campaign management into a unified application.

The platform helps businesses and marketing professionals move beyond manual campaign planning by using AI to generate marketing strategies, create engaging content, organize publishing schedules, establish measurable KPIs, and evaluate campaign performance.

Built with Python and Streamlit, NEUROMARK AI provides an interactive interface with modular functionality, AI-powered generation, structured campaign data, and analytical visualizations.

🎯 Project Objectives

- Automate marketing campaign planning and strategy development.
- Generate AI-powered marketing content.
- Maintain organized brand and campaign information.
- Simplify content scheduling and calendar management.
- Define measurable marketing KPIs.
- Analyze historical marketing data and campaign performance.
- Export structured campaign information for practical use.

---

✨ Key Features

1. 📊 Interactive Dashboard
- Centralized marketing dashboard.
- Dataset overview and key performance indicators.
- Marketing channel and campaign type statistics.
- Dynamic data visualization.
- Historical marketing data exploration.

2. 🏢 Brand Profile Management
- Create and manage brand profiles.
- Store essential brand information.
- Maintain brand-specific campaign context.
- Organize marketing information for future campaigns.

 3. 📝 Campaign Brief Generator
- Define campaign objectives.
- Specify target audiences.
- Configure campaign requirements.
- Structure campaign information for AI processing.

 4. 🧠 AI Marketing Strategy Engine
- Generate marketing strategies using AI.
- Develop campaign-specific recommendations.
- Produce structured strategy outputs.
- Support AI-powered marketing decision-making.

5. ✍️ AI Content Generator
- Generate marketing content using AI.
- Create campaign-oriented content.
- Support multiple marketing content requirements.
- Produce structured content for marketing activities.

6. 📅 Content Calendar
- Organize generated marketing content.
- Manage campaign publishing schedules.
- Maintain structured calendar information.
- Coordinate planned marketing activities.

7. 🎯 KPI Planner
- Define campaign performance indicators.
- Organize measurable marketing objectives.
- Structure campaign evaluation criteria.
- Support performance monitoring.

 8. 📈 Performance Analytics
- Analyze historical marketing campaign data.
- Explore campaign performance metrics.
- Visualize marketing trends.
- Compare performance across marketing dimensions.

 9. 📥 Review & Export
- Review generated campaign information.
- Validate campaign data.
- Export campaign information.
- Generate downloadable campaign documents.

---

 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive data visualization |
| Groq API | AI-powered content and strategy generation |
| Google Gemini API | AI integration |
| SQLite | Campaign and brand data storage |
| Pydantic | Data validation and schemas |
| Python-dotenv | Environment variable management |
| Python-docx | Word document generation |
| ReportLab | PDF generation |
| Pytest | Application testing |

---

 🏗️ Project Architecture

NEUROMARK AI follows a modular architecture that separates the user interface, business logic, AI integration, database operations, analytics, and validation.

```text
                  NEUROMARK AI
                        |
                        v
               Streamlit Application
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
       Dashboard    Brand Profile  Campaign Brief
          |             |             |
          +-------------+-------------+
                        |
                        v
                AI Strategy Engine
                        |
               +--------+--------+
               |                 |
               v                 v
          AI Integration    Campaign Logic
          (Groq/Gemini)          |
               |                 |
               +--------+--------+
                        |
                        v
                Content Generator
                        |
             +----------+----------+
             |          |          |
             v          v          v
          Calendar     KPI      Analytics
             |          |          |
             +----------+----------+
                        |
                        v
                Quality Validation
                        |
                        v
                  Export Manager
                        |
                        v
                 SQLite Database
```

---

 📂 Project Structure

```text
NEUROMARK-AI-powder-marketing-brain/
│
├── Dataset/
│   └── marketing_campaign_dataset.csv
│
├── .devcontainer/
│
├── app.py
│
├── 007_dataset_upload.py
│
├── 02_Brand_Profile.py
├── 03_Campaign_Brief.py
├── 04_Strategy.py
├── 05_Content_Generator.py
├── 06_Content_Calendar.py
├── 07_KPI_Planner.py
├── 08_Performance_Analytics.py
├── 09_Review_Export.py
│
├── 10_ai_client.py
├── 11_brand_manager.py
├── 12_campaign_generator.py
├── 13_content_generator.py
├── 14_calendar_manager.py
├── 15_analytics.py
├── 16_export_manager.py
├── 17_quality_checker.py
├── 18_campaign_schema.py
├── 19_db.py
├── 20_helpers.py
├── 21_validators.py
│
├── 22_sample_campaign.json
│
├── 23_test_analytics.py
├── 24_test_generation.py
├── 25_test_validators.py
├── 26_strategy_engine.py
├── 27_test_strategy_engine.py
├── 28_test_content_generator.py
├── 29_test_groq_api.py
├── 30_test_content_database.py
├── 31_test_calendar_database.py
├── 32_test_calendar_manager.py
├── 33_test_KPI_database.py
├── 34_test_ai_client.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

 ⚙️ Installation & Setup

Follow these steps to run NEUROMARK AI locally.

 1. Clone the Repository

```bash
git clone https://github.com/Mr-Ankush005/NEUROMARK-AI-powder-marketing-brain-.git
```

 2. Navigate to the Project Directory

```bash
cd NEUROMARK-AI-powder-marketing-brain-
```

 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

 4. Install Dependencies

```bash
pip install -r requirements.txt
```

 5. Configure Environment Variables

Create a `.env` file in the root project directory.

Copy the example configuration:

```bash
copy .env.example .env
```

For Linux/macOS:

```bash
cp .env.example .env
```

 6. Configure AI API Keys

Add at least one supported AI provider API key to your `.env` file.

```env
# Groq API
GROQ_API_KEY=your_groq_api_key

# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key

# Optional provider configuration
DEFAULT_AI_PROVIDER=Groq
DEFAULT_AI_MODEL=openai/gpt-oss-120b
```

You can obtain API keys from:

- Groq: https://console.groq.com/keys
- Google Gemini: https://aistudio.google.com/apikey

**Important:** Never upload your `.env` file or expose API keys in your GitHub repository.

 7. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, normally at:

```text
http://localhost:8501
```

---

 📊 Dataset

The project includes a marketing campaign dataset:

`Dataset/marketing_campaign_dataset.csv`

The dataset is used to explore historical marketing information and support analytical functionality.

The application uses Pandas to load and process the dataset.

The dashboard provides an overview of dataset records, columns, marketing channels, campaign types, and other available information.

---

 🧪 Testing

NEUROMARK AI includes dedicated test modules for validating important application components.

Run the test suite using:

```bash
pytest -v
```

To run an individual test file:

```bash
pytest 23_test_analytics.py -v
```

Additional tests cover:

- Campaign generation
- Input validation
- AI strategy generation
- Content generation
- Database operations
- Calendar management
- KPI database operations
- AI client integration

---

 🔐 Environment & Security

- Store API credentials in environment variables.
- Keep `.env` excluded from version control.
- Use `.env.example` as a configuration template.
- Validate campaign inputs before processing.
- Avoid exposing confidential business information.

---

 🚀 Future Enhancements

Potential improvements for the platform include:

- Advanced AI-powered campaign personalization.
- Competitor and market intelligence.
- Predictive campaign performance analysis.
- Automated social media publishing integrations.
- Advanced audience segmentation.
- Multi-brand workspace management.
- Enhanced campaign reporting and visualization.
- More AI provider integrations.

---

## 👨‍💻 Developer

**Developed by Ankush Shaw, Joyjeet Chowdhury, Debangsu Roy

GitHub: [@Mr-Ankush005](https://github.com/Mr-Ankush005)

Project: [NEUROMARK AI – AI Marketing Campaign Generator](https://github.com/Mr-Ankush005/NEUROMARK-AI-powder-marketing-brain-)

live Link: https://nerupower.streamlit.app/

---

## 📜 License

This project is currently maintained as a development project. Licensing terms can be added when an appropriate open-source license is selected.

---

<p align="center">
  <strong>NEUROMARK AI</strong>
  <br/>
  Turning Marketing Intelligence into Action.
  <br/>
  Built with Python, AI & Innovation.
</p>
