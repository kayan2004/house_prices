# House Price Prediction Agent

This project combines a trained house-price regression pipeline with an LLM-based feature extraction layer and a Streamlit interface.

The user describes a property in natural language. The system then:

1. extracts structured house features from the description
2. asks the user to review or fill any missing values
3. predicts the house price with the saved ML pipeline
4. generates a business-facing interpretation of the result

## What The Project Includes

- `FastAPI` backend with a single main POST route
- `Streamlit` frontend for interactive use
- saved scikit-learn pipeline in `model/best_pipeline.joblib`
- feature constraints stored in `model/feature_constraints.json`
- training summary statistics stored in `model/training_summary_stats.json`
- versioned prompt files for:
  - house feature extraction
  - interpretation

## Main Flow

The backend exposes one main route:

- `POST /llm/query`

This route supports a two-step workflow through the same endpoint:

### Step 1: Extract From Prompt

Send a prompt only:

```json
{
  "prompt": "A high-end home in NridgHt built in 2006 with 2600 sqft, 2 full baths, garage for 2 cars, a premium kitchen, and an excellent basement."
}
```

Possible response:

```json
{
  "status": "needs_user_input",
  "message": "Some required features are still missing.",
  "extracted_features": {
    "Neighborhood": "NridgHt",
    "KitchenQual": "Ex",
    "BsmtQual": "Ex",
    "GrLivArea": 2600,
    "GarageCars": 2,
    "YearBuilt": 2006,
    "FullBath": 2,
    "extracted_fields": [
      "Neighborhood",
      "KitchenQual",
      "BsmtQual",
      "GrLivArea",
      "GarageCars",
      "YearBuilt",
      "FullBath"
    ],
    "missing_fields": [
      "ExterQual",
      "OverallQual",
      "FirstFlrSF",
      "TotRmsAbvGrd",
      "YearRemodAdd"
    ]
  },
  "predicted_price": null,
  "interpretation": null
}
```

### Step 2: Complete Missing Fields And Run The Full Chain

Send the same prompt with `completed_features`:

```json
{
  "prompt": "A high-end home in NridgHt built in 2006 with 2600 sqft, 2 full baths, garage for 2 cars, a premium kitchen, and an excellent basement.",
  "completed_features": {
    "Neighborhood": "NridgHt",
    "ExterQual": "Gd",
    "KitchenQual": "Ex",
    "BsmtQual": "Ex",
    "OverallQual": 9,
    "GrLivArea": 2600,
    "GarageCars": 2,
    "FirstFlrSF": 1300,
    "YearBuilt": 2006,
    "FullBath": 2,
    "TotRmsAbvGrd": 8,
    "YearRemodAdd": 2008
  }
}
```

Possible response:

```json
{
  "status": "completed",
  "message": "Prediction and interpretation generated successfully.",
  "extracted_features": {
    "...": "..."
  },
  "predicted_price": 320000.0,
  "interpretation": "The predicted value is approximately $320,000, which is materially above the benchmark suggested by comparable homes in our historical data..."
}
```

## API Endpoints

- `GET /health`
- `POST /llm/query`

## Project Structure

```text
app/
  streamlit_app.py
model/
  best_pipeline.joblib
  feature_constraints.json
  training_summary_stats.json
notebook/
  assignment_2.ipynb
prompts/
  house_feature_extraction/
    v1/
      prompt.py
    v2/
      prompt.py
    eval_cases.jsonl
  interpretation/
    v1/
      prompt.py
routers/
  llm.py
schemas/
  features.py
  llm.py
services/
  llm.py
  model.py
main.py
```

## Prompt Design

### Feature Extraction

There are two extraction prompt versions:

- `v1`: checklist-style prompt
- `v2`: few-shot prompt

The active version is selected through the request field:

```json
{
  "prompt": "...",
  "prompt_version": "v1"
}
```

### Interpretation

The interpretation prompt turns the prediction into a short business-facing summary. It uses:

- extracted house features
- predicted price
- historical summary statistics from `training_summary_stats.json`

## How To Run Locally

### 1. Install Dependencies

Create and activate a virtual environment, then install the required packages.

Example:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If needed, also install any missing packages used by the UI:

```powershell
pip install streamlit requests python-dotenv google-genai
```

### 2. Add Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_key_here
```

### 3. Start The FastAPI Backend

```powershell
uvicorn main:app --reload
```

Backend URL:

- `http://127.0.0.1:8000`

### 4. Start The Streamlit UI

In a second terminal:

```powershell
streamlit run app/streamlit_app.py
```

UI URL:

- usually `http://localhost:8501` or the port printed by Streamlit

## How The UI Works

The Streamlit app is built around the same one-route workflow:

1. the user describes a property
2. the app calls `POST /llm/query`
3. extracted values are used to prefill the form
4. missing values remain blank for the user to complete
5. the app sends the completed payload back to `POST /llm/query`
6. the prediction and interpretation are displayed

The form options and numeric ranges are derived from the schema constraints, not hardcoded separately.

## Model Details

The price prediction model is loaded from:

- `model/best_pipeline.joblib`

Prediction is handled by:

- `services/model.py`

The saved object is a scikit-learn pipeline, so preprocessing and prediction are performed together in one artifact.

## Evaluation

Prompt evaluation cases are stored in:

- `prompts/house_feature_extraction/eval_cases.jsonl`

The evaluation script is:

- `scripts/evaluate_extraction_prompts.py`

It compares extraction prompt versions and writes logs into:

- `prompt_logs/`

## Notes

- categorical and numeric constraints are centralized in `model/feature_constraints.json`
- the backend builds a Gemini JSON schema from those constraints for extraction
- extracted values are validated before prediction
- if required fields are still missing, the API returns `needs_user_input` instead of forcing a prediction


