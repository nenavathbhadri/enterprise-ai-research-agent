import json
from dataclasses import dataclass

from ai_engine.llm import LLMProvider
from models.database import Comparison, Finding


@dataclass
class ResearchConclusion:
    executive_summary: str
    key_findings: list[str]
    agreements: list[str]
    contradictions: list[str]
    uncertainties: list[str]
    business_implications: list[str]
    conclusion: str


class ConclusionGenerator:
    """Generates an evidence-grounded research conclusion."""

    def __init__(self, llm: LLMProvider):
        self.llm = llm

    def generate(
        self,
        question: str,
        findings: list[Finding],
        comparisons: list[Comparison],
    ) -> ResearchConclusion:

        if not findings:
            raise ValueError(
                "Cannot generate a conclusion without findings."
            )

        finding_text = "\n\n".join(
            [
                (
                    f"FINDING ID: {finding.id}\n"
                    f"SOURCE ID: {finding.source_id}\n"
                    f"CLAIM: {finding.claim}\n"
                    f"EVIDENCE: {finding.evidence}\n"
                    f"CONFIDENCE: {finding.confidence}"
                )
                for finding in findings
            ]
        )

        comparison_text = "\n\n".join(
            [
                (
                    f"COMPARISON ID: {comparison.id}\n"
                    f"FINDING A: {comparison.finding_a_id}\n"
                    f"FINDING B: {comparison.finding_b_id}\n"
                    f"RELATIONSHIP: {comparison.relationship}\n"
                    f"EXPLANATION: {comparison.explanation}\n"
                    f"CONFIDENCE: {comparison.confidence}"
                )
                for comparison in comparisons
            ]
        )

        if not comparison_text:
            comparison_text = "No cross-source comparisons available."

        prompt = f"""
You are an enterprise research analyst.

Generate a research conclusion using ONLY the evidence supplied below.

RESEARCH QUESTION:
{question}

FINDINGS:
{finding_text}

CROSS-SOURCE COMPARISONS:
{comparison_text}

Rules:
- Use only the supplied findings and comparisons.
- Do not introduce outside facts.
- Do not invent statistics, companies, sources, or evidence.
- Do not treat an unsupported assumption as a fact.
- Distinguish evidence from interpretation.
- Mention uncertainty where evidence is limited.
- Contradictions must only be reported when the supplied comparisons
  identify a genuine contradiction.
- Business implications must be reasonable interpretations of the
  supplied evidence.
- Keep the executive summary concise.
- Make the conclusion directly answer the research question.

Return ONLY valid JSON.
"""

        schema = {
            "type": "OBJECT",
            "properties": {
                "executive_summary": {
                    "type": "STRING"
                },
                "key_findings": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },
                "agreements": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },
                "contradictions": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },
                "uncertainties": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },
                "business_implications": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },
                "conclusion": {
                    "type": "STRING"
                }
            },
            "required": [
                "executive_summary",
                "key_findings",
                "agreements",
                "contradictions",
                "uncertainties",
                "business_implications",
                "conclusion"
            ]
        }

        response = self.llm.generate_json(
            prompt,
            schema,
        )

        try:
            data = json.loads(response)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Gemini returned invalid JSON: {exc}"
            ) from exc

        return ResearchConclusion(
            executive_summary=data.get(
                "executive_summary",
                "",
            ).strip(),

            key_findings=[
                item.strip()
                for item in data.get(
                    "key_findings",
                    [],
                )
                if item.strip()
            ],

            agreements=[
                item.strip()
                for item in data.get(
                    "agreements",
                    [],
                )
                if item.strip()
            ],

            contradictions=[
                item.strip()
                for item in data.get(
                    "contradictions",
                    [],
                )
                if item.strip()
            ],

            uncertainties=[
                item.strip()
                for item in data.get(
                    "uncertainties",
                    [],
                )
                if item.strip()
            ],

            business_implications=[
                item.strip()
                for item in data.get(
                    "business_implications",
                    [],
                )
                if item.strip()
            ],

            conclusion=data.get(
                "conclusion",
                "",
            ).strip(),
        )