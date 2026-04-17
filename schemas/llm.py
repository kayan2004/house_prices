from pydantic import BaseModel

from schemas.features import OptionalHouseFeatures

class ExtractedFeatures(OptionalHouseFeatures):
    pass


class FeatureExtractionResponse(ExtractedFeatures):
    extracted_fields: list[str]
    missing_fields: list[str]


class AgentQueryRequest(BaseModel):
    prompt: str
    prompt_version: str = "v1"
    completed_features: ExtractedFeatures | None = None


class AgentQueryResponse(BaseModel):
    status: str
    extracted_features: FeatureExtractionResponse
    predicted_price: float | None = None
    interpretation: str | None = None
    message: str | None = None
