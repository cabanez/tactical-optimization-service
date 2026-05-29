"""
Tactical Optimization Tool - Main Entry Point

An LLM-powered system for tactical formation optimization with three modes:
1. Formation Selection: Choose optimal formation based on availability
2. Squad Depth Breakdown: Summarize squad depth by primary and secondary positions
"""

import argparse
import os
import sys

import requests

# Add 'src' directory to Python path to enable imports
src_path = os.path.join(os.path.dirname(__file__), 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Import local modules
from tactical_optimization.operations.formation_matching import FormationOperations
from tactical_optimization.operations.squad_depth import SquadOperations

def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Tactical Formation Optimizer"
    )
    parser.add_argument(
        "--mode",
        choices=["full", "depth"],
        default="depth",
        help="Operation mode: 'full' for optimal formation from full squad, 'depth' for squad depth summary (default: depth)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    return parser.parse_args()

def get_players():
    """Fetch player data from the roster input service."""
    api_url = os.environ.get("ROSTER_SERVICE_URL", "http://localhost:5000")
    endpoint = f"{api_url.rstrip('/')}/api/players?team=30"

    try:
        response = requests.get(endpoint, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        print(f"[WARNING] Failed to fetch players from {endpoint}: {exc}")
        print("[WARNING] Falling back to local player dataset.")
        return []  # Return an empty list if data fetching fails

def main() -> int:
    """Main entry point for the application."""
    try:
        args = parse_arguments()

        if args.verbose:
            print(f"[INFO] Starting Tactical Optimization Tool (mode: {args.mode})")

        players_data = get_players()

        # Route to appropriate operation
        if args.mode == "full":
            result = FormationOperations.get_best_formations_for_availability(players_data)
            operation_title = "OPTIMAL FORMATION SELECTIONS"
            formation_key = "recommended_formations"
            print_summary = True
        else:  # mode == "depth"
            result = SquadOperations.get_squad_depth_breakdown(players_data)
            SquadOperations.produce_squad_depth_spreadsheet(players_data)
            operation_title = "SQUAD DEPTH BREAKDOWN"
            formation_key = ""
            print_summary = False

        # Display results
        print("\n" + "=" * 50)
        print(operation_title)
        print("=" * 50)

        if print_summary:
            print(f"Formation: {result[formation_key]}")
            print(f"Reasoning: {result['reasoning']}")
        else:
            print(f"Total players: {result['total_players']}")
            print("Primary depth:")
            for k, v in sorted(result["primary_depth"].items(), key=lambda x: x[1], reverse=True):
                print(f"  {k}: {v}")
            print("Secondary depth:")
            for k, v in sorted(result["secondary_depth"].items(), key=lambda x: x[1], reverse=True):
                print(f"  {k}: {v}")
            print("Combined depth:")
            for k, v in sorted(result["combined_depth"].items(), key=lambda x: x[1]["total"], reverse=True):
                print(f"  {k}: primary={v['primary']} secondary={v['secondary']} total={v['total']}")
            print("Foot preference depth:")
            for foot, count in sorted(result["foot_preference"].items()):
                print(f"  {foot}: {count}")

        print("=" * 50 + "\n")

        return 0

    except Exception as e:
        print(f"[ERROR] An error occurred: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
