from dataclasses import dataclass

from ai_engine.analyzer import ResearchAnalyzer
from models.database import SessionLocal, Source
from models.finding_repository import FindingRepository
from models.source_repository import SourceRepository
from research.collector import WebContentCollector
from research.search import SearchProvider


@dataclass
class ResearchRunResult:
    project_id: int
    sources_found: int
    sources_stored: int
    sources_failed: int
    findings_generated: int


class ResearchService:
    """Orchestrates search, collection, AI analysis, and persistence."""

    def __init__(
        self,
        search_provider: SearchProvider,
        collector: WebContentCollector,
        analyzer: ResearchAnalyzer,
    ):
        self.search_provider = search_provider
        self.collector = collector
        self.analyzer = analyzer

    def run_research(
        self,
        question: str,
        max_results: int = 5,
    ) -> ResearchRunResult:

        db = SessionLocal()

        try:
            source_repository = SourceRepository(db)
            finding_repository = FindingRepository(db)

            # -------------------------------------------------
            # STEP 0: Create research project
            # -------------------------------------------------

            project = source_repository.create_project(
                question=question,
                title=f"Research: {question}",
            )

            project.status = "researching"
            db.commit()

            # -------------------------------------------------
            # STEP 1: Search for relevant sources
            # -------------------------------------------------

            search_results = self.search_provider.search(
                question,
                max_results=max_results,
            )

            stored_count = 0
            failed_count = 0
            findings_count = 0

            # Track URLs during this run as an additional
            # protection against duplicate search results.
            processed_urls = set()

            for result in search_results:

                # -------------------------------------------------
                # STEP 1A: Skip duplicate URLs
                # -------------------------------------------------

                normalized_url = result.url.strip().rstrip("/")

                if normalized_url in processed_urls:
                    print(
                        f"Skipping duplicate search result: "
                        f"{result.url}"
                    )
                    continue

                processed_urls.add(normalized_url)

                # Also check the database in case the same URL
                # already exists for this project.
                existing_source = (
                    db.query(Source)
                    .filter(
                        Source.project_id == project.id,
                        Source.url == result.url,
                    )
                    .first()
                )

                if existing_source:
                    print(
                        f"Skipping duplicate source: "
                        f"{result.url}"
                    )
                    continue

                # -------------------------------------------------
                # STEP 2: Collect source content
                # -------------------------------------------------

                try:
                    document = self.collector.collect(
                        url=result.url,
                        title=result.title,
                    )

                except Exception as exc:
                    print(
                        f"Failed to collect {result.url}: {exc}"
                    )

                    failed_count += 1

                    source_repository.save_source(
                        project_id=project.id,
                        title=result.title,
                        url=result.url,
                        content=None,
                        source_type="web",
                        status="failed",
                        error_message=str(exc),
                    )

                    continue

                # -------------------------------------------------
                # STEP 2A: Handle empty collection
                # -------------------------------------------------

                if document is None:
                    failed_count += 1

                    source_repository.save_source(
                        project_id=project.id,
                        title=result.title,
                        url=result.url,
                        content=None,
                        source_type="web",
                        status="failed",
                        error_message="Content collection failed.",
                    )

                    continue

                # -------------------------------------------------
                # STEP 3: Save successfully collected source
                # -------------------------------------------------

                try:
                    source = source_repository.save_source(
                        project_id=project.id,
                        title=document.title or result.title,
                        url=document.url,
                        content=document.content,
                        source_type="web",
                        status="collected",
                    )

                    stored_count += 1

                except Exception as exc:
                    print(
                        f"Failed to save source {result.url}: {exc}"
                    )

                    failed_count += 1
                    continue

                # -------------------------------------------------
                # STEP 4: Analyze source with Gemini
                # -------------------------------------------------

                try:
                    findings = self.analyzer.extract_findings(
                        question=question,
                        content=document.content,
                        source_id=source.id,
                    )

                    # -------------------------------------------------
                    # STEP 5: Persist findings
                    # -------------------------------------------------

                    for finding in findings:

                        finding_repository.save_finding(
                            project_id=project.id,
                            source_id=source.id,
                            claim=finding.claim,
                            evidence=finding.evidence,
                            confidence=finding.confidence,
                        )

                        findings_count += 1

                except Exception as exc:

                    print(
                        f"AI analysis failed for source "
                        f"{source.id}: {exc}"
                    )

                    # The source itself was successfully collected
                    # and stored, so it remains counted as stored.
                    #
                    # We don't increment sources_failed because
                    # sources_failed represents collection/storage
                    # failures, not AI analysis failures.
                    #
                    # The source can be analyzed again later.

                    continue

            # -------------------------------------------------
            # STEP 6: Update project status
            # -------------------------------------------------

            if failed_count == 0:
                project.status = "completed"
            else:
                project.status = "completed_with_warnings"

            db.commit()

            # -------------------------------------------------
            # STEP 7: Return research result
            # -------------------------------------------------

            return ResearchRunResult(
                project_id=project.id,
                sources_found=len(search_results),
                sources_stored=stored_count,
                sources_failed=failed_count,
                findings_generated=findings_count,
            )

        finally:
            db.close()