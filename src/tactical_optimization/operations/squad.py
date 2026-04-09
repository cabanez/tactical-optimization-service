"""
Squad operations for tactical optimization tool.
"""

from typing import Dict, Any
from collections import Counter
from pathlib import Path

import pandas as pd
class SquadOperations:
    """
    Squad Operations:
    1. Get Squad Depth Breakdown: Summarize squad depth by primary and secondary positions and foot preferences.
    2. Produce Squad Depth Spreadsheet: Export squad depth breakdown to an Excel spreadsheet with position columns populated only for primary and secondary positions.
    """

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
            if left_rating > 75 and right_rating > 75:
                foot_preference_counts["Both"] += 1
            elif left_rating == 100 and right_rating < 75:
                foot_preference_counts["Left"] += 1
            else:
                foot_preference_counts["Right"] += 1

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

    @staticmethod
    def produce_squad_depth_spreadsheet(data: dict, filename: str = "squad_depth.xlsx"):
        """
        Export a dictionary to an Excel spreadsheet with position columns populated
        only for primary and secondary positions.

        :param data: Dict where each key is a player name, and value is a dict with player data
            including 'primary' and 'secondary' position keys.
        :param filename: Output Excel file name.
        """

        if not data:
            raise ValueError("Data dictionary is empty.")

        # Define all possible position columns
        position_columns = ["GK", "DC", "DR", "DL", "DM", "WBR", "WBL", "MC", "MR", "ML", "AMC", "AML", "AMR", "ST"]

        rows = []
        for player_name, player_data in data.items():
            # Start with basic attributes
            row = {
                "Players": player_name,
                "Age": player_data.get("Age", ""),
                "Foot": ""
            }

            # Initialize all position columns to blank
            for pos in position_columns:
                row[pos] = ""

            # Populate foot preference if available
            foot_ratings = player_data.get("foot ratings", {})
            if isinstance(foot_ratings, dict):
                left_val = foot_ratings.get('left', 0)
                right_val = foot_ratings.get('right', 0)
                if left_val > 75 and right_val > 75:
                    row["Foot"] = "Both"
                elif left_val == 100:
                    row["Foot"] = "Left"
                else:
                    row["Foot"] = "Right"
            else:
                row["Foot"] = str(foot_ratings)

            # Populate position columns from 'positions' dict
            positions = player_data.get("positions", {})
            primary = positions.get("primary")
            secondary = positions.get("secondary")

            if primary in position_columns:
                row[primary] = primary  # or use "Primary" if you prefer labels
            if secondary in position_columns:
                row[secondary] = secondary  # or use "Secondary" if you prefer labels

            rows.append(row)

         # Create DataFrame
        df = pd.DataFrame(rows)

        # Set column order: Players, Age, Foot, then all positions
        column_order = ["Players", "Age", "Foot"] + position_columns
        df = df[column_order]

        # Export to Excel
        downloads_folder = Path.home() / "Downloads"
        # Raise an error if the Downloads folder does not exist or is not a diretory
        if not downloads_folder.exists():
            raise FileNotFoundError(f"Downloads folder does not exist: {downloads_folder}")
        if not downloads_folder.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {downloads_folder}")
        file_path = downloads_folder / filename

        df.to_excel(file_path, index=False)
        print(f"Spreadsheet saved as {file_path}")
