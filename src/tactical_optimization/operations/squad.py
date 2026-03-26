from typing import Dict, Any
from collections import Counter

class SquadOperations:

    @staticmethod
    def get_squad_depth_breakdown(squad: Dict[str, Dict[str, str]]) -> Dict[str, Any]:
        """Summarize squad depth by primary and secondary positions and foot preferences."""
        primary_counter = Counter()
        secondary_counter = Counter()
        foot_preference_counts = {"Right": 0, "Left": 0, "Both": 0}

        for player_name, player_info in squad.items():
            # Get position info
            primary = player_info.get("positions", {}).get("primary")
            secondary = player_info.get("positions", {}).get("secondary")
            
            # Get foot ratings
            left_rating = player_info.get("foot ratings", {}).get("left", 0)
            right_rating = player_info.get("foot ratings", {}).get("right", 0)

            if primary:
                primary_counter[primary] += 1
            if secondary:
                secondary_counter[secondary] += 1

            # Count foot preference
            if left_rating > right_rating:
                foot_preference_counts["Left"] += 1
            elif right_rating > left_rating:
                foot_preference_counts["Right"] += 1
            else:
                foot_preference_counts["Both"] += 1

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
            "foot_preference": foot_preference_counts,
        }
