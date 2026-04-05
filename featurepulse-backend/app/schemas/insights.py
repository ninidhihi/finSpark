from pydantic import BaseModel


class InsightItem(BaseModel):
    type: str
    title: str
    description: str
    severity: str
    feature_names: list[str]
    metric: float | int | None


class InsightResponse(BaseModel):
    insights: list[InsightItem]
