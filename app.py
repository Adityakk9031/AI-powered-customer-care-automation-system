"""
Beastlife AI Customer Support - Main Entry Point
Run this to classify the dataset and generate results.
"""

import sys
import os

# Ensure we're running from the project directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from classify import classify_dataset


def main():
    print()
    print("╔══════════════════════════════════════════════════╗")
    print("║   🦁 BEASTLIFE AI Customer Support System       ║")
    print("║   Powered by Gemini 2.5 Flash                   ║")
    print("╚══════════════════════════════════════════════════╝")
    print()

    input_file = "dataset.csv"
    output_file = "classified_queries.csv"

    if not os.path.exists(input_file):
        print(f"❌ Dataset file not found: {input_file}")
        print("   Please ensure dataset.csv is in the project root.")
        sys.exit(1)

    # Run classification
    df = classify_dataset(input_file, output_file)

    print()
    print("✅ Classification complete!")
    print()
    print("📊 To launch the dashboard, run:")
    print("   streamlit run dashboard.py")
    print()


if __name__ == "__main__":
    main()
