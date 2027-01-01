def get_chesscom_games() -> list:
    import requests
    import time
    max_historic_months = 18
    username = "hikaru"
    url = f"https://api.chess.com/pub/player/{username}/games/archives"
    headers = {"User-Agent": "chessexperience (mainly for personal use only!)"}
    all_month_data = requests.get(url, headers=headers, timeout=10)
    relevant_urls = all_month_data.json()["archives"][-max_historic_months:]
    chess_games = []
    for url in relevant_urls:
        time.sleep(0.1)
        game_req = requests.get(url, headers=headers, timeout=10)
        all_games = game_req.json()["games"]
        for game in all_games:
            chess_game = game['pgn']
            chess_games.append(chess_game)
    return chess_games

def main() -> None:
    return None