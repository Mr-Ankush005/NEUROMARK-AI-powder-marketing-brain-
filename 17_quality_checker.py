
"""
17_quality_checker.py

AI Marketing Campaign Generator
Content quality, completeness and brand compliance checker.
"""

import re
from typing import Any, Dict, List


# ============================================================
# 1. QUALITY CHECK CONFIGURATION
# ============================================================

MIN_CONTENT_LENGTH = 20
MAX_CONTENT_LENGTH = 10000

REQUIRED_CONTENT_FIELDS = [
    "campaign_name",
    "channel",
    "content_format",
]

TEXT_FIELDS = [
    "headline",
    "primary_text",
    "caption",
    "subject_line",
    "preview_text",
    "email_body",
    "call_to_action",
    "creative_direction",
]


# ============================================================
# 2. TEXT UTILITIES
# ============================================================

def normalize_text(text: str) -> str:
    """Normalize text for comparison."""
    return re.sub(r"\s+", " ", text.lower()).strip()


def get_content_text(content: Dict[str, Any]) -> str:
    """Combine generated text fields into one string."""
    parts = []

    for field in TEXT_FIELDS:
        value = content.get(field)

        if isinstance(value, str) and value.strip():
            parts.append(value.strip())

    hashtags = content.get("hashtags", [])

    if isinstance(hashtags, list):
        parts.extend(str(tag) for tag in hashtags)

    return " ".join(parts)


# ============================================================
# 3. BASIC CONTENT VALIDATION
# ============================================================

def check_required_fields(
    content: Dict[str, Any]
) -> List[str]:

    issues = []

    for field in REQUIRED_CONTENT_FIELDS:
        if not content.get(field):
            issues.append(f"Missing required field: {field}")

    return issues


def check_empty_content(
    content: Dict[str, Any]
) -> List[str]:

    issues = []

    populated = False

    for field in TEXT_FIELDS:
        value = content.get(field)

        if isinstance(value, str) and value.strip():
            populated = True
            break

    if not populated:
        issues.append("Generated content contains no usable text.")

    return issues


def check_content_length(
    content: Dict[str, Any]
) -> List[str]:

    issues = []

    text = get_content_text(content)

    if not text.strip():
        return issues

    length = len(text)

    if length < MIN_CONTENT_LENGTH:
        issues.append(
            f"Content is too short ({length} characters)."
        )

    if length > MAX_CONTENT_LENGTH:
        issues.append(
            f"Content exceeds maximum length ({MAX_CONTENT_LENGTH})."
        )

    return issues


# ============================================================
# 4. BRAND COMPLIANCE CHECKER
# ============================================================

def extract_phrases(value: Any) -> List[str]:
    """Convert saved phrase data into a list."""
    if not value:
        return []

    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]

    if isinstance(value, str):
        return [
            item.strip()
            for item in re.split(r"[,;\n]", value)
            if item.strip()
        ]

    return []


def check_prohibited_phrases(
    content: Dict[str, Any],
    brand_profile: Dict[str, Any],
) -> List[str]:

    issues = []

    generated_text = normalize_text(get_content_text(content))

    prohibited = extract_phrases(
        brand_profile.get("prohibited_phrases", "")
    )

    for phrase in prohibited:
        normalized_phrase = normalize_text(phrase)

        if normalized_phrase and normalized_phrase in generated_text:
            issues.append(
                f"Prohibited phrase detected: '{phrase}'"
            )

    return issues


def check_approved_claims(
    content: Dict[str, Any],
    brand_profile: Dict[str, Any],
) -> List[str]:

    issues = []

    approved_claims = extract_phrases(
        brand_profile.get("approved_claims", "")
    )

    generated_text = normalize_text(get_content_text(content))

    if not approved_claims:
        issues.append(
            "No approved claims are configured. "
            "Verify all product claims manually."
        )

    return issues


def check_disclaimers(
    content: Dict[str, Any],
    brand_profile: Dict[str, Any],
) -> List[str]:

    issues = []

    required_disclaimers = extract_phrases(
        brand_profile.get("disclaimers", "")
    )

    generated_text = normalize_text(get_content_text(content))

    for disclaimer in required_disclaimers:
        if normalize_text(disclaimer) not in generated_text:
            issues.append(
                f"Required disclaimer may be missing: '{disclaimer}'"
            )

    return issues


