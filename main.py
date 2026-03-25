"""
Tactical Optimization Tool - Main Entry Point

An LLM-powered system for tactical formation optimization with three modes:
1. Formation Selection: Choose optimal formation assuming full squad availability
2. Formation Modification: Adapt formation for actually available players
3. Squad Depth Breakdown: Summarize squad depth by primary and secondary positions
"""

import sys
import os
import argparse
from collections import Counter
from typing import Dict, Any

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from tactical_optimization.data.players import players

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

def get_formation_for_full_availability(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Select optimal tactical formation assuming all squad players are available.
    
    Args:
        parameters: Dictionary containing team and tactical parameters
        
    Returns:
        Dictionary containing recommended formation and reasoning
    """
    # Placeholder for LLM integration
    print("Analyzing tactical parameters for optimal formation selection...")
    
    recommendation = {
        "recommended_formation": "4-2-3-1",
        "confidence": 0.85,
        "reasoning": "Balanced formation with defensive stability and attacking options"
    }
    
    return recommendation

def get_squad_depth_breakdown(squad: Dict[str, Dict[str, str]]) -> Dict[str, Any]:
    """Summarize squad depth by primary and secondary positions."""
    primary_counter = Counter()
    secondary_counter = Counter()

    for player_info in squad.values():
        primary = player_info.get("primary")
        secondary = player_info.get("secondary")

        if primary:
            primary_counter[primary] += 1
        if secondary:
            secondary_counter[secondary] += 1

    combined = {}
    for position in sorted(set(primary_counter) | set(secondary_counter)):
        primary_count = primary_counter.get(position, 0)
        secondary_count = secondary_counter.get(position, 0)
        combined[position] = {
            "primary": primary_count,
            "secondary": secondary_count,
            "total": primary_count + secondary_count,
        }

    return {
        "total_players": len(squad),
        "primary_depth": dict(primary_counter),
        "secondary_depth": dict(secondary_counter),
        "combined_depth": combined,
    }

def get_formation_for_partial_availability(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a modified formation for a given set of actually available players.
    
    Args:
        parameters: Dictionary containing available players and tactical constraints
        
    Returns:
        Dictionary containing adapted formation and reasoning
    """
    # Placeholder for LLM integration
    print("Adapting formation for available players...")
    
    recommendation = {
        "adapted_formation": "4-1-4-1",
        "confidence": 0.78,
        "reasoning": "Modified formation to accommodate player availability while maintaining tactical balance"
    }
    
    return recommendation

def main() -> int:
    """Main entry point for the application."""
    try:
        args = parse_arguments()
        
        if args.verbose:
            print(f"[INFO] Starting Tactical Optimization Tool (mode: {args.mode})")
        
        # Route to appropriate operation
        if args.mode == "full":
            result = get_formation_for_full_availability({})
            operation_title = "OPTIMAL FORMATION SELECTION"
            formation_key = "recommended_formation"
            print_summary = True
        elif args.mode == "partial":
            result = get_formation_for_partial_availability({})
            operation_title = "FORMATION MODIFICATION"
            formation_key = "adapted_formation"
            print_summary = True
        else:  # mode == "depth"
            result = get_squad_depth_breakdown(players)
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

        print("=" * 50 + "\n")
        
        return 0
        
    except Exception as e:
        print(f"[ERROR] An error occurred: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
