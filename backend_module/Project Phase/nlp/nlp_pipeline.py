"""
nlp_pipeline.py
===============
Orchestrates the full NLP pipeline:
  1. Extract Time / Region / Metric entities from the query
  2. Call the existing IntelligentQuerySystem (ML side — untouched)
  3. Convert the raw ML output into natural language via nlp_response_generator

This file does NOT modify any ML file.
It imports from the ML side as a read-only caller.

Place at: Project Phase 5/Project Phase/nlp/nlp_pipeline.py
"""

import os
import sys
from datetime import datetime
from typing import Optional

# ── Resolve paths so this module works from any directory ────────────────────
_NLP_DIR     = os.path.dirname(os.path.abspath(__file__))          # nlp/
_PROJECT_DIR = os.path.dirname(_NLP_DIR)                           # Project Phase/
_SRC_DIR     = os.path.join(_PROJECT_DIR, "src")

# Add src/ to path so ML modules are importable
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

# Import NLP modules (same folder)
from nlp_entity_extractor  import extract_all_entities
from nlp_response_generator import generate_nl_response, get_follow_up


# ─────────────────────────────────────────────────────────────────────────────
# CONVERSATION MANAGER
# Tracks multi-turn history — pure Python, no ML dependency
# ─────────────────────────────────────────────────────────────────────────────

class ConversationManager:
    """
    Tracks conversation history across multiple turns.
    Completely independent of ML code.
    """

    def __init__(self):
        self.history    = []
        self.turn_count = 0

    def add_turn(self, query: str, intent: str, entities: dict,
                 nl_response: str, has_chart: bool):
        self.turn_count += 1
        self.history.append({
            "turn":       self.turn_count,
            "timestamp":  datetime.now().isoformat(),
            "query":      query,
            "intent":     intent,
            "time":       entities["time"]["label"],
            "region":     entities["region"]["label"],
            "metric":     entities["metric"]["label"],
            "nl_response": nl_response,
            "has_chart":  has_chart,
        })

    def get_summary(self) -> str:
        if not self.history:
            return "No queries yet in this session."
        lines = [f"Session — {len(self.history)} turn(s):"]
        for t in self.history:
            lines.append(
                f"  Turn {t['turn']:2d} [{t['intent']:9s}]  {t['query'][:55]}"
            )
        return "\n".join(lines)

    def last_intent(self) -> Optional[str]:
        return self.history[-1]["intent"] if self.history else None

    def reset(self):
        self.history.clear()
        self.turn_count = 0


# ─────────────────────────────────────────────────────────────────────────────
# CORE PIPELINE FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def run_nlp_pipeline(query: str,
                     system,
                     conversation: Optional[ConversationManager] = None,
                     generate_visualization: bool = True) -> dict:
    """
    Full NLP pipeline — single entry point for the API and sample flow.

    Args:
        query:                  Raw user text query
        system:                 IntelligentQuerySystem instance (loaded externally)
        conversation:           Optional ConversationManager for multi-turn state
        generate_visualization: Whether to request a chart from the ML system

    Returns a dict with:
        query           : original query string
        intent          : detected intent (Trend / Predict / Compare / Summarise)
        intent_confidence: raw confidence from ML classifier
        entities        : { time, region, metric }  — from NLP extractor
        nl_response     : clean natural language answer string
        image_base64    : PNG chart as base64 string or None
        visualization   : chart type name (e.g. "Line Chart")
        follow_up       : suggested next question or None
        raw_summary     : original bullet summary from ML system
        timestamp       : ISO timestamp string
    """

    # ── Step 1: NLP entity extraction (pure NLP, no ML) ──────────────────────
    entities = extract_all_entities(query)

    # ── Step 2: Call ML system (read-only — zero modifications to ML files) ──
    system_result = system.process_query(
        query,
        generate_visualization=generate_visualization
    )

    # ── Step 3: Convert ML output to natural language (pure NLP) ─────────────
    turn_count = conversation.turn_count if conversation else 0
    nl_response = generate_nl_response(
        system_result=system_result,
        entities=entities,
        seed=turn_count
    )

    # ── Step 4: Follow-up suggestion ─────────────────────────────────────────
    intent    = system_result.get("intent", "Summarise")
    follow_up = get_follow_up(intent, turn_count=turn_count)

    # ── Step 5: Update conversation history ──────────────────────────────────
    has_chart = system_result.get("image_base64") is not None
    if conversation is not None:
        conversation.add_turn(
            query      = query,
            intent     = intent,
            entities   = entities,
            nl_response= nl_response,
            has_chart  = has_chart
        )

    return {
        "query":              query,
        "intent":             intent,
        "intent_confidence":  system_result.get("intent_confidence"),
        "entities":           entities,
        "nl_response":        nl_response,
        "image_base64":       system_result.get("image_base64"),
        "visualization":      system_result.get("visualization"),
        "follow_up":          follow_up,
        "raw_summary":        system_result.get("summary"),
        "timestamp":          datetime.now().isoformat(),
    }


# ─────────────────────────────────────────────────────────────────────────────
# SELF TEST — loads the ML system and runs 4 sample queries
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":

    MODEL_PATH = os.path.join(_PROJECT_DIR, "models", "intelligent_query_system.pkl")
    DATA_PATH  = os.path.join(_PROJECT_DIR, "data",   "cleaned_data.csv")

    print("=" * 65)
    print("NLP PIPELINE — SELF TEST")
    print("=" * 65)
    print(f"Loading system from: {MODEL_PATH}")

    from train_intelligent_system import IntelligentQuerySystem
    system = IntelligentQuerySystem.load(MODEL_PATH, DATA_PATH)
    conv   = ConversationManager()

    test_queries = [
        "Show the trend of monthly online orders this month",
        "Predict monthly income for next year in Tier 1 cities",
        "Compare discount sensitivity between genders",
        "Give me an overview of brand loyalty",
    ]

    for query in test_queries:
        result = run_nlp_pipeline(query, system, conv, generate_visualization=False)

        print(f"\n{'─'*65}")
        print(f"Query   : {query}")
        print(f"Intent  : {result['intent']}")
        print(f"Time    : {result['entities']['time']['label']}")
        print(f"Region  : {result['entities']['region']['label']}")
        print(f"Metric  : {result['entities']['metric']['label']}")
        print(f"\nResponse: {result['nl_response']}")
        print(f"Follow-up: {result['follow_up']}")

    print(f"\n{'='*65}")
    print(conv.get_summary())
    print("=" * 65)