# ============================================================
# 5. CONTENT QUALITY CHECKS
# ============================================================

def check_call_to_action(
    content: Dict[str, Any]
) -> List[str]:

    issues = []

    if not content.get("call_to_action"):
        issues.append("Call to action is missing.")

    return issues


def check_hashtags(
    content: Dict[str, Any]
) -> List[str]:

    issues = []

    hashtags = content.get("hashtags", [])

    if not isinstance(hashtags, list):
        issues.append("Hashtags must be provided as a list.")
        return issues

    if len(hashtags) > 30:
        issues.append("Too many hashtags. Review platform suitability.")

    return issues


def check_human_review(
    content: Dict[str, Any]
) -> List[str]:

    issues = []

    if content.get("human_review_required") is not True:
        issues.append(
            "Human review flag is not enabled."
        )

    return issues


# ============================================================
# 6. MAIN QUALITY CHECKER
# ============================================================

def check_content_quality(
    content: Dict[str, Any],
    brand_profile: Dict[str, Any] = None,
) -> Dict[str, Any]:

    if not isinstance(content, dict):
        raise ValueError("Content must be a dictionary.")

    if brand_profile is None:
        brand_profile = {}

    if not isinstance(brand_profile, dict):
        raise ValueError("Brand profile must be a dictionary.")

    issues = []
    warnings = []

    # Basic checks
    issues.extend(check_required_fields(content))
    issues.extend(check_empty_content(content))
    issues.extend(check_content_length(content))

    # Brand compliance checks
    issues.extend(
        check_prohibited_phrases(content, brand_profile)
    )

    warnings.extend(
        check_approved_claims(content, brand_profile)
    )

    warnings.extend(
        check_disclaimers(content, brand_profile)
    )

    # Quality checks
    warnings.extend(check_call_to_action(content))
    warnings.extend(check_hashtags(content))
    warnings.extend(check_human_review(content))

    # Include model-generated compliance notes
    compliance_notes = content.get("compliance_notes", [])

    if isinstance(compliance_notes, list):
        warnings.extend(
            str(note) for note in compliance_notes if note
        )
    elif compliance_notes:
        warnings.append(str(compliance_notes))

    # Remove duplicate messages
    issues = list(dict.fromkeys(issues))
    warnings = list(dict.fromkeys(warnings))

    # Score
    total_checks = 10
    failed_checks = min(len(issues), total_checks)

    score = max(
        0,
        round(
            ((total_checks - failed_checks) / total_checks) * 100
        )
    )

    # Final status
    if issues:
        status = "Needs Improvement"
    elif warnings:
        status = "Passed with Warnings"
    else:
        status = "Passed"

    return {
        "quality_score": score,
        "status": status,
        "is_acceptable": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "issue_count": len(issues),
        "warning_count": len(warnings),
        "human_review_required": True,
    }


# ============================================================
# 7. FORMATTED QUALITY REPORT
# ============================================================

def format_quality_report(
    result: Dict[str, Any]
) -> str:

    lines = [
        "MARKETING CONTENT QUALITY REPORT",
        "=" * 40,
        f"Quality Score: {result['quality_score']}%",
        f"Status: {result['status']}",
        f"Acceptable: {result['is_acceptable']}",
        "",
        "ISSUES:",
    ]

    if result["issues"]:
        for issue in result["issues"]:
            lines.append(f"- {issue}")
    else:
        lines.append("No critical issues detected.")

    lines.extend(["", "WARNINGS:"])

    if result["warnings"]:
        for warning in result["warnings"]:
            lines.append(f"- {warning}")
    else:
        lines.append("No warnings detected.")

    lines.extend([
        "",
        "Human review required before publication.",
    ])

    return "\n".join(lines)


# ============================================================
# 8. GENERAL VALIDATION HELPER
# ============================================================

def is_content_publishable(
    content: Dict[str, Any],
    brand_profile: Dict[str, Any] = None,
) -> bool:

    result = check_content_quality(
        content,
        brand_profile,
    )

    # Automated checks never grant publication approval.
    return False
