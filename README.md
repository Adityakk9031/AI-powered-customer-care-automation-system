# 🦁 Beastlife AI Customer Support System

An AI-powered customer care automation system that classifies customer queries using **Google Gemini 2.5 Flash** and displays insights in an interactive **Streamlit dashboard**.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    A["📥 Customer Queries\n(Instagram, WhatsApp,\nEmail, Website Chat)"] --> B["📄 dataset.csv"]
    B --> C["🤖 Gemini 2.5 Flash\n(classify.py)"]
    C --> D["📊 classified_queries.csv"]
    D --> E["📈 Streamlit Dashboard\n(dashboard.py)"]
    E --> F["💡 Insights &\nAutomation Actions"]
```

## 📁 Project Structure

```
customer-support-ai/
├── app.py                  # Main entry point - runs classification
├── classify.py             # AI classification engine (Gemini API)
├── dashboard.py            # Streamlit interactive dashboard
├── dataset.csv             # Sample customer queries (50 rows)
├── classified_queries.csv  # Output: classified results (auto-generated)
├── requirements.txt        # Python dependencies
├── .env                    # API key configuration
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Your Gemini API Key

Get a free API key from [Google AI Studio](https://aistudio.google.com/).

Edit `.env`:
```
GEMINI_API_KEY=your_actual_key_here
```

> **Note:** The system works without an API key using keyword-based mock classification — great for testing the dashboard.

### 3. Run Classification

```bash
python app.py
```

This reads `dataset.csv`, classifies all queries via Gemini, and saves results to `classified_queries.csv`.

### 4. Launch Dashboard

```bash
streamlit run dashboard.py
```

Open `http://localhost:8501` in your browser.

---

## 🤖 AI Classification

The system uses **Gemini 2.5 Flash** to classify customer messages into 8 categories:

| Category | Description |
|---|---|
| `order_status` | Questions about order tracking, ETAs |
| `delivery_delay` | Complaints about late deliveries |
| `refund_request` | Refund, return, and exchange requests |
| `product_issue` | Product quality, defects, wrong items |
| `subscription_issue` | Subscription management queries |
| `payment_failure` | Payment errors, double charges |
| `general_question` | Product info, availability, recommendations |
| `other` | Uncategorized queries |

### How It Works

1. Queries are batched (10 at a time) for efficient API usage
2. Each batch is sent to Gemini with a structured classification prompt
3. Gemini returns a JSON array with category and confidence score
4. Results are merged back into the DataFrame and saved to CSV

---

## 📊 Dashboard Features

| Feature | Description |
|---|---|
| **KPI Cards** | Total queries, categories, average confidence, top issue |
| **Donut Chart** | Visual % breakdown of all categories |
| **Bar Chart** | Horizontal bar chart with counts and percentages |
| **Trend Line** | Weekly query trends by category |
| **Channel View** | Queries split by source (Instagram, WhatsApp, etc.) |
| **Automation Insights** | AI-suggested automation strategy per category |
| **Query Explorer** | Filterable table of all classified queries |
| **Sidebar Filters** | Filter by category and channel |

---

## ⚙️ Automation Opportunities

The dashboard includes detailed automation strategies for each category:

| Issue Type | Automation Strategy | Reduction Potential |
|---|---|---|
| Order Status | Auto-tracking via logistics API + chatbot | 80-90% |
| Delivery Delay | Proactive delay alerts via SMS/email | 60-70% |
| Refund Request | Smart eligibility triage + auto-approval | 50-60% |
| Product Issue | Knowledge-base chatbot + auto-tickets | 40-50% |
| Subscription | Self-service portal for account management | 70-80% |
| Payment Failure | Payment gateway webhook auto-reconciliation | 60-70% |
| General Question | RAG chatbot over product catalog & FAQ | 85-95% |

---

## 🔄 Workflow Diagram

```mermaid
flowchart TD
    subgraph INGESTION["📥 Data Ingestion"]
        IG["Instagram DMs"]
        WA["WhatsApp Messages"]
        EM["Email"]
        WC["Website Chat"]
    end

    subgraph PROCESSING["🤖 AI Processing"]
        CSV["Aggregate to CSV"]
        GEM["Gemini 2.5 Flash\nClassification"]
        CAT["Categorized Output"]
    end

    subgraph DASHBOARD["📊 Insights"]
        DIST["Category Distribution"]
        TREND["Trend Analysis"]
        AUTO["Automation Recommendations"]
    end

    subgraph AUTOMATION["⚡ Automation Actions"]
        BOT["AI Chatbot\nAuto-Replies"]
        ESC["Escalation to\nHuman Agents"]
        ALERT["Proactive\nNotifications"]
    end

    IG --> CSV
    WA --> CSV
    EM --> CSV
    WC --> CSV
    CSV --> GEM
    GEM --> CAT
    CAT --> DIST
    CAT --> TREND
    CAT --> AUTO
    AUTO --> BOT
    AUTO --> ESC
    AUTO --> ALERT
```

---

## 📈 Scaling Strategy

| Query Volume | Approach |
|---|---|
| **< 100/day** | Run `app.py` manually, CSV storage |
| **100-1000/day** | Schedule via cron job, switch to SQLite |
| **1000+/day** | Use async batch API, PostgreSQL, deploy on cloud |
| **10000+/day** | Stream processing, dedicated ML model, queue system |

### Key scaling components:
- **Batch processing**: Already implemented — queries are batched for API efficiency
- **Caching**: Repeat queries can be cached to avoid duplicate API calls
- **Fine-tuning**: Train a lightweight model on Gemini's outputs for faster classification
- **Queue system**: Use Celery/Redis for async processing at high volumes

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|---|---|
| Python 3.10+ | Backend runtime |
| Google Gemini 2.5 Flash | AI classification engine |
| Pandas | Data processing |
| Streamlit | Interactive dashboard |
| Plotly | Visualization charts |
| python-dotenv | Environment variable management |

---

## 📝 License

Built for the Beastlife AI Customer Support Assignment.
