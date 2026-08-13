from sqlalchemy.orm import Session

from models.database import Comparison


class ComparisonRepository:
    """Handles persistence of cross-source finding comparisons."""

    def __init__(self, db: Session):
        self.db = db

    def save_comparison(
        self,
        project_id: int,
        finding_a_id: int,
        finding_b_id: int,
        relationship: str,
        explanation: str,
        confidence: str,
    ) -> Comparison:

        comparison = Comparison(
            project_id=project_id,
            finding_a_id=finding_a_id,
            finding_b_id=finding_b_id,
            relationship=relationship,
            explanation=explanation,
            confidence=confidence,
        )

        self.db.add(comparison)
        self.db.commit()
        self.db.refresh(comparison)

        return comparison

    def get_project_comparisons(
        self,
        project_id: int,
    ) -> list[Comparison]:

        return (
            self.db.query(Comparison)
            .filter(Comparison.project_id == project_id)
            .all()
        )