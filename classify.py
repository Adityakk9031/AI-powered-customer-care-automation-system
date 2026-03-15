"""
Beastlife AI Customer Support - Query Classification Engine
Uses Google Gemini 2.5 Flash to categorize customer queries.
"""

import os
import json
import time
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

# ── Valid categories ──────────────────────────────────────────────────────────
CATEGORIES = [
    "order_status",
    "delivery_delay",
    "refund_request",
    "product_issue",
    "subscription_issue",
    "payment_failure",
    "general_question",
    "other",
]

CATEGORY_DESCRIPTIONS = {
    "order_status": "Questions about where an order is, tracking, delivery ETA",
    "delivery_delay": "Complaints about late or delayed deliveries",
    "refund_request": "Requests for refunds, returns, exchanges",
    "product_issue": "Complaints about product quality, defects, wrong items",
    "subscription_issue": "Questions about subscriptions, memberships, cancellations",
    "payment_failure": "Payment errors, double charges, failed transactions",
    "general_question": "General product info, availability, recommendations",
    "other": "Anything that doesn't fit above categories",
}


def _build_prompt(messages: list[str]) -> str:
    """Build a batch classification prompt for Gemini."""
    cat_list = "\n".join(
        f"  - {cat}: {desc}" for cat, desc in CATEGORY_DESCRIPTIONS.items()
    )
    msg_list = "\n".join(
        f"  {i+1}. \"{msg}\"" for i, msg in enumerate(messages)
    )

    return f"""You are a customer support classifier for Beastlife, a fitness and lifestyle brand.

Classify each customer message below into EXACTLY ONE of these categories:
{cat_list}

Customer messages:
{msg_list}

Respond with ONLY a JSON array of objects, one per message, in order.
Each object must have:
  - "index": the message number (1-based)
  - "category": one of the category names above (exact string)
  - "confidence": a float between 0.0 and 1.0

Example response format:
[
  {{"index": 1, "category": "order_status", "confidence": 0.95}},
  {{"index": 2, "category": "refund_request", "confidence": 0.88}}
]

Return ONLY the JSON array. No extra text.
"""


def _validate_dataframe(df: pd.DataFrame, input_path: str):
    """Validate input DataFrame schema and raise helpful errors."""
    required_columns = ["message", "timestamp"]
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(
            f"Input CSV '{input_path}' is missing required column(s): {', '.join(missing)}. "
            "Expected columns include at least: 'message', 'timestamp'."
        )

    if df["message"].isnull().any():
        raise ValueError("Input CSV contains empty 'message' values. Please clean your data.")


def _extract_json_array(text: str) -> str | None:
    """Attempt to find a JSON array in a block of text."""
    start = text.find("[")
    end = text.rfind("]")
    if start == -1 or end == -1 or end <= start:
        return None
    return text[start : end + 1]


def _parse_gemini_response(text: str) -> list[dict] | None:
    """Parse Gemini response text into a list of classification dicts.

    Handles cases where Gemini wraps JSON in markdown fences or provides extra text.
    Returns None if parsing/validation fails.
    """

    # Strip common wrappers (markdown code fences)
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text
        if text.endswith("```"):
            text = text[: text.rfind("```")]
        text = text.strip()

    # Try direct JSON parse first
    try:
        parsed = json.loads(text)
    except Exception:
        snippet = _extract_json_array(text)
        if not snippet:
            return None
        try:
            parsed = json.loads(snippet)
        except Exception:
            return None

    # Validate structure
    if not isinstance(parsed, list):
        return None

    validated = []
    for item in parsed:
        if not isinstance(item, dict):
            return None
        if {"index", "category", "confidence"} - set(item.keys()):
            return None
        try:
            idx = int(item["index"])
            cat = str(item["category"])
            conf = float(item["confidence"])
        except Exception:
            return None
        if conf < 0 or conf > 1:
            return None

        validated.append({"index": idx, "category": cat, "confidence": conf})

    return validated


