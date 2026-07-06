# Smart Home Energy Advisor Agent 🔌⚡

A complete AI-powered web application for managing household energy consumption.
Built with **Python Flask** and **IBM watsonx.ai Granite models**.

---

## 📋 Project Overview

| Item | Detail |
|---|---|
| **Project Title** | Smart Home Energy Advisor Agent |
| **Type** | College Mini Project |
| **Backend** | Python 3.11 + Flask 3.x |
| **AI Engine** | IBM watsonx.ai — Granite 13B Chat v2 |
| **Frontend** | Bootstrap 5.3, Chart.js 4, Bootstrap Icons |
| **Demo Mode** | Fully functional without IBM credentials |

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Chat Advisor** | Natural-language Q&A powered by IBM Granite |
| 📊 **Energy Dashboard** | 4 interactive charts, KPI cards, anomaly alerts |
| 🔌 **Appliance Tracker** | 28-appliance catalogue, wattage + hours entry |
| 🧾 **Bill Estimator** | Itemised peak/off-peak/fixed breakdown |
| 💡 **Recommendations** | Personalised AI + rule-based saving tips |
| 🕐 **Schedule Optimiser** | Best times for heavy appliances |
| 🏠 **Home Profile** | Multi-room/multi-household support |
| 🌓 **Dark / Light Mode** | Persistent theme preference |
| 📱 **Mobile Responsive** | Looks great on any screen size |
| 🎭 **Demo Mode** | Works without any API key for presentations |

---

## 📁 Folder Structure

```
smart_home_energy_advisor/
├── app.py                    # Flask application factory + entry point
├── config.py                 # Centralised config from .env
├── routes.py                 # All Flask route handlers
├── energy_analyzer.py        # Consumption analysis utilities
├── bill_calculator.py        # Bill calculation functions
├── recommendation_engine.py  # IBM watsonx.ai + AGENT_INSTRUCTIONS
├── sample_data.py            # Appliance catalogue & demo data
├── requirements.txt
├── .env.example              # Environment variable template
├── templates/
│   ├── base.html             # Shared navbar, footer, scripts
│   ├── index.html            # Home / landing page
│   ├── chat.html             # AI chat interface
│   ├── dashboard.html        # Energy dashboard with charts
│   └── appliances.html       # Appliance tracker & bill estimator
└── static/
    ├── css/style.css         # Custom theme (dark + light)
    └── js/
        ├── main.js           # Theme toggle, navbar effects
        └── charts.js         # Chart.js initialisation
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- (Optional) IBM Cloud account for full AI features

### Step 1 — Clone / download the project
```bash
cd smart_home_energy_advisor
```

### Step 2 — Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Configure environment variables
```bash
# Copy the example file
cp .env.example .env

# Open .env and fill in your values
# At minimum, set FLASK_SECRET_KEY to any random string
```

### Step 5 — (Optional) Add IBM watsonx.ai credentials
Edit `.env` and set:
```
IBM_API_KEY=your_real_api_key
IBM_PROJECT_ID=your_real_project_id
```
> Without these, the app runs in **Demo Mode** — fully functional with rule-based AI.

### Step 6 — Run the application
```bash
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🔑 Getting IBM watsonx.ai Credentials

1. Sign up / log in at [cloud.ibm.com](https://cloud.ibm.com)
2. Create a **watsonx.ai** service instance (Lite tier is free)
3. Go to **Manage → Access (IAM) → API Keys** to generate your API key
4. Create a project in watsonx.ai and copy the **Project ID**
5. Paste both into your `.env` file

---

## 🎯 Using the Application

| Step | Action |
|---|---|
| 1 | Click **"Load Demo & Explore"** on the home page for instant demo |
| 2 | Visit **Appliances** to add your household appliances |
| 3 | Open **Dashboard** to see consumption charts and bill estimates |
| 4 | Go to **Chat** and ask Watt AI any energy question |
| 5 | Follow the recommendations to reduce your bill |

### Example Chat Questions
- *"Why is my electricity bill so high this month?"*
- *"Which appliance is consuming the most power?"*
- *"What is the best time to run the washing machine?"*
- *"How can I reduce my AC electricity usage?"*
- *"Give me 5 energy-saving tips for my home."*

---

## ⚙️ Customising Agent Behaviour

Open [`recommendation_engine.py`](recommendation_engine.py) and edit the `AGENT_INSTRUCTIONS` dict at the top:

```python
AGENT_INSTRUCTIONS = {
    "persona":          "...",   # Change the agent's name / tone
    "rules":            [...],   # Add / remove behavioural rules
    "tariff_info":      "...",   # Update tariff rates for your region
    "appliance_rules":  {...},   # Appliance-specific energy guidelines
    "safety":           [...],   # Safety disclaimers
    "output_format":    "...",   # Response structure
}
```

---

## 🌐 Deployment on IBM Cloud (Cloud Foundry)

1. Install the IBM Cloud CLI
2. Login: `ibmcloud login`
3. Create a `manifest.yml`:
```yaml
applications:
  - name: energy-advisor
    memory: 256M
    instances: 1
    command: gunicorn app:create_app()
    buildpack: python_buildpack
```
4. Push: `ibmcloud cf push`

---

## 📊 Screenshots

> Add screenshots here for your project report.

| Page | Description |
|---|---|
| `screenshots/home.png` | Landing page with hero and feature cards |
| `screenshots/dashboard.png` | Dashboard with charts and KPI cards |
| `screenshots/chat.png` | Chat interface with Watt AI |
| `screenshots/appliances.png` | Appliance tracker form |

---

## 🔧 Configuration Reference (`.env`)

| Variable | Default | Description |
|---|---|---|
| `IBM_API_KEY` | — | IBM Cloud API key |
| `IBM_PROJECT_ID` | — | watsonx.ai project ID |
| `IBM_WATSONX_URL` | us-south | Regional endpoint |
| `TARIFF_RATE_PER_KWH` | 8.50 | Local tariff in your currency |
| `CURRENCY_SYMBOL` | ₹ | Display currency symbol |
| `PEAK_HOUR_MULTIPLIER` | 1.5 | Peak surcharge factor |
| `OFF_PEAK_MULTIPLIER` | 0.75 | Off-peak discount factor |
| `FIXED_MONTHLY_CHARGE` | 100 | Fixed service charge |
| `MAX_TOKENS` | 1024 | Granite response length |
| `MODEL_TEMPERATURE` | 0.3 | Creativity (0=factual, 1=creative) |

---

## 🛠️ Tech Stack

- **Flask 3** — Web framework
- **IBM watsonx.ai** — Granite 13B Chat v2 LLM
- **Bootstrap 5.3** — Responsive UI components
- **Chart.js 4** — Interactive charts
- **Bootstrap Icons** — Icon library
- **python-dotenv** — Secure config management
- **Google Fonts (Inter)** — Typography

---

## 📝 License

This project is created for educational purposes as a college mini project.
Feel free to use and modify for learning.

---

*Made with ⚡ IBM watsonx.ai + Flask | Smart Home Energy Advisor*
