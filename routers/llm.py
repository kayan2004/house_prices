import json
import importlib
from functools import lru_cache
from fastapi import APIRouter
from schemas.llm import (
    AgentQueryRequest,
    AgentQueryResponse,
    ExtractedFeatures,
    FeatureExtractionResponse,
)
from schemas.features import RequiredHouseFeatures
from services.llm import ask_gemini, parse_json_response
from services.model import predict_house_price


router = APIRouter(prefix="/llm", tags=["llm"])

FEATURE_FIELDS = [
    "Neighborhood",
    "ExterQual",
    "KitchenQual",
    "BsmtQual",
    "OverallQual",
    "GrLivArea",
    "GarageCars",
    "FirstFlrSF",
    "YearBuilt",
    "FullBath",
    "TotRmsAbvGrd",
    "YearRemodAdd",
]

def empty_feature_extraction_response() -> FeatureExtractionResponse:
    return FeatureExtractionResponse(
        extracted_fields=[],
        missing_fields=FEATURE_FIELDS,
    )


@lru_cache(maxsize=1)
def load_feature_constraints() -> dict:
    with open("model/feature_constraints.json", "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_training_summary_stats() -> dict:
    with open("model/training_summary_stats.json", "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def build_extraction_response_schema() -> dict:
    feature_constraints = load_feature_constraints()

    properties = {}

    for field_name in FEATURE_FIELDS:
        constraint_name = "1stFlrSF" if field_name == "FirstFlrSF" else field_name
        constraint = feature_constraints[constraint_name]

        if constraint["type"] == "categorical":
            properties[field_name] = {
                "type": "string",
                "enum": constraint["values"],
            }
        else:
            properties[field_name] = {
                "type": "integer",
                "minimum": int(constraint["min"]),
                "maximum": int(constraint["max"]),
            }

    return {
        "type": "object",
        "properties": properties,
        "additionalProperties": False,
    }




@router.post("/query", response_model=AgentQueryResponse)
def run_agent_query(request: AgentQueryRequest):
    try:
        extracted_features = extract_known_house_features(
            prompt=request.prompt,
            prompt_version=request.prompt_version,
        )

        merged_features = extracted_features.model_dump(
            exclude={"extracted_fields", "missing_fields"},
            exclude_none=True,
        )

        if request.completed_features is not None:
            completed_features = request.completed_features.model_dump(exclude_none=True)
            merged_features.update(completed_features)

        final_extracted_fields = [
            field for field in FEATURE_FIELDS if merged_features.get(field) is not None
        ]
        final_missing_fields = [
            field for field in FEATURE_FIELDS if merged_features.get(field) is None
        ]

        final_features = FeatureExtractionResponse.model_validate(
            {
                **merged_features,
                "extracted_fields": final_extracted_fields,
                "missing_fields": final_missing_fields,
            }
        )

        if final_features.missing_fields:
            return AgentQueryResponse(
                status="needs_user_input",
                extracted_features=final_features,
                message="Some required features are still missing.",
            )

        house_features = RequiredHouseFeatures.model_validate(merged_features)

        predicted_price = predict_house_price(house_features.model_dump())

        interpretation = generate_interpretation(
            extracted_features=house_features.model_dump(),
            predicted_price=predicted_price,
        )

        return AgentQueryResponse(
            status="completed",
            extracted_features=final_features,
            predicted_price=predicted_price,
            interpretation=interpretation,
            message="Prediction and interpretation generated successfully.",
        )
    except Exception as error:
        return AgentQueryResponse(
            status="failed",
            extracted_features=empty_feature_extraction_response(),
            message=f"Could not process the request: {error}",
        )

def extract_known_house_features(
    prompt: str,
    prompt_version: str = "v1",
) -> FeatureExtractionResponse:
    feature_constraints = load_feature_constraints()
    prompt = build_prompt(
        prompt_type="house_feature_extraction",
        version=prompt_version,
        replacements={
            "user_prompt": prompt,
            "feature_constraints": json.dumps(feature_constraints, indent=2),
        },
    )
    response = ask_gemini(
        prompt=prompt,
        response_json_schema=build_extraction_response_schema(),
    )
    print("Raw Gemini extraction response:")
    print(response)
    extracted_features = parse_json_response(response)
    extracted_fields = [
        field for field in FEATURE_FIELDS if extracted_features.get(field) is not None
    ]
    missing_fields = [
        field for field in FEATURE_FIELDS if extracted_features.get(field) is None
    ]
    extracted_features["extracted_fields"] = extracted_fields
    extracted_features["missing_fields"] = missing_fields
    return FeatureExtractionResponse.model_validate(extracted_features)

def generate_interpretation(
    extracted_features: dict,
    predicted_price: float,
) -> str:
    summary_stats = load_training_summary_stats()
    prompt = build_prompt(
        prompt_type="interpretation",
        version="v1",
        replacements={
            "extracted_features": json.dumps(extracted_features),
            "predicted_price": str(predicted_price),
            "summary_stats": json.dumps(summary_stats, indent=2),
        },
    )
    return ask_gemini(prompt=prompt)


def build_prompt(prompt_type: str, version: str, replacements: dict[str, str]) -> str:
    prompt_module = importlib.import_module(f"prompts.{prompt_type}.{version}.prompt")
    system_prompt = prompt_module.SYSTEM_PROMPT
    task_prompt = prompt_module.TASK_PROMPT
    few_shot_prompt = prompt_module.FEW_SHOT_PROMPT

    for key, value in replacements.items():
        placeholder = f"{{{{{key}}}}}"
        task_prompt = task_prompt.replace(placeholder, value)

    return f"{system_prompt}\n\n{few_shot_prompt}\n\n{task_prompt}".strip()
