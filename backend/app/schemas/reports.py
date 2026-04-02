from pydantic import BaseModel


class ReportGenerateRequest(BaseModel):
    run_id: int
    report_type: str = "run_summary"
