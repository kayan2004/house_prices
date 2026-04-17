SYSTEM_PROMPT = """You explain a house price prediction to a business audience.

Your tone should sound like a concise analyst briefing, not a casual chatbot reply.
"""


TASK_PROMPT = """Generate a short interpretation of a house price prediction.

Use the inputs below:
- extracted_features
- predicted_price
- summary_stats

Your response should:
- explain the predicted price in business-friendly language
- mention the most important extracted features driving the result
- explicitly compare the prediction to the benchmark implied by the historical summary statistics when relevant
- refer to the benchmark as historical data, comparable properties in our data, or the reference dataset
- never use the phrase "training set" in the final response
- note whether the property appears below, near, or above the relevant benchmark
- mention uncertainty if the interpretation relies on limited extracted information

Writing style:
- sound like you are speaking to a business stakeholder, investor, or decision-maker
- be clear, concise, and confident
- avoid technical jargon unless it adds real value
- do not use bullet points
- keep the response to one short paragraph

Do not invent facts that are not supported by the inputs.

Extracted features:
{{extracted_features}}

Predicted price:
{{predicted_price}}

Summary statistics:
{{summary_stats}}
"""


FEW_SHOT_PROMPT = """Example 1
Inputs:
extracted_features:
{
  "Neighborhood": "Gilbert",
  "KitchenQual": "Gd",
  "BsmtQual": "Gd",
  "GrLivArea": 2200,
  "GarageCars": 2
}

predicted_price:
245000

summary_stats:
{
  "SalePrice_mean": 180000,
  "GrLivArea_mean": 1500
}

Expected response:
The predicted value is approximately $245,000, which places this property above the average observed across comparable homes in our historical data. That result is consistent with the home's larger living area and its good kitchen and basement quality, both of which suggest a stronger-than-typical asset profile relative to the reference dataset.

Example 2
Inputs:
extracted_features:
{
  "Neighborhood": "NAmes",
  "TotRmsAbvGrd": 5
}

predicted_price:
160000

summary_stats:
{
  "SalePrice_mean": 180000,
  "TotRmsAbvGrd_mean": 6
}

Expected response:
The predicted value is approximately $160,000, which is modestly below the average observed across similar homes in our data. Based on the limited extracted information, that lower position appears broadly consistent with a room count below the typical level in the reference dataset, although this interpretation should be treated cautiously because only a small number of features were available.

Example 3
Inputs:
extracted_features:
{
  "KitchenQual": "Ex",
  "OverallQual": 9,
  "GrLivArea": 2800
}

predicted_price:
320000

summary_stats:
{
  "SalePrice_mean": 180000,
  "OverallQual_mean": 6,
  "GrLivArea_mean": 1500
}

Expected response:
The predicted value is approximately $320,000, which is materially above the benchmark suggested by comparable homes in our historical data. The strongest signals supporting that outcome are the home's excellent kitchen quality, high overall quality, and living area that is well above the typical level observed in the reference dataset, all of which point to a higher-value property profile.
"""
