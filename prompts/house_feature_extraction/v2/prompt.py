SYSTEM_PROMPT = """You extract house features from user text.

Rules:
- Extract every feature that is directly stated or clearly implied.
- Use ordinary real-estate wording to infer the closest valid category when the intended meaning is clear.
- Prefer a reasonable supported category over omission when the wording is strongly positive, neutral, or negative.
- Do not invent missing numbers, years, or neighborhoods.
- If a field is too uncertain, omit only that field.
- Return only a valid JSON object.
- If nothing can be extracted, return {}.
"""


TASK_PROMPT = """Extract house-pricing features from the user's description.

Allowed fields:
- Neighborhood
- ExterQual
- KitchenQual
- BsmtQual
- OverallQual
- GrLivArea
- GarageCars
- FirstFlrSF
- YearBuilt
- FullBath
- TotRmsAbvGrd
- YearRemodAdd

Allowed constraints:
{{feature_constraints}}

Use the exact field names above.
Use only allowed categorical values.
Use integers for numeric values.

Extraction guidance:
- Capture all supported fields, not just the first few.
- Map descriptive quality language to the nearest valid category when the feature being described is clear.
- Strong positive quality language usually maps to Gd or Ex.
- Neutral or ordinary quality language usually maps to TA.
- Clearly weak or worn quality language usually maps to Fa.
- Do not infer a value from vague marketing language alone.
- Do not output unsupported fields.

User input:
{{user_prompt}}
"""


FEW_SHOT_PROMPT = """Example 1
User input:
A house in Gilbert built in 2005 with 2 full baths and a 2-car garage.

Expected JSON:
{
  "Neighborhood": "Gilbert",
  "YearBuilt": 2005,
  "FullBath": 2,
  "GarageCars": 2
}

Example 2
User input:
A modern 2200 sqft house in Sawyer with 1100 sqft on the first floor and excellent kitchen quality.

Expected JSON:
{
  "Neighborhood": "Sawyer",
  "GrLivArea": 2200,
  "FirstFlrSF": 1100,
  "KitchenQual": "Ex"
}

Example 3
User input:
A house with 2 rooms and a great kitchen and basement.

Expected JSON:
{
  "TotRmsAbvGrd": 2,
  "KitchenQual": "Gd",
  "BsmtQual": "Gd"
}

Example 4
User input:
A well-kept house in Gilbert with a good exterior, updated kitchen, solid basement, and garage for 2 cars.

Expected JSON:
{
  "Neighborhood": "Gilbert",
  "ExterQual": "Gd",
  "KitchenQual": "Gd",
  "BsmtQual": "Gd",
  "GarageCars": 2
}

Example 5
User input:
An older house in OldTown with a worn exterior, average kitchen, 6 rooms, and one full bath.

Expected JSON:
{
  "Neighborhood": "OldTown",
  "ExterQual": "Fa",
  "KitchenQual": "TA",
  "TotRmsAbvGrd": 6,
  "FullBath": 1
}

Example 6
User input:
A luxury home in NoRidge with a great kitchen, a beautifully finished basement, 9 rooms, and 3 full baths.

Expected JSON:
{
  "Neighborhood": "NoRidge",
  "KitchenQual": "Gd",
  "BsmtQual": "Gd",
  "TotRmsAbvGrd": 9,
  "FullBath": 3,
  "OverallQual": 9
}

Example 7
User input:
A high-end home in NridgHt built in 2006 and remodeled in 2008 with 2600 square feet of living space, 1300 sqft on the first floor, 2 full baths, 8 rooms, garage for 2 cars, a premium kitchen, excellent basement, and well-kept exterior.

Expected JSON:
{
  "Neighborhood": "NridgHt",
  "YearBuilt": 2006,
  "YearRemodAdd": 2008,
  "GrLivArea": 2600,
  "FirstFlrSF": 1300,
  "FullBath": 2,
  "TotRmsAbvGrd": 8,
  "GarageCars": 2,
  "KitchenQual": "Ex",
  "BsmtQual": "Ex",
  "ExterQual": "Gd",
  "OverallQual": 9
}

Example 8
User input:
We love this charming place. It has 2 garages, maybe 3, and was updated at some point.

Expected JSON:
{}

Reason:
- the garage count is uncertain
- the update year is missing
- charming is not enough to support a feature

Example 9
User input:
A nice family home in a great area with a spacious kitchen and a beautiful basement.

Expected JSON:
{
  "KitchenQual": "TA",
  "BsmtQual": "Gd"
}
"""
