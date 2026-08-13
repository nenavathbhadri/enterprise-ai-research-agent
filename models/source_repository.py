from sqlalchemy.orm import Session

from models.database import ResearchProject, Source


class SourceRepository:
    """Handles persistence of research projects and sources."""

    def __init__(self, db: Session):
        self.db = db

    def create_project(
        self,
        question: str,
        title: str | None = None,
    ) -> ResearchProject:
        project = ResearchProject(
            question=question,
            title=title,
            status="researching",
        )

        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)

        return project

    def save_source(
        self,
        project_id: int,
        title: str,
        url: str,
        content: str | None = None,
        publisher: str | None = None,
        source_type: str = "web",
        status: str = "collected",
        error_message: str | None = None,
    ) -> Source:

        source = Source(
            project_id=project_id,
            title=title,
            url=url,
            content=content,
            publisher=publisher,
            source_type=source_type,
            status=status,
            error_message=error_message,
        )

        self.db.add(source)
        self.db.commit()
        self.db.refresh(source)

        return source

    def get_project(
        self,
        project_id: int,
    ) -> ResearchProject | None:
        return self.db.get(
            ResearchProject,
            project_id,
        )

    def get_sources(
        self,
        project_id: int,
    ) -> list[Source]:
        return (
            self.db.query(Source)
            .filter(Source.project_id == project_id)
            .all()
        )