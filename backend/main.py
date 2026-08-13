from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ai_engine.analyzer import ResearchAnalyzer
from ai_engine.comparator import FindingComparator
from ai_engine.conclusion import ConclusionGenerator
from ai_engine.llm import GeminiProvider

from models.database import (
    Comparison,
    Finding,
    ResearchProject,
    ResearchReport,
    SessionLocal,
    Source,
)

from models.comparison_repository import ComparisonRepository
from models.finding_repository import FindingRepository
from models.report_repository import ReportRepository

from research.collector import WebContentCollector
from research.search import DuckDuckGoSearchProvider
from research.service import ResearchService


# =========================================================
# APPLICATION
# =========================================================

app = FastAPI(
    title="Enterprise AI Research Agent",
    description=(
        "Evidence-grounded enterprise research and "
        "AI analysis platform."
    ),
    version="1.0.0",
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# REQUEST / RESPONSE MODELS
# =========================================================

class ResearchRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=5,
        max_length=1000,
    )

    max_results: int = Field(
        default=3,
        ge=1,
        le=10,
    )


class ResearchResponse(BaseModel):
    project_id: int
    sources_found: int
    sources_stored: int
    sources_failed: int
    findings_generated: int


# =========================================================
# ROOT
# =========================================================

@app.get("/")
def root() -> dict[str, str]:
    return {
        "application": "Enterprise AI Research Agent",
        "status": "running",
        "version": "1.0.0",
    }


# =========================================================
# HEALTH
# =========================================================

@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "healthy",
    }


# =========================================================
# RUN RESEARCH
# =========================================================

@app.post(
    "/research",
    response_model=ResearchResponse,
)
def run_research(
    request: ResearchRequest,
) -> ResearchResponse:

    try:

        # -----------------------------------------------------
        # Gemini
        # -----------------------------------------------------

        llm = GeminiProvider()

        analyzer = ResearchAnalyzer(
            llm
        )

        # -----------------------------------------------------
        # Research service
        # -----------------------------------------------------

        service = ResearchService(
            search_provider=DuckDuckGoSearchProvider(),
            collector=WebContentCollector(),
            analyzer=analyzer,
        )

        # -----------------------------------------------------
        # Run research
        # -----------------------------------------------------

        result = service.run_research(
            question=request.question,
            max_results=request.max_results,
        )

        # -----------------------------------------------------
        # Retrieve generated findings
        # -----------------------------------------------------

        db = SessionLocal()

        try:

            project = db.get(
                ResearchProject,
                result.project_id,
            )

            if project is None:
                raise HTTPException(
                    status_code=404,
                    detail="Research project not found.",
                )

            findings = (
                db.query(Finding)
                .filter(
                    Finding.project_id
                    == result.project_id
                )
                .all()
            )

            # -------------------------------------------------
            # Generate cross-source comparisons
            # -------------------------------------------------

            comparisons = FindingComparator(
                llm
            ).compare(
                project.question,
                findings,
            )

            comparison_repo = ComparisonRepository(db)

            for comparison in comparisons:

                comparison_repo.save_comparison(
                    project_id=result.project_id,
                    finding_a_id=comparison.finding_a_id,
                    finding_b_id=comparison.finding_b_id,
                    relationship=comparison.relationship,
                    explanation=comparison.explanation,
                    confidence=comparison.confidence,
                )

            # -------------------------------------------------
            # Retrieve stored comparisons
            # -------------------------------------------------

            stored_comparisons = (
                db.query(Comparison)
                .filter(
                    Comparison.project_id
                    == result.project_id
                )
                .all()
            )

            # -------------------------------------------------
            # Generate final conclusion
            # -------------------------------------------------

            conclusion = ConclusionGenerator(
                llm
            ).generate(
                question=project.question,
                findings=findings,
                comparisons=stored_comparisons,
            )

            # -------------------------------------------------
            # Save final report
            # -------------------------------------------------

            report_repo = ReportRepository(db)

            report_repo.save_report(
                project_id=result.project_id,
                executive_summary=(
                    conclusion.executive_summary
                ),
                key_findings=(
                    conclusion.key_findings
                ),
                agreements=(
                    conclusion.agreements
                ),
                contradictions=(
                    conclusion.contradictions
                ),
                uncertainties=(
                    conclusion.uncertainties
                ),
                business_implications=(
                    conclusion.business_implications
                ),
                conclusion=conclusion.conclusion,
            )

        finally:
            db.close()

        # -----------------------------------------------------
        # Return API response
        # -----------------------------------------------------

        return ResearchResponse(
            project_id=result.project_id,
            sources_found=result.sources_found,
            sources_stored=result.sources_stored,
            sources_failed=result.sources_failed,
            findings_generated=result.findings_generated,
        )

    except HTTPException:
        raise

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc


# =========================================================
# RESEARCH HISTORY
# =========================================================

@app.get("/research/projects")
def list_research_projects() -> list[dict[str, Any]]:
    """
    Return all research projects ordered by newest first.
    """

    db = SessionLocal()

    try:

        projects = (
            db.query(ResearchProject)
            .order_by(
                ResearchProject.id.desc()
            )
            .all()
        )

        return [
            {
                "id": project.id,
                "question": project.question,
                "title": project.title,
                "status": project.status,
                "created_at": project.created_at,
            }
            for project in projects
        ]

    finally:
        db.close()


# =========================================================
# GET COMPLETE RESEARCH PROJECT
# =========================================================

