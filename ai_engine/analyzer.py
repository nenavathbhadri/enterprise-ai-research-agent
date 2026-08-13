import json
from dataclasses import dataclass

from ai_engine.llm import LLMProvider


@dataclass
class Finding:
    claim: str
    evidence: str
    confidence: str
    source_id: int


class ResearchAnalyzer:
    """Extracts relevant, evidence-backed findings from research sources."""

    def __init__(self, llm: LLMProvider):
        self.llm = llm

    def extract_findings(
        self,
        question: str,
        content: str,
        source_id: int,
    ) -> list[Finding]:

        # Prevent unnecessarily large LLM requests.
        content = content[:15000]

        prompt = f"""
You are an enterprise research analyst.

Research question:
{question}

Analyze the source content below and extract only the most important
findings that are directly relevant to the research question.

Rules:
- Only use information present in the provided source.
- Do not invent facts.
- Do not use outside knowledge.
- Every finding must be supported by evidence from this source.
- Prefer specific and meaningful findings.
- Ignore information that is unrelated to the research question.
- Keep claims concise.
- Confidence must reflect the strength of the evidence.
- Return no more than 5 findings.

SOURCE ID:
{source_id}

SOURCE CONTENT:
{content}
"""

        schema = {
            "type": "OBJECT",
            "properties": {
                "findings": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "claim": {
                                "type": "STRING"
                            },
                            "evidence": {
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
                            "claim",
                            "evidence",
                            "confidence",
                        ],
                    },
                }
            },
            "required": ["findings"],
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

        findings = []

        for item in data.get("findings", []):
            claim = item.get("claim", "").strip()
            evidence = item.get("evidence", "").strip()
            confidence = item.get(
                "confidence",
                "low",
            ).strip().lower()

            if not claim or not evidence:
                continue

            findings.append(
                Finding(
                    claim=claim,
                    evidence=evidence,
                    confidence=confidence,
                    source_id=source_id,
                )
            )

        return findings