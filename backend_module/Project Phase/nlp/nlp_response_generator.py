"""
nlp_response_generator.py
==========================
Converts the raw dictionary output from IntelligentQuerySystem.process_query()
into clean, human-readable natural language responses.

This file is 100% independent — it does NOT import or modify any ML file.
It receives a plain dict and returns a plain string.

Place at: Project Phase 5/Project Phase/nlp/nlp_response_generator.py
"""

import re
import random
from typing import Optional


# ─────────────────────────────────────────────────────────────────────────────
# INTENT OPENERS
# Each intent has 3 openers — one is picked per response
# ─────────────────────────────────────────────────────────────────────────────

OPENERS = {
    "Trend": [
        "Here is what the trend looks like for {metric}.",
        "Let me walk you through the trend in {metric}.",
        "I analysed the trend for {metric} — here is what I found.",
    ],
    "Predict": [
        "Based on historical data, here is the forecast for {metric}.",
        "Here is what to expect for {metric} {time}.",
        "Looking at the patterns in the data, here is my prediction for {metric}.",
    ],
    "Compare": [
        "Here is how {metric} compares across the groups.",
        "Let me break down the comparison for {metric}.",
        "Here is the comparison you asked for on {metric}.",
    ],
    "Summarise": [
        "Here is an overview of {metric}.",
        "Let me summarise the key insights for {metric}.",
        "Here is a quick summary of what the data shows for {metric}.",
    ],
}

DEFAULT_OPENER = "Here is what I found."


# ─────────────────────────────────────────────────────────────────────────────
# STAT LINE → SENTENCE CONVERSIONS
# ─────────────────────────────────────────────────────────────────────────────

STAT_CONVERSIONS = [
    (r"Average[:\s]+([\d.,]+)",            r"The average is \1."),
    (r"Median[:\s]+([\d.,]+)",             r"The median value is \1."),
    (r"Range[:\s]+([\d.,]+) to ([\d.,]+)", r"Values range from \1 to \2."),
    (r"Standard Deviation[:\s]+([\d.,]+)", r"The standard deviation is \1."),
    (r"Trend Direction[:\s]*(.+)",         r"The overall trend is \1."),
    (r"Trend Slope[:\s]*([\d.eE+\-]+)",    r"The trend slope is \1 per period."),
    (r"Predicted Value[^:]*[:\s]*([\d.,]+)",r"The predicted value is \1."),
    (r"Expected Trend[:\s]*(.+)",          r"The expected direction is \1."),
    (r"Current Average[:\s]*([\d.,]+)",    r"The current average stands at \1."),
    (r"Key Finding[:\s]*(.+)",             r"\1."),
    (r"Total Records[:\s]*([\d,]+)",       r"The dataset contains \1 customer records."),
    (r"Numeric Attributes[:\s]*(\d+)",     r"There are \1 numeric attributes in the data."),
    (r"Categorical Attributes[:\s]*(\d+)", r"There are \1 categorical attributes."),
    (r"Mean[:\s]+([\d.,]+)",               r"The mean is \1."),
    (r"Std Dev[:\s]+([\d.,]+)",            r"The standard deviation is \1."),
    (r"Min[:\s]+([\d.,]+)",                r"The minimum value is \1."),
    (r"Max[:\s]+([\d.,]+)",                r"The maximum value is \1."),
]


def _line_to_sentence(line: str) -> str:
    """Convert a single stat bullet line to a natural sentence."""
    for pattern, replacement in STAT_CONVERSIONS:
        result = re.sub(pattern, replacement, line, flags=re.IGNORECASE)
        if result != line:
            # Ensure ends with a period
            result = result.strip()
            if result and not result.endswith("."):
                result += "."
            return result
    # Fallback: return as-is with period
    line = line.strip()
    if line and not line.endswith("."):
        line += "."
    return line


