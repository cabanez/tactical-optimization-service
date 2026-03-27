"""
Tactical Optimization Tool - Main Entry Point

An LLM-powered system for tactical formation optimization with three modes:
1. Formation Selection: Choose optimal formation assuming full squad availability
2. Formation Modification: Adapt formation for actually available players
3. Squad Depth Breakdown: Summarize squad depth by primary and secondary positions
"""

import argparse
import os
import sys

# Add 'src' directory to Python path to enable imports
src_path = os.path.join(os.path.dirname(__file__), 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Import local modules
from tactical_optimization.data.players import players
from tactical_optimization.operations.formation_matching import FormationOperations
from tactical_optimization.operations.squad import SquadOperations   

def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Tactical Formation Optimizer"
    )
    parser.add_argument(
        "--mode",
        choices=["full", "partial", "depth"],
        default="depth",
        help="Operation mode: 'full' for optimal formation from full squad, 'partial' for formation adaptation to available players, 'depth' for squad depth summary (default: depth)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    return parser.parse_args()

def main() -> int:
    """Main entry point for the application."""
    try:
        args = parse_arguments()
        
        if args.verbose:
            print(f"[INFO] Starting Tactical Optimization Tool (mode: {args.mode})")
        
        # Route to appropriate operation
        if args.mode == "full":
            result = FormationOperations.get_formation_for_full_availability({})
            operation_title = "OPTIMAL FORMATION SELECTION"
            formation_key = "recommended_formation"
            print_summary = True
        elif args.mode == "partial":
            result = FormationOperations.get_formation_for_partial_availability({})
            operation_title = "FORMATION MODIFICATION"
            formation_key = "adapted_formation"
            print_summary = True
        else:  # mode == "depth"
            result = SquadOperations.get_squad_depth_breakdown(players)
            operation_title = "SQUAD DEPTH BREAKDOWN"
            print_summary = False

        # Display results
        print("\n" + "=" * 50)
        print(operation_title)
        print("=" * 50)

        if print_summary:
            print(f"Formation: {result[formation_key]}")
            print(f"Confidence: {result['confidence']:.0%}")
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
