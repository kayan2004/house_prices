# Feature Extraction Prompt Evaluation

Raw log: `feature_extraction_eval_20260416_231241.jsonl`

## Summary

| Version | Total Cases | Validation Passes | Exact Matches |
|---|---:|---:|---:|
| v1 | 6 | 6 | 4 |
| v2 | 6 | 6 | 1 |

## Winner

`v1` based on higher validation passes, then exact matches.

## Failed Or Mismatched Cases

### v1

- Case: `explicit_basic`
  Validation: `passed`
  Input: `A house in Gilbert built in 2005 with 2 full baths and a 2-car garage.`
  Expected: `{"Neighborhood": "Gilbert", "YearBuilt": 2005, "FullBath": 2, "GarageCars": 2}`
  Actual: `{"Neighborhood": "Gilbert", "YearBuilt": 2005, "FullBath": 2}`

- Case: `noisy_prompt`
  Validation: `passed`
  Input: `We love this charming place. It has 2 garages, maybe 3, a beautiful basement, and was updated at some point.`
  Expected: `{}`
  Actual: `{"GarageCars": 2}`

### v2

- Case: `explicit_basic`
  Validation: `passed`
  Input: `A house in Gilbert built in 2005 with 2 full baths and a 2-car garage.`
  Expected: `{"Neighborhood": "Gilbert", "YearBuilt": 2005, "FullBath": 2, "GarageCars": 2}`
  Actual: `{"Neighborhood": "Gilbert", "YearBuilt": 2005, "FullBath": 2}`

- Case: `quality_and_area`
  Validation: `passed`
  Input: `A modern 2200 sqft house in Sawyer with 1100 sqft on the first floor and excellent kitchen quality.`
  Expected: `{"GrLivArea": 2200, "FirstFlrSF": 1100, "Neighborhood": "Sawyer", "KitchenQual": "Ex"}`
  Actual: `{"Neighborhood": "Sawyer", "GrLivArea": 2200, "FirstFlrSF": 1100}`

- Case: `rooms_and_quality_inference`
  Validation: `passed`
  Input: `A house with 2 rooms and a great kitchen and basement.`
  Expected: `{"TotRmsAbvGrd": 2, "KitchenQual": "Gd", "BsmtQual": "Gd"}`
  Actual: `{"TotRmsAbvGrd": 2}`

- Case: `noisy_prompt`
  Validation: `passed`
  Input: `We love this charming place. It has 2 garages, maybe 3, a beautiful basement, and was updated at some point.`
  Expected: `{}`
  Actual: `{"BsmtQual": "Gd"}`

- Case: `partial_numeric_and_selective_quality`
  Validation: `passed`
  Input: `A CollgCr home with 2500 sqft living area and a very good kitchen.`
  Expected: `{"Neighborhood": "CollgCr", "GrLivArea": 2500, "KitchenQual": "Gd"}`
  Actual: `{"Neighborhood": "CollgCr", "GrLivArea": 2500}`
