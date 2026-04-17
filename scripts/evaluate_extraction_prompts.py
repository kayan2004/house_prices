import json
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from schemas.llm import ExtractedFeatures
from services.llm import ask_gemini, parse_json_response
from routers.llm import build_prompt


VERSIONS = ["v1", "v2"]
EVAL_CASES_PATH = Path("prompts/house_feature_extraction/eval_cases.jsonl")
FEATURE_CONSTRAINTS_PATH = Path("model/feature_constraints.json")
OUTPUT_DIR = Path("prompt_logs")
MODEL_NAME = "gemma-4-31b-it"


def load_eval_cases() -> list[dict]:
    cases = []
    for line in EVAL_CASES_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            cases.append(json.loads(line))
    return cases


def load_feature_constraints() -> dict:
    return json.loads(FEATURE_CONSTRAINTS_PATH.read_text(encoding="utf-8"))


def build_extraction_prompt(version: str, user_prompt: str, feature_constraints: dict) -> str:
    return build_prompt(
        prompt_type="house_feature_extraction",
        version=version,
        replacements={
            "user_prompt": user_prompt,
            "feature_constraints": json.dumps(feature_constraints, indent=2),
        },
    )


def run_case(version: str, case: dict, feature_constraints: dict) -> dict:
    prompt = build_extraction_prompt(version, case["input"], feature_constraints)
    raw_output = ask_gemini(
        prompt=prompt,
        model=MODEL_NAME,
        response_json_schema=ExtractedFeatures.model_json_schema(),
    )

    try:
        parsed_output = parse_json_response(raw_output)
        validated_output = ExtractedFeatures.model_validate(parsed_output).model_dump(exclude_none=True)
        validation_result = "passed"
    except Exception as error:
        validated_output = None
        validation_result = f"failed: {error}"

    expected_output = case["expected"]
    exact_match = validated_output == expected_output if validated_output is not None else False

    return {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "version": version,
        "case_id": case["id"],
        "input": case["input"],
        "expected_output": expected_output,
        "raw_output": raw_output,
        "validated_output": validated_output,
        "validation_result": validation_result,
        "exact_match": exact_match,
    }


def build_markdown_summary(summary: dict, results: list[dict], log_path: Path) -> str:
    lines = [
        "# Feature Extraction Prompt Evaluation",
        "",
        f"Raw log: `{log_path.name}`",
        "",
        "## Summary",
        "",
        "| Version | Total Cases | Validation Passes | Exact Matches |",
        "|---|---:|---:|---:|",
    ]

    for version in VERSIONS:
        version_summary = summary[version]
        lines.append(
            f"| {version} | {version_summary['total_cases']} | "
            f"{version_summary['validation_passes']} | {version_summary['exact_matches']} |"
        )

    winner = max(
        VERSIONS,
        key=lambda version: (
            summary[version]["validation_passes"],
            summary[version]["exact_matches"],
        ),
    )

    lines.extend(
        [
            "",
            "## Winner",
            "",
            f"`{winner}` based on higher validation passes, then exact matches.",
            "",
            "## Failed Or Mismatched Cases",
            "",
        ]
    )

    for version in VERSIONS:
        version_results = [
            result
            for result in results
            if result["version"] == version and not result["exact_match"]
        ]

        lines.append(f"### {version}")
        lines.append("")

        if not version_results:
            lines.append("No failed or mismatched cases.")
            lines.append("")
            continue

        for result in version_results:
            lines.extend(
                [
                    f"- Case: `{result['case_id']}`",
                    f"  Validation: `{result['validation_result']}`",
                    f"  Input: `{result['input']}`",
                    f"  Expected: `{json.dumps(result['expected_output'])}`",
                    f"  Actual: `{json.dumps(result['validated_output'])}`",
                    "",
                ]
            )

    return "\n".join(lines)


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    feature_constraints = load_feature_constraints()
    eval_cases = load_eval_cases()

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    log_path = OUTPUT_DIR / f"feature_extraction_eval_{timestamp}.jsonl"
    report_path = OUTPUT_DIR / f"feature_extraction_eval_{timestamp}.md"

    results = []
    for version in VERSIONS:
        for case in eval_cases:
            result = run_case(version, case, feature_constraints)
            results.append(result)

    with log_path.open("w", encoding="utf-8") as file:
        for result in results:
            file.write(json.dumps(result) + "\n")

    summary = {}
    for version in VERSIONS:
        version_results = [result for result in results if result["version"] == version]
        passed = sum(result["validation_result"] == "passed" for result in version_results)
        exact_matches = sum(result["exact_match"] for result in version_results)
        summary[version] = {
            "total_cases": len(version_results),
            "validation_passes": passed,
            "exact_matches": exact_matches,
        }

    markdown_summary = build_markdown_summary(summary, results, log_path)
    report_path.write_text(markdown_summary, encoding="utf-8")

    print(
        json.dumps(
            {
                "log_path": str(log_path),
                "report_path": str(report_path),
                "summary": summary,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
