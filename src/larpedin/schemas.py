from pydantic import BaseModel, Field


class Posting(BaseModel):
    source: str = Field(min_length=1)
    external_job_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    company: str = Field(min_length=1)
    location: str = Field(min_length=1)
    url: str = Field(min_length=1)
    details: list[str]