def _mock_classify(messages: list[str]) -> list[dict]:
    """Fallback mock classification using keyword matching (no API needed)."""
    keyword_map = {
        "order_status": ["where is my order", "order status", "track", "tracking", "when will", "order #", "delivered", "received"],
        "delivery_delay": ["delay", "late", "waiting", "delayed", "pushed back", "haven't received", "still shows", "in transit", "2 weeks"],
        "refund_request": ["refund", "return", "exchange", "money back", "cancel"],
        "product_issue": ["broken", "defective", "ripped", "leaks", "poor quality", "faded", "damaged", "wrong color", "doesn't match", "clumps", "smell", "chemical"],
        "subscription_issue": ["subscription", "unsubscribe", "membership", "auto-renewal", "pause", "upgrade", "newsletter", "monthly", "quarterly"],
        "payment_failure": ["payment failed", "charged twice", "declined", "deducted", "debited", "unpaid", "charged for"],
        "general_question": ["recommend", "ingredients", "difference", "stock", "ship internationally", "discount code", "certified", "how do i apply", "gst invoice"],
    }

    results = []
    for i, msg in enumerate(messages):
        msg_lower = msg.lower()
        matched_cat = "other"
        matched_conf = 0.7

        for cat, keywords in keyword_map.items():
            for kw in keywords:
                if kw in msg_lower:
                    matched_cat = cat
                    matched_conf = 0.85
                    break
            if matched_cat != "other":
                break

        results.append({
            "index": i + 1,
            "category": matched_cat,
            "confidence": matched_conf,
        })

    return results


def classify_with_gemini(messages: list[str], batch_size: int = 10) -> list[dict]:
    """Classify messages using Gemini 2.5 Flash API."""
    import google.generativeai as genai

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_key_here":
        print("⚠️  No valid GEMINI_API_KEY found. Using mock classification.")
        return _mock_classify(messages)

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

    all_results = []

    # Process in batches
    for start in range(0, len(messages), batch_size):
        batch = messages[start : start + batch_size]
        prompt = _build_prompt(batch)

        try:
            response = model.generate_content(prompt)
            text = response.text.strip()

            batch_results = _parse_gemini_response(text)
            if batch_results is None:
                raise ValueError("Unable to parse Gemini response as JSON array.")

            # Normalize categories and re-index to global positions
            for r in batch_results:
                if r["category"] not in CATEGORIES:
                    r["category"] = "other"
                r["index"] = r["index"] + start
            all_results.extend(batch_results)

        except Exception as e:
            print(f"⚠️  Gemini API error on batch starting at {start}: {e}")
            print("   Falling back to mock classification for this batch.")
            mock = _mock_classify(batch)
            for r in mock:
                r["index"] = r["index"] + start
            all_results.extend(mock)

        # Rate limiting
        if start + batch_size < len(messages):
            time.sleep(1)

    return all_results


def classify_dataset(input_path: str = "dataset.csv", output_path: str = "classified_queries.csv") -> pd.DataFrame:
    """
    Main function: read dataset, classify all queries, save results.
    Returns the classified DataFrame.
    """
    print("📂 Loading dataset...")
    df = pd.read_csv(input_path)

    try:
        _validate_dataframe(df, input_path)
    except Exception as e:
        print(f"❌ Dataset validation error: {e}")
        raise

    print(f"   Found {len(df)} queries.\n")

    messages = df["message"].tolist()

    print("🤖 Classifying queries with Gemini AI...")
    results = classify_with_gemini(messages)
    print(f"   Classified {len(results)} queries.\n")

    # Map results back to DataFrame
    cat_map = {r["index"]: r["category"] for r in results}
    conf_map = {r["index"]: r["confidence"] for r in results}

    df["category"] = [cat_map.get(i + 1, "other") for i in range(len(df))]
    df["confidence"] = [conf_map.get(i + 1, 0.0) for i in range(len(df))]

    # Save
    df.to_csv(output_path, index=False)
    print(f"💾 Saved classified results to {output_path}\n")

    # Summary
    print("📊 Classification Summary:")
    print("=" * 45)
    summary = df["category"].value_counts()
    total = len(df)
    for cat, count in summary.items():
        pct = (count / total) * 100
        print(f"   {cat:<22} {count:>3} ({pct:5.1f}%)")
    print("=" * 45)
    print(f"   {'TOTAL':<22} {total:>3}\n")

    return df


if __name__ == "__main__":
    classify_dataset()
