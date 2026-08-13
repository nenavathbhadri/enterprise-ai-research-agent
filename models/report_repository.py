from sqlalchemy.orm import Session

from models.database import ResearchReport


class ReportRepository:
    """Handles persistence of generated research reports."""

    def __init__(self, db: Session):
        self.db = db

    def save_report(
        self,
        project_id: int,
        executive_summary: str,
        key_findings: list[str],
        agreements: list[str],
        contradictions: list[str],
        uncertainties: list[str],
        business_implications: list[str],
        conclusion: str,
    ) -> ResearchReport:

        report = ResearchReport(
            project_id=project_id,
            executive_summary=executive_summary,
            key_findings="\n".join(key_findings),
            agreements="\n".join(agreements),
            contradictions="\n".join(contradictions),
            uncertainties="\n".join(uncertainties),
            business_implications="\n".join(business_implications),
            conclusion=conclusion,
        )

        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)

        return report

    def get_project_report(
        self,
        project_id: int,
    ) -> ResearchReport | None:

        return (
            self.db.query(ResearchReport)
            .filter(
                ResearchReport.project_id == project_id
            )
            .order_by(
                ResearchReport.created_at.desc()
            )
            .first()
        )