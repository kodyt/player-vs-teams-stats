from nba_api.stats.endpoints import playergamelog, commonallplayers
from nba_api.stats.static import teams
import pandas as pd

def get_player_id(player_name: str) -> int:
    all_players = commonallplayers.CommonAllPlayers(is_only_current_season=0).get_data_frames()[0]
    player_row = all_players[all_players["DISPLAY_FIRST_LAST"] == player_name]
    if player_row.empty:
        raise ValueError(f"Player {player_name} not found")
    return int(player_row["PERSON_ID"].iloc[0])

def get_team_id(team_name: str) -> int:
    all_teams = teams.get_teams()
    for team in all_teams:
        if team["full_name"].lower() == team_name.lower():
            return team["id"]
    raise ValueError(f"Team {team_name} not found")

def fetch_games_for_season(player_id: int, season: str, season_type="Regular Season") -> pd.DataFrame:
    """Fetch a player's game log for a single season"""
    return playergamelog.PlayerGameLog(
        player_id=player_id,
        season=season,
        season_type_all_star=season_type
    ).get_data_frames()[0]

def get_all_seasons() -> list[str]:
    """NBA seasons available to nba_api: format YYYY-YY"""
    # NBA started 1946, but we’ll cap from 1979 (3pt era) for practicality
    seasons = []
    for year in range(1979, 2025):  # update 2025 -> current+1
        seasons.append(f"{year}-{str(year+1)[-2:]}")
    return seasons

def get_player_vs_team_stats(player_name: str, team_name: str, season: str | None = None):
    player_id = get_player_id(player_name)
    team_id = get_team_id(team_name)
    team_abbr = teams.find_team_name_by_id(team_id)["abbreviation"]

    if season:
        # Fetch only one season
        gamelog = fetch_games_for_season(player_id, season)
        all_games = gamelog[gamelog["MATCHUP"].str.contains(team_abbr)]
    else:
        # Fetch ALL seasons
        frames = []
        for s in get_all_seasons():
            try:
                df = fetch_games_for_season(player_id, s)
                if not df.empty:
                    frames.append(df)
            except Exception:
                continue
        if not frames:
            return {"message": f"No game logs found for {player_name}"}
        gamelog = pd.concat(frames, ignore_index=True)
        all_games = gamelog[gamelog["MATCHUP"].str.contains(team_abbr)]

    if all_games.empty:
        return {"message": f"No games found for {player_name} vs {team_name}"}

    # Calculate averages
    stats = all_games[["PTS", "REB", "AST", "STL", "BLK"]].mean().to_dict()

    return {
        "player": player_name,
        "team": team_name,
        "season": season if season else "All-Time",
        "games_played": len(all_games),
        "averages": {k: round(v, 1) for k, v in stats.items()}
    }
