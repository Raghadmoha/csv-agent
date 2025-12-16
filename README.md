# CSV Analysis Agent

Minimal, safe **CSV Data Analysis Agent** that:

* Accepts CSV files via Streamlit
* Understands the dataset structure automatically
* Answers natural‑language questions using Google Gemini
* Performs analysis only through predefined tools (no direct code execution)
* Generates summaries, aggregations, and plots

---

## Quick start (local)

1. Create and activate a virtual environment
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

4. Run the app:

```bash
streamlit run app.py
```

---

## Questions you can ask

* What columns are in this dataset?
* How many rows does it have?
* Show a histogram of a numeric column
* What is the average value per category?
* Give me a summary of the dataset

---

## How it works (simple)

1. **User** uploads a CSV and asks a question

2. **Agent (agent.py)**

   * Reads the question
   * Uses dataset context
   * Decides whether a tool is needed

3. **Tools (tools.py)**

   * Describe the dataset
   * Run safe aggregations
   * Generate plots

4. **LangGraph (graph.py)**

   * Controls the flow between agent and tools
   * Ensures safe, repeatable execution

5. **Streamlit App (app.py)**

   * Collects input
   * Displays answers, tables, and plots

---

## Design principles

* LLM never executes Python code directly
* No hallucinated columns or data types
* Explicit, tool‑based data analysis
* Simple and modular architecture

---

## Tech stack

* Python
* Streamlit
* Pandas
* Matplotlib
* LangChain
* LangGraph
* Google Gemini API