@app.get("/research/{project_id}")
def get_research(
    project_id: int,
) -> dict[str, Any]:

    db = SessionLocal()

    try:

        # -----------------------------------------------------
        # Project
        # -----------------------------------------------------

        project = db.get(
            ResearchProject,
            project_id,
        )

        if project is None:
            raise HTTPException(
                status_code=404,
                detail="Research project not found.",
            )

        # -----------------------------------------------------
        # Sources
        # -----------------------------------------------------

        sources = (
            db.query(Source)
            .filter(
                Source.project_id
                == project_id
            )
            .all()
        )

        # -----------------------------------------------------
        # Findings
        # -----------------------------------------------------

        findings = (
            db.query(Finding)
            .filter(
                Finding.project_id
                == project_id
            )
            .all()
        )

        # -----------------------------------------------------
        # Comparisons
        # -----------------------------------------------------

        comparisons = (
            db.query(Comparison)
            .filter(
                Comparison.project_id
                == project_id
            )
            .all()
        )

        # -----------------------------------------------------
        # Latest report
        # -----------------------------------------------------

        report = (
            db.query(ResearchReport)
            .filter(
                ResearchReport.project_id
                == project_id
            )
            .order_by(
                ResearchReport.created_at.desc()
            )
            .first()
        )

        # -----------------------------------------------------
        # Response
        # -----------------------------------------------------

        return {
            "project": {
                "id": project.id,
                "question": project.question,
                "title": project.title,
                "status": project.status,
                "created_at": project.created_at,
            },

            "sources": [
                {
                    "id": source.id,
                    "title": source.title,
                    "url": source.url,
                    "publisher": source.publisher,
                    "source_type": source.source_type,
                    "status": getattr(
                        source,
                        "status",
                        None,
                    ),
                }
                for source in sources
            ],

            "findings": [
                {
                    "id": finding.id,
                    "source_id": finding.source_id,
                    "claim": finding.claim,
                    "evidence": finding.evidence,
                    "confidence": finding.confidence,
                }
                for finding in findings
            ],

            "comparisons": [
                {
                    "id": comparison.id,
                    "finding_a_id": (
                        comparison.finding_a_id
                    ),
                    "finding_b_id": (
                        comparison.finding_b_id
                    ),
                    "relationship": (
                        comparison.relationship
                    ),
                    "explanation": (
                        comparison.explanation
                    ),
                    "confidence": (
                        comparison.confidence
                    ),
                }
                for comparison in comparisons
            ],

            "report": (
                {
                    "id": report.id,

                    "executive_summary": (
                        report.executive_summary
                    ),

                    "key_findings": (
                        report.key_findings
                    ),

                    "agreements": (
                        report.agreements
                    ),

                    "contradictions": (
                        report.contradictions
                    ),

                    "uncertainties": (
                        report.uncertainties
                    ),

                    "business_implications": (
                        report.business_implications
                    ),

                    "conclusion": (
                        report.conclusion
                    ),

                    "created_at": (
                        report.created_at
                    ),
                }

                if report

                else None
            ),
        }

    finally:
        db.close()


# =========================================================
# SOURCES
# =========================================================

@app.get("/research/{project_id}/sources")
def get_sources(
    project_id: int,
) -> list[dict[str, Any]]:

    db = SessionLocal()

    try:

        sources = (
            db.query(Source)
            .filter(
                Source.project_id
                == project_id
            )
            .all()
        )

        return [
            {
                "id": source.id,
                "title": source.title,
                "url": source.url,
                "publisher": source.publisher,
                "source_type": source.source_type,
                "status": getattr(
                    source,
                    "status",
                    None,
                ),
            }
            for source in sources
        ]

    finally:
        db.close()


# =========================================================
# FINDINGS
# =========================================================

@app.get("/research/{project_id}/findings")
def get_findings(
    project_id: int,
) -> list[dict[str, Any]]:

    db = SessionLocal()

    try:

        findings = (
            db.query(Finding)
            .filter(
                Finding.project_id
                == project_id
            )
            .all()
        )

        return [
            {
                "id": finding.id,
                "source_id": finding.source_id,
                "claim": finding.claim,
                "evidence": finding.evidence,
                "confidence": finding.confidence,
            }
            for finding in findings
        ]

    finally:
        db.close()


# =========================================================
# COMPARISONS
# =========================================================

@app.get("/research/{project_id}/comparisons")
def get_comparisons(
    project_id: int,
) -> list[dict[str, Any]]:

    db = SessionLocal()

    try:

        comparisons = (
            db.query(Comparison)
            .filter(
                Comparison.project_id
                == project_id
            )
            .all()
        )

        return [
            {
                "id": comparison.id,

                "finding_a_id": (
                    comparison.finding_a_id
                ),

                "finding_b_id": (
                    comparison.finding_b_id
                ),

                "relationship": (
                    comparison.relationship
                ),

                "explanation": (
                    comparison.explanation
                ),

                "confidence": (
                    comparison.confidence
                ),
            }
            for comparison in comparisons
        ]

    finally:
        db.close()


# =========================================================
# REPORT
# =========================================================

@app.get("/research/{project_id}/report")
def get_report(
    project_id: int,
) -> dict[str, Any]:

    db = SessionLocal()

    try:

        report = (
            db.query(ResearchReport)
            .filter(
                ResearchReport.project_id
                == project_id
            )
            .order_by(
                ResearchReport.created_at.desc()
            )
            .first()
        )

        if report is None:
            raise HTTPException(
                status_code=404,
                detail="Research report not found.",
            )

        return {
            "id": report.id,
            "project_id": report.project_id,

            "executive_summary": (
                report.executive_summary
            ),

            "key_findings": (
                report.key_findings
            ),

            "agreements": (
                report.agreements
            ),

            "contradictions": (
                report.contradictions
            ),

            "uncertainties": (
                report.uncertainties
            ),

            "business_implications": (
                report.business_implications
            ),

            "conclusion": (
                report.conclusion
            ),

            "created_at": (
                report.created_at
            ),
        }

    finally:
        db.close()