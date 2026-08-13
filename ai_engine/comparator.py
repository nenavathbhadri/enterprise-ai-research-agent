import json
from dataclasses import dataclass

from ai_engine.llm import LLMProvider
from models.database import Finding


@dataclass
class ComparisonResult:
    finding_a_id: int
    finding_b_id: int
    relationship: str
    explanation: str
    confidence: str


class FindingComparator:
    """Compares findings across multiple research sources."""

    def __init__(self, llm: LLMProvider):
        self.llm = llm

    def compare(
        self,
        question: str,
        findings: list[Finding],
    ) -> list[ComparisonResult]:

        if len(findings) < 2:
            return []

        # Keep the comparison prompt reasonably small.
        findings = findings[:20]

        finding_text = "\n\n".join(
            [
                (
                    f"FINDING {finding.id}\n"
                    f"SOURCE ID: {finding.source_id}\n"
                    f"CLAIM: {finding.claim}\n"
                    f"EVIDENCE: {finding.evidence}\n"
                    f"CONFIDENCE: {finding.confidence}"
                )
                for finding in findings
            ]
        )

        prompt = f"""
You are an enterprise research analyst.

Research question:
{question}

Compare the findings below.

Identify meaningful relationships between findings from different
sources.

Allowed relationship values:

- agreement
- support
- contradiction
- unrelated

Rules:
- Compare only findings that are meaningfully related.
- Do not invent facts.
- Do not assume two findings conflict simply because they use different
  wording.
- A contradiction means the findings make materially incompatible claims.
- "support" means one finding provides evidence that strengthens another.
- "agreement" means different sources make substantially consistent claims.
- Ignore unrelated findings.
- Prefer fewer high-quality comparisons over many weak comparisons.
- Only compare findings from different sources.

Return ONLY valid JSON.

FINDINGS:

{finding_text}
"""

        schema = {
            "type": "OBJECT",
            "properties": {
                "comparisons": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "finding_a_id": {
                                "type": "INTEGER"
                            },
                            "finding_b_id": {
                                "type": "INTEGER"
                            },
                            "relationship": {
                                "type": "STRING",
                                "enum": [
                                    "agreement",
                                    "support",
                                    "contradiction",
                                    "unrelated",
                                ],
                            },
                            "explanation": {
                                "type": "STRING"
                            },
                            "confidence": {
                                "type": "STRING",
                                "enum": [
                                    "high",
                                    "medium",
                                    "low",
                                ],
                            },
                        },
                        "required": [
                            "finding_a_id",
                            "finding_b_id",
                            "relationship",
                            "explanation",
                            "confidence",
                        ],
                    },
                }
            },
            "required": ["comparisons"],
        }

        response = self.llm.generate_json(
            prompt,
            schema,
        )

        data = json.loads(response)

        valid_ids = {finding.id for finding in findings}

        results = []

        for item in data.get("comparisons", []):
            finding_a_id = item.get("finding_a_id")
            finding_b_id = item.get("finding_b_id")

            if (
                finding_a_id not in valid_ids
                or finding_b_id not in valid_ids
                or finding_a_id == finding_b_id
            ):
                continue

            relationship = item.get(
                "relationship",
                "unrelated",
            )

            if relationship == "unrelated":
                continue

            results.append(
                ComparisonResult(
                    finding_a_id=finding_a_id,
                    finding_b_id=finding_b_id,
                    relationship=relationship,
                    explanation=item.get(
                        "explanation",
                        "",
                    ).strip(),
                    confidence=item.get(
                        "confidence",
                        "low",
                    ),
                )
            )

        return results