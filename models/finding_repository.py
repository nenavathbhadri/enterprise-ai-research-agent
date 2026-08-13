from sqlalchemy.orm import Session

from models.database import Finding


class FindingRepository:
    """Handles persistence of AI-generated research findings."""

    def __init__(self, db: Session):
        self.db = db

    def save_finding(
        self,
        project_id: int,
        source_id: int,
        claim: str,
        evidence: str,
        confidence: str,
    ) -> Finding:

        finding = Finding(
            project_id=project_id,
            source_id=source_id,
            claim=claim,
            evidence=evidence,
            confidence=confidence,
        )

        self.db.add(finding)
        self.db.commit()
        self.db.refresh(finding)

        return finding

    def get_project_findings(
        self,
        project_id: int,
    ) -> list[Finding]:

        return (
            self.db.query(Finding)
            .filter(Finding.project_id == project_id)
            .all()
        )

    def get_source_findings(
        self,
        source_id: int,
    ) -> list[Finding]:

        return (
            self.db.query(Finding)
            .filter(Finding.source_id == source_id)
            .all()
        )