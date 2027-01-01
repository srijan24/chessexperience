
# eventually in a config file
MAX_HISTORIC_MONTHS = 18
USERNAME = "hikaru"


def get_chesscom_games() -> list:
    import requests, time
    url = f"https://api.chess.com/pub/player/{USERNAME}/games/archives"
    headers = {"User-Agent": "chessexperience (mainly for personal use only!)"}
    all_month_data = requests.get(url, headers=headers, timeout=10)
    all_month_data.raise_for_status()
    relevant_urls = all_month_data.json()["archives"][-MAX_HISTORIC_MONTHS:]
    chess_games = []
    for url in relevant_urls:
        time.sleep(0.1)
        game_req = requests.get(url, headers=headers, timeout=10)
        game_req.raise_for_status()
        all_games = game_req.json()["games"]
        for game in all_games:
            chess_game = game['pgn']
            chess_games.append(chess_game)
    return chess_games

def get_lichess_games() -> list:
    import requests, time
    chess_games = []
    return chess_games

def main() -> None:
    return None