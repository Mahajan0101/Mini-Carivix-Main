"""
Interactive Query Interface for the Intelligent Query Processing System

Allows users to enter queries in terminal and receive:
- Visualization image
- Summary text
- JSON output file
"""

import os
import sys
import json
import base64
import re
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from train_intelligent_system import IntelligentQuerySystem, train_and_save_system


def setup_system():

    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(base_dir)

    data_path = os.path.join(project_dir, "data", "cleaned_data.csv")
    model_path = os.path.join(project_dir, "models", "intelligent_query_system.pkl")

    print("=" * 70)
    print("INTELLIGENT QUERY PROCESSING SYSTEM")
    print("=" * 70)

    print(f"\nData path: {data_path}")
    print(f"Model path: {model_path}")

    if os.path.exists(model_path):
        print("\nLoading existing trained system...")

        try:
            system = IntelligentQuerySystem.load(model_path, data_path)
            print("System loaded successfully!")
            return system
        except Exception as e:
            print("Error loading system:", e)
            print("Retraining system...")

    print("\nTraining new system...")
    system = train_and_save_system(data_path, model_path)

    return system


def create_safe_filename(query):

    safe_query = re.sub(r'[^\w\s-]', '', query)
    safe_query = re.sub(r'[-\s]+', '_', safe_query).strip('_')

    if len(safe_query) > 50:
        safe_query = safe_query[:50]

    return safe_query


def get_confidence_display(confidence, intent):

    if isinstance(confidence, dict):
        return confidence.get(intent, 0.0)

    return confidence


def display_summary(result):

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(result['summary'])
    print("=" * 70)


def save_visualization(result, output_dir, query):

    if result['image_base64']:

        safe_filename = create_safe_filename(query)

        img_path = os.path.join(
            output_dir,
            f"{safe_filename}_visualization.png"
        )

        try:
            image_data = base64.b64decode(result['image_base64'])

            with open(img_path, 'wb') as f:
                f.write(image_data)

            return img_path

        except Exception as e:
            print("Error saving visualization:", e)

    return None


def save_json_output(result, output_dir, query):

    safe_filename = create_safe_filename(query)

    json_path = os.path.join(
        output_dir,
        f"{safe_filename}_result.json"
    )

    try:
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(
                result['json_output'],
                f,
                indent=2,
                ensure_ascii=False
            )

        return json_path

    except Exception as e:
        print("Error saving JSON:", e)

    return None


def save_summary_file(result, output_dir, query):

    safe_filename = create_safe_filename(query)

    summary_path = os.path.join(
        output_dir,
        f"{safe_filename}_summary.txt"
    )

    confidence_display = get_confidence_display(
        result['intent_confidence'],
        result['intent']
    )

    try:
        with open(summary_path, 'w', encoding='utf-8') as f:

            f.write(f"Query: {result['query']}\n")
            f.write(f"Intent: {result['intent']}\n")
            f.write(f"Confidence: {confidence_display}\n")
            f.write(f"Visualization: {result['visualization']}\n")

            f.write(
                f"Extracted Entities: "
                f"{', '.join(result['entities']['columns'])}\n"
            )

            f.write("\n" + "=" * 60 + "\n")
            f.write("SUMMARY\n")
            f.write("=" * 60 + "\n")

            f.write(result['summary'])

        return summary_path

    except Exception as e:
        print("Error saving summary:", e)

    return None


def process_single_query(system, query, output_dir):

    print("\nProcessing:", query)
    print("-" * 50)

    result = system.process_query(
        query,
        generate_visualization=True,
        save_outputs=True,
        output_dir=output_dir
    )

    confidence_display = get_confidence_display(
        result['intent_confidence'],
        result['intent']
    )

    print(
        f"\nIntent: {result['intent']} "
        f"(Confidence: {confidence_display:.2f})"
    )

    print("Visualization:", result['visualization'])

    if result['entities']['columns']:
        print("Columns:", ", ".join(result['entities']['columns']))

    display_summary(result)

    print("\nOUTPUT FILES:")

    viz = save_visualization(result, output_dir, query)

    if viz:
        print("Visualization:", viz)

    js = save_json_output(result, output_dir, query)

    if js:
        print("JSON Output:", js)

    sm = save_summary_file(result, output_dir, query)

    if sm:
        print("Summary:", sm)

    print("-" * 50)


def process_query_interactive(system, output_dir):

    print("\nINTERACTIVE MODE")
    print("Type 'quit' to exit")

    while True:

        query = input("\nEnter query: ").strip()

        if query.lower() in ["quit", "exit", "q"]:
            break

        if not query:
            continue

        process_single_query(system, query, output_dir)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-q",
        "--query",
        type=str,
        help="Single query"
    )

    parser.add_argument(
        "-f",
        "--file",
        type=str,
        help="File containing queries"
    )

    args = parser.parse_args()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(base_dir)

    output_dir = os.path.join(project_dir, "outputs")

    os.makedirs(output_dir, exist_ok=True)

    print("Output directory:", output_dir)

    system = setup_system()

    if args.query:

        process_single_query(system, args.query, output_dir)

    elif args.file:

        with open(args.file) as f:

            queries = [
                line.strip()
                for line in f
                if line.strip()
            ]

        for q in queries:
            process_single_query(system, q, output_dir)

    else:

        process_query_interactive(system, output_dir)


if __name__ == "__main__":
    main()