"""
Squad operations for tactical optimization tool.
"""

from typing import Dict, Any, List
from collections import Counter
from pathlib import Path
from openpyxl.styles import PatternFill
from openpyxl import load_workbook

import pandas as pd
class SquadOperations:
    """
    Squad Operations:
    1. Get Squad Depth Breakdown: Summarize squad depth by primary and secondary positions and foot preferences.
    2. Produce Squad Depth Spreadsheet: Export squad depth breakdown to an Excel spreadsheet with position columns populated only for primary and secondary positions.
    """

    @staticmethod
    def get_squad_depth_breakdown(squad: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize squad depth by primary and secondary positions and foot preferences."""
        primary_counter = Counter()
        secondary_counter = Counter()
        foot_preference_counts = {"Right": 0, "Left": 0, "Both": 0}

        for player_info in squad:
            # Get position info
            primary = player_info.get("primaryPosition")
            secondary = player_info.get("secondaryPosition")

            # Get foot ratings
            left_rating = player_info.get("leftRating")
            right_rating = player_info.get("rightRating")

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
        for player_data in data:
            # Start with basic attributes
            primary = player_data.get("primaryPosition")
            row = {
                "Players": player_data.get("name"),
                "Foot": "",
                "PrimaryPosition": primary,
            }

            # Initialize all position columns to blank
            for pos in position_columns:
                row[pos] = ""

            # Populate foot preference if available
            left_val = player_data.get("leftRating")
            right_val = player_data.get("rightRating")
            if left_val > 75 and right_val > 75:
                row["Foot"] = "Both"
            elif left_val == 100:
                row["Foot"] = "Left"
            else:
                row["Foot"] = "Right"

            # Populate position columns from 'positions' dict
            secondary = player_data.get("secondaryPosition")

            if primary in position_columns:
                row[primary] = primary  # or use "Primary" if you prefer labels
            if secondary in position_columns:
                row[secondary] = secondary  # or use "Secondary" if you prefer labels

            rows.append(row)

        # Sort rows so GK is at the top and ST is at the bottom
        position_priority = {
            "GK": 0,
            "DC": 1,
            "DR": 2,
            "DL": 3,
            "DM": 4,
            "WBR": 5,
            "WBL": 6,
            "MC": 7,
            "MR": 8,
            "ML": 9,
            "AMC": 10,
            "AML": 11,
            "AMR": 12,
            "ST": 13,
        }

        def sort_key(row):
            return (position_priority.get(row.get("PrimaryPosition"), len(position_columns)), row.get("Players") or "")

        rows.sort(key=sort_key)

        # Create DataFrame
        df = pd.DataFrame(rows)

        # Set column order: Players, Foot, then all positions
        column_order = ["Players", "Foot"] + position_columns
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

        # Apply formatting using openpyxl
        workbook = load_workbook(file_path)
        sheet = workbook.active

        # Define fills
        green_fill = PatternFill(start_color="00FF00", end_color="00FF00", fill_type="solid")  # Green
        yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")  # Yellow

        # Map column names to column indices
        col_idx_map = {cell.value: cell.column for cell in sheet[1]}

        # Build a lookup by player name so we can style the correct row values.
        players_by_name = {player_data.get("name"): player_data for player_data in data}

        # Iterate through rows (starting from row 2)
        for row in sheet.iter_rows(min_row=2, max_row=sheet.max_row):
            player_name = row[0].value
            if not player_name:
                continue

            player_data = players_by_name.get(player_name)
            if not player_data:
                continue

            primary = player_data.get("primaryPosition")
            secondary = player_data.get("secondaryPosition")

            # Apply formatting
            if primary in col_idx_map:
                col = col_idx_map[primary]
                sheet.cell(row=row[0].row, column=col).fill = green_fill

            if secondary in col_idx_map:
                col = col_idx_map[secondary]
                sheet.cell(row=row[0].row, column=col).fill = yellow_fill

        # Save the styled workbook
        workbook.save(file_path)
        print(f"Spreadsheet saved as {file_path}")
