from typing import Dict, Any
from collections import Counter

from tactical_optimization.data.formations import formations as default_formations
from tactical_optimization.data.players import players as default_players


class FormationOperations:
    @staticmethod
    def get_formation_for_full_availability(parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Select optimal formation assuming all squad players are available.

        The algorithm scores each candidate formation as follows:
        - +2 points for each player assigned to their primary position
        - +1 point for each player assigned to their secondary position
        - Formation is invalid if any required position cannot be filled

        Args:
            parameters: Dictionary containing team and parameters

        Returns:
            Dictionary containing recommended formation and reasoning
        """
        print("Analyzing parameters for optimal formation selection...")

        # Normalize players: support dict keyed by name or list of player dicts
        players_source = parameters.get("players") or parameters.get("squad") or default_players
        if isinstance(players_source, dict):
            players_list = []
            for name, info in players_source.items():
                primary = info.get("positions", {}).get("primary")
                secondary = info.get("positions", {}).get("secondary")
                if primary:
                    players_list.append({"name": name, "primary": primary, "secondary": secondary})
        elif isinstance(players_source, list):
            players_list = []
            for item in players_source:
                if isinstance(item, dict):
                    players_list.append({
                        "name": item.get("name"),
                        "primary": item.get("primary") or (item.get("positions", {}).get("primary") if item.get("positions") else None),
                        "secondary": item.get("secondary") or (item.get("positions", {}).get("secondary") if item.get("positions") else None),
                    })
        else:
            players_list = []

        formations_source = parameters.get("formations") or default_formations

        def required_slots(formation_map: Dict[str, int]):
            slots = []
            for pos, count in formation_map.items():
                slots.extend([pos] * int(count))
            return slots

        def score_formation(formation_map: Dict[str, int]):
            slots = required_slots(formation_map)
            available = players_list.copy()
            assignment = []
            total_score = 0

            for position in slots:
                candidates = []
                for player in available:
                    if player.get("primary") == position:
                        if player.get("secondary") is None or player.get("secondary") == "":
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

        best = {
            "formation": None,
            "score": -1,
            "max_score": 0,
            "assignment": [],
            "is_valid": False,
        }

        for formation_name, formation_map in formations_source.items():
            valid, formation_score, assignment = score_formation(formation_map)
            if not valid:
                continue

            slots_count = sum(int(v) for v in formation_map.values())
            max_for_formation = slots_count * 3

            if formation_score > best["score"]:
                best.update({
                    "formation": formation_name,
                    "score": formation_score,
                    "max_score": max_for_formation,
                    "assignment": assignment,
                    "is_valid": True,
                })

        if not best["is_valid"]:
            return {
                "recommended_formation": None,
                "confidence": 0.0,
                "reasoning": "No valid formation could be filled with the available players.",
            }

        confidence = round(best["score"] / best["max_score"], 2) if best["max_score"] > 0 else 0.0
        reasoning = (
            f"Selected formation {best['formation']} with score {best['score']} (max {best['max_score']}). "
            f"Assigned players to positions with +3 for primary with no secondary, +2 for primary with secondary, and +1 for secondary only." 
        )

        return {
            "recommended_formation": best["formation"],
            "confidence": confidence,
            "reasoning": reasoning,
            "score": best["score"],
            "assignment": best["assignment"],
        }

    @staticmethod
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