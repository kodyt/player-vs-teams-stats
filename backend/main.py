from fastapi import FastAPI, Query
from services.nba_service import get_player_vs_team_stats

app = FastAPI(title="NBA Player vs Team API")

@app.get("/")
def root():
    return {"message": "NBA Player vs Team API running!"}

@app.get("/player-vs-team")
def player_vs_team(
    player_name: str = Query(..., description="Full player name"),
    team_name: str = Query(..., description="Full team name"),
    season: str | None = Query(None, description="Season in format YYYY-YY (e.g., 2023-24). Leave blank for all-time.")
):
    return get_player_vs_team_stats(player_name, team_name, season)