def _clean_summary_lines(summary: str) -> list:
    """
    Strip emoji, bullet characters, and section header labels.
    Returns a list of clean data-point strings.
    """
    # Remove emoji (broad ranges)
    text = re.sub(
        r'[\U0001F300-\U0001FFFF\U00002600-\U000027BF'
        r'\U0001F600-\U0001F64F\U0001F680-\U0001F6FF'
        r'\U0001F900-\U0001F9FF\U00002702-\U000027B0•📈📊🔮📋]',
        '', summary
    )
    # Remove ALL-CAPS section headers e.g. "TREND ANALYSIS for Monthly Income:"
    text = re.sub(r'\b[A-Z][A-Z\s]{3,}:', '', text)

    lines = []
    for line in text.splitlines():
        line = line.strip().lstrip('•').lstrip('-').strip()
        # Skip visualization label lines
        if re.match(r'visualization[:\s]', line, re.IGNORECASE):
            continue
        # Skip grouped-by label lines
        if re.match(r'grouped by[:\s]', line, re.IGNORECASE):
            continue
        if line:
            lines.append(line)

    return lines


# ─────────────────────────────────────────────────────────────────────────────
# MAIN NL RESPONSE GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

def generate_nl_response(system_result: dict, entities: dict,
                          seed: Optional[int] = None) -> str:
    """
    Generate a clean natural language response from raw ML system output.

    Args:
        system_result : dict returned by IntelligentQuerySystem.process_query()
        entities      : dict returned by nlp_entity_extractor.extract_all_entities()
        seed          : optional random seed for deterministic opener selection

    Returns:
        Human-readable string — ready for display or TTS.
    """
    intent       = system_result.get("intent", "Summarise")
    summary      = system_result.get("summary", "")
    visualization= system_result.get("visualization", "chart")

    metric_label = entities["metric"]["label"] or "the data"
    time_label   = entities["time"]["label"]
    time_context = entities["time"]["context"]
    region_label = entities["region"]["label"]

    # ── Opener ──────────────────────────────────────────────────────────────
    if seed is not None:
        random.seed(seed)
    opener_list = OPENERS.get(intent, [DEFAULT_OPENER])
    opener = random.choice(opener_list).format(
        metric=metric_label,
        time=time_label or ""
    ).strip()

    # ── Context sentences ────────────────────────────────────────────────────
    context_parts = []
    if time_context:
        context_parts.append(f"This analysis covers {time_context}.")
    if region_label:
        context_parts.append(f"The focus is on customers in {region_label}.")
    context_str = " ".join(context_parts)

    # ── Data body ────────────────────────────────────────────────────────────
    lines     = _clean_summary_lines(summary)
    sentences = [_line_to_sentence(l) for l in lines[:6]]  # max 6 data points
    data_body = " ".join(s for s in sentences if s.strip())

    # ── Chart mention ────────────────────────────────────────────────────────
    chart_mention = f"I have also generated a {visualization} to help visualise this."

    # ── Assemble ─────────────────────────────────────────────────────────────
    parts = [opener]
    if context_str:
        parts.append(context_str)
    if data_body:
        parts.append(data_body)
    parts.append(chart_mention)

    response = " ".join(parts)
    response = re.sub(r"  +", " ", response).strip()
    return response


# ─────────────────────────────────────────────────────────────────────────────
# FOLLOW-UP SUGGESTION GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

FOLLOW_UPS = {
    "Trend": [
        "Would you like to compare this trend across genders?",
        "Shall I predict where this metric is headed next year?",
        "Would you like a full summary of all key metrics?",
    ],
    "Predict": [
        "Would you like to see the historical trend behind this prediction?",
        "Shall I compare this prediction across different city tiers?",
        "Would you like a broader summary of the dataset?",
    ],
    "Compare": [
        "Would you like to see the trend for one of these groups over time?",
        "Shall I predict future values for the leading group?",
        "Would you like a broader summary of the dataset?",
    ],
    "Summarise": [
        "Would you like to dive deeper into any specific metric?",
        "Shall I show a trend for one of these attributes?",
        "Would you like to compare any two groups in detail?",
    ],
}


