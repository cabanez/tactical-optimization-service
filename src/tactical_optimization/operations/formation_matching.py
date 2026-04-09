"""
Formation matching operations for tactical optimization tool.
"""

from typing import Dict, Any

from tactical_optimization.data.formations import formations as default_formations
from tactical_optimization.data.players_tr import players as default_players


class FormationOperations:

    """Formation Operations:
    1. Get Best Formations for Availability: Select optimal formation assuming all squad players are available, scoring based on primary and secondary position matches.
    The algorithm scores each candidate formation as follows:
        - +3 points for each player assigned to their primary position without a secondary
        - +2 points for each player assigned to their primary position
        - +1 point for each player assigned to their secondary position
        - Formation is invalid if any required position cannot be filled
    """

    @staticmethod
    def get_best_formations_for_availability(parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Select optimal formation assuming all squad players are available.

        Args:
            parameters: Dictionary containing team and parameters

        Returns:
            Dictionary containing recommended formation and reasoning
        """

        print("Analyzing parameters for optimal formation selection...")

        # Normalize players: support dict keyed by name or list of player dicts
        players_source = parameters.get("players") or parameters.get("squad") or default_players
        players_list = []

        if isinstance(players_source, dict):
            for name, info in players_source.items():
                primary = info.get("positions", {}).get("primary")
                secondary = info.get("positions", {}).get("secondary")
                available = info.get("available", False)  # Default to False if not specified
                if primary and available:
                    players_list.append({"name": name, "primary": primary, "secondary": secondary})
        elif isinstance(players_source, list):
            for item in players_source:
                if isinstance(item, dict):
                    p_name = item.get("name")
                    primary = item.get("primary") or (item.get("positions", {}).get("primary") if item.get("positions") else None)
                    secondary = item.get("secondary") or (item.get("positions", {}).get("secondary") if item.get("positions") else None)
                    available = item.get("available", False)  # Default to False
                    if primary and available:
                        players_list.append({"name": p_name, "primary": primary, "secondary": secondary})
        # else: players_list remains empty

        formations_source = parameters.get("formations") or default_formations

        def score_formation(formation_map: Dict[str, int]):
            # Inline required_slots logic
            slots = []
            for pos, count in formation_map.items():
                slots.extend([pos] * int(count))

            available = players_list.copy()
            total_score = 0
            assignment = []

            for position in slots:
                candidates = []
                for player in available:
                    if player.get("primary") == position:
                        if not player.get("secondary") or player.get("secondary") == "":
                            candidates.append((3, player))
                        else:
                            candidates.append((2, player))
                    elif player.get("secondary") == position:
                        candidates.append((1, player))

                if not candidates:
                    return False, 0, {}

                candidates.sort(key=lambda item: (item[0], item[1].get("name")), reverse=True)
                best_score, best_player = candidates[0]
                total_score += best_score
                assignment.append({"position": position, "player": best_player["name"], "score": best_score})
                available = [p for p in available if p["name"] != best_player["name"]]

            return True, total_score, assignment

        # Collect all valid formations
        valid_formations = []

        for formation_name, formation_map in formations_source.items():
            valid, formation_score, assignment = score_formation(formation_map)
            if not valid:
                continue

            slots_count = sum(int(v) for v in formation_map.values())
            max_for_formation = slots_count * 3

            valid_formations.append({
                "formation": formation_name,
                "score": formation_score,
                "max_score": max_for_formation,
                "confidence": round(formation_score / max_for_formation, 2) if max_for_formation > 0 else 0.0,
            })

        # Sort by score descending
        valid_formations.sort(key=lambda x: x["score"], reverse=True)

        # Take top 3
        top_3 = valid_formations[:3]

        if not top_3:
            return {
                "recommended_formations": [],
                "reasoning": "No valid formation could be filled with the available players.",
            }

        # Generate reasoning
        reasoning = (
            "Top formations ranked by assignment score (primary=2 or 3, secondary=1). "
            "Best possible score per formation is based on all players in primary roles."
        )

        return {
            "recommended_formations": top_3,
            "reasoning": reasoning,
            "count": len(top_3)
        }
