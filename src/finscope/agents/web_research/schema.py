from pydantic import BaseModel, HttpUrl


class ResearchFinding(BaseModel):
    claim: str
    evidence: str
    source_urls: list[HttpUrl]


class WebResearchResult(BaseModel):
    summary: str
    findings: list[ResearchFinding]
    limitations: list[str]
    unresolved_questions: list[str]
