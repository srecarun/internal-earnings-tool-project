from datetime import date
from typing import List

from pydantic import BaseModel, Field


class Metric(BaseModel):
    label: str
    value: str


class SourceLink(BaseModel):
    label: str
    url: str


class EarningsSummaryResponse(BaseModel):
    company_name: str
    ticker: str
    as_of_date: date
    summary: str
    metrics: List[Metric]
    highlights: List[str]
    watchpoints: List[str]
    sources: List[SourceLink]


class EarningsSummaryPdfRequest(BaseModel):
    summary: EarningsSummaryResponse = Field(
        ..., description="Structured summary payload to convert to PDF."
    )