def get_follow_up(intent: str, turn_count: int = 0) -> Optional[str]:
    """
    Return a context-aware follow-up suggestion based on intent.

    Args:
        intent:      detected intent string
        turn_count:  number of turns so far (used to vary suggestion)

    Returns:
        Follow-up question string or None
    """
    suggestions = FOLLOW_UPS.get(intent, [])
    if not suggestions:
        return None
    return suggestions[turn_count % len(suggestions)]


# ─────────────────────────────────────────────────────────────────────────────
# SELF TEST
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":

    # Simulate what IntelligentQuerySystem.process_query() returns
    mock_results = [
        {
            "intent":        "Trend",
            "visualization": "Line Chart",
            "summary": (
                "📈 TREND ANALYSIS for Monthly Online Orders:\n"
                "   • Average: 22.63\n"
                "   • Median: 25.50\n"
                "   • Range: 0.00 to 49.00\n"
                "   • Standard Deviation: 14.40\n"
                "   • Trend Direction: Increasing (1.7% change)\n"
                "   • Visualization: Line Chart"
            ),
        },
        {
            "intent":        "Predict",
            "visualization": "Bar Chart",
            "summary": (
                "🔮 PREDICTION for Monthly Income:\n"
                "   • Current Average: 55000.00\n"
                "   • Standard Deviation: 12000.00\n"
                "   • Trend Slope: 150.0000 per period\n"
                "   • Predicted Value (3 periods): 55450.00\n"
                "   • Expected Trend: Upward\n"
                "   • Visualization: Bar Chart"
            ),
        },
        {
            "intent":        "Compare",
            "visualization": "Bar Chart",
            "summary": (
                "📊 COMPARISON ANALYSIS: Discount Sensitivity, Gender\n"
                "   Grouped by: Gender\n"
                "   • Male: Mean=5.20, Std=2.10, Count=500\n"
                "   • Female: Mean=6.30, Std=1.90, Count=480\n"
                "   • Other: Mean=5.80, Std=2.00, Count=40\n"
                "   📌 Key Finding: Female has the highest average (6.30)\n"
                "   Visualization: Bar Chart"
            ),
        },
        {
            "intent":        "Summarise",
            "visualization": "Pie Chart",
            "summary": (
                "📋 SUMMARY OF CUSTOMER DATA\n"
                "   • Total Records: 2,353\n"
                "   • Numeric Attributes: 22\n"
                "   • Categorical Attributes: 3\n"
                "   Key Statistics:\n"
                "   • Monthly Income: Avg = 54882.50\n"
                "   • Monthly Online Orders: Avg = 22.63\n"
                "   Visualization: Pie Chart"
            ),
        },
    ]

    mock_entities = [
        {"time": {"label": "this month", "context": "this month", "period": "this_month", "n": None},
         "region": {"city_tier": None, "label": None},
         "metric": {"column": "monthly_online_orders", "label": "Monthly Online Orders"}},

        {"time": {"label": "next year", "context": "looking ahead to next year", "period": "next_year", "n": None},
         "region": {"city_tier": "Tier 1", "label": "Tier 1 (Metro) cities"},
         "metric": {"column": "monthly_income", "label": "Monthly Income"}},

        {"time": {"label": None, "context": None, "period": None, "n": None},
         "region": {"city_tier": None, "label": None},
         "metric": {"column": "discount_sensitivity", "label": "Discount Sensitivity"}},

        {"time": {"label": None, "context": None, "period": None, "n": None},
         "region": {"city_tier": None, "label": None},
         "metric": {"column": None, "label": None}},
    ]

    print("=" * 65)
    print("NLP RESPONSE GENERATOR — SELF TEST")
    print("=" * 65)

    for i, (res, ent) in enumerate(zip(mock_results, mock_entities), 1):
        nl = generate_nl_response(res, ent, seed=i)
        fu = get_follow_up(res["intent"], turn_count=i)
        print(f"\n[{i}] Intent: {res['intent']}")
        print(f"    NL Response:\n    {nl}")
        print(f"    Follow-up: {fu}")
