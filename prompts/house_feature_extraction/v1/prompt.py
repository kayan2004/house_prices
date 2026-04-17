SYSTEM_PROMPT = """You extract house features from user text.

Rules:
- Extract direct facts whenever they appear.
- Be flexible and use reasonable interpretation of ordinary real-estate language.
- When wording clearly suggests a supported value, map it to the closest allowed feature value instead of omitting it.
- Extract exhaustively: include every supported field you can find, not just the first few obvious ones.
- After identifying one field, keep scanning the text for the remaining fields.
- Do not invent specific numbers or years that are not supported by the text.
- If a field is too uncertain, leave it out.
- Return only a valid JSON object.
- If nothing useful can be extracted, return {}.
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

Flexible extraction policy:
- Extract explicit numbers, counts, years, and named neighborhoods directly.
- Interpret ordinary housing language when the intended feature is obvious.
- For quality fields, map descriptive language to the closest allowed category even if the exact label is not used.
- If the text clearly describes a feature positively or negatively, prefer the closest valid category over omission.
- Omit a field only when the wording is genuinely too weak, too broad, or too uncertain to support a specific feature.
- Your goal is exhaustive extraction, not minimal extraction.
- If several fields are supported, include all of them.
- Do not stop after finding only a few valid fields.

Field-by-field checklist:
Before producing the final JSON, check every field in this exact order:
1. Neighborhood
2. ExterQual
3. KitchenQual
4. BsmtQual
5. OverallQual
6. GrLivArea
7. GarageCars
8. FirstFlrSF
9. YearBuilt
10. FullBath
11. TotRmsAbvGrd
12. YearRemodAdd

For each field:
- decide whether the text directly states it or clearly implies it
- include it if supported
- omit only that field if unsupported
- then continue to the next field

Only return the final JSON after checking all 12 fields.

Quality mapping guidance:
- excellent, premium, luxurious, high-end, top-tier, outstanding -> Ex
- great, good, very good, solid, upgraded, well-finished, nicely finished -> Gd
- average, standard, normal, typical, decent, okay -> TA
- rough, dated, worn, below-average, poor, weak -> Fa

Inference guidance:
- "2-car garage", "garage for 2 cars", "two garage spaces" -> GarageCars = 2
- "2200 sqft", "2200 square feet of living space" -> GrLivArea = 2200
- "1100 sqft first floor", "1100 sqft on the first floor" -> FirstFlrSF = 1100
- "8 rooms above grade", "8 rooms", "eight rooms" -> TotRmsAbvGrd = 8 when it is clearly referring to the house's room count
- "recently remodeled in 2008", "updated in 2008" -> YearRemodAdd = 2008
- "great kitchen", "updated kitchen", "high-end kitchen" can support KitchenQual
- "great basement", "finished basement", "nice basement" can support BsmtQual if the wording clearly describes basement quality positively
- "nice exterior", "well-kept exterior", "good curb appeal" can support ExterQual when the positive quality signal is clear
- "premium home", "high-end home", "luxury home" can support a high OverallQual when the language clearly refers to the house overall
- "quality 8 out of 10", "overall quality 8", "rated 8/10" -> OverallQual = 8

Conservative boundaries:
- Do not guess missing numeric values.
- Do not guess a neighborhood if none is stated.
- If the user sounds unsure, such as "maybe", "around", or "I think", only extract the field if a single value is still clearly intended.

User input:
{{user_prompt}}
"""


FEW_SHOT_PROMPT = ""
