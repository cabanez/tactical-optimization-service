"""Flask application exposing endpoints for the tactical optimization tool."""
import os
import requests

from flask import Flask, request, jsonify

from tactical_optimization.operations.formation_matching import FormationOperations
from tactical_optimization.operations.squad_depth import SquadOperations

def create_app() -> Flask:
    app = Flask(__name__)

    @app.route('/api/formation')
    def formation():
        """API endpoint: /api/formation?team=<id>

        Fetches player roster from a roster input service and returns
        formation recommendations using `FormationOperations`.
        """
        team_id = request.args.get('team')
        if not team_id:
            return jsonify({"error": "missing required query parameter: team"}), 400

        roster_service = os.environ.get('ROSTER_SERVICE_URL', 'http://localhost:5000')
        players_endpoint = f"{roster_service.rstrip('/')}/api/players?team={team_id}"

        try:
            resp = requests.get(players_endpoint, timeout=10)
            resp.raise_for_status()
            players = resp.json()
        except Exception as exc:
            return jsonify({"error": f"failed to fetch players from roster service: {exc}"}), 502

        result = FormationOperations.get_best_formations_for_availability(players)
        return jsonify(result)

    @app.route('/api/squadDepthSummary')
    def squad_depth_summary():
        """API endpoint: /api/squadDepthSummary?team=<id>

        Fetches player roster from a roster input service and returns
        squad depth summary using `SquadOperations`.
        """
        team_id = request.args.get('team')
        if not team_id:
            return jsonify({"error": "missing required query parameter: team"}), 400

        roster_service = os.environ.get('ROSTER_SERVICE_URL', 'http://localhost:5000')
        players_endpoint = f"{roster_service.rstrip('/')}/api/players?team={team_id}"

        try:
            resp = requests.get(players_endpoint, timeout=10)
            resp.raise_for_status()
            players = resp.json()
        except Exception as exc:
            return jsonify({"error": f"failed to fetch players from roster service: {exc}"}), 502

        result = SquadOperations.get_squad_depth_summary(players)
        return jsonify(result)

    @app.route('/api/squadDepthReport')
    def squad_depth_report():
        """API endpoint: /api/squadDepthReport?team=<id>

        Fetches player roster from a roster input service and generates
        squad depth report using `SquadOperations`.
        """
        team_id = request.args.get('team')
        if not team_id:
            return jsonify({"error": "missing required query parameter: team"}), 400

        roster_service = os.environ.get('ROSTER_SERVICE_URL', 'http://localhost:5000')
        players_endpoint = f"{roster_service.rstrip('/')}/api/players?team={team_id}"

        try:
            resp = requests.get(players_endpoint, timeout=10)
            resp.raise_for_status()
            players = resp.json()
        except Exception as exc:
            return jsonify({"error": f"failed to fetch players from roster service: {exc}"}), 502

        try:
            SquadOperations.get_squad_depth_report(players, filename=f"squad_depth_{team_id}.xlsx")
            return jsonify({"success": True, "message": f"Squad depth report generated for team {team_id}", "filename": f"squad_depth_{team_id}.xlsx"})
        except Exception as exc:
            return jsonify({"error": f"failed to generate squad depth report: {exc}"}), 500

    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=True)
