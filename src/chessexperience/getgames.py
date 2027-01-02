

import calendar, requests, time, os, json, chess.pgn, io
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

# eventually made more organised
MAX_HISTORIC_MONTHS = 1
LICHESS_UN = "Lintchevski_Daniil"
CHESSCOM_UN = "hikaru"

load_dotenv()

class Trie:
    def __init__(self, pref: str | None = None) -> None:
        self.pref = pref
        self.childs = {}
        self.count = 0
        self.wins = 0
        self.draws = 0

    def __repr__(self) -> str:
        return f"Trie(pref={self.pref!r}, count={self.count}, childs={list(self.childs.keys())!r})"

    def __str__(self) -> str:
        label = self.pref if self.pref is not None else "<root>"
        return f"{label} (count={self.count}, children={len(self.childs)})"

    def trie_find(self, key: list[str]) -> Any:
        curr = self
        for k in key:
            if not(k in curr.childs):
                return 0
            curr = curr.childs[k]
        return curr.count
    
    def trie_insert(self, key: list[str]) -> Any:
        curr = self
        for k in key:
            if not(k in curr.childs):
                t = Trie(k)
                curr.childs[k] = t
            curr = curr.childs[k]
            curr.count += 1
        return None
    
    def trie_delete(self, key: list[str]) -> Any:
        curr = self
        for k in key:
            if not(k in curr.childs):
                raise ValueError(f"Cannot delete this {k}")
            temp = curr.childs[k]
            temp.count -= 1
            if temp.count <= 0 and len(temp.childs) == 0:
                del curr.childs[k]
            curr = temp
        return True

def _subtract_months(dt: datetime, months: int) -> datetime:
    total_months = dt.year * 12 + (dt.month - 1) - months
    year, month = divmod(total_months, 12)
    month += 1
    # Clamp day to the last valid day of the target month (e.g., Mar 31 -> Feb 28)
    day = min(dt.day, calendar.monthrange(year, month)[1])
    return dt.replace(year=year, month=month, day=day)

def get_chesscom_games(username: str = CHESSCOM_UN) -> list:
    url = f"https://api.chess.com/pub/player/{username}/games/archives"
    headers = {"User-Agent": "chessexperience (mainly for personal use only!)"}
    all_month_data = requests.get(url, headers=headers, timeout=10)
    all_month_data.raise_for_status()
    relevant_urls = all_month_data.json().get("archives")[-MAX_HISTORIC_MONTHS:]
    chess_games = []
    for url in relevant_urls:
        time.sleep(0.1)
        game_req = requests.get(url, headers=headers, timeout=10)
        game_req.raise_for_status()
        all_games = game_req.json().get("games")
        for game in all_games:
            chess_game = game.get('pgn')
            chess_games.append(chess_game)
    return chess_games

def get_lichess_games(username: str = LICHESS_UN) -> list:
    token = os.getenv("LICHESS_API_TOKEN")
    if not token:
        raise ValueError("LICHESS_API_TOKEN not found, check `.env` folder!")
    cutoff_date = _subtract_months(datetime.now(timezone.utc), months=MAX_HISTORIC_MONTHS)
    since_ms = int(cutoff_date.timestamp() * 1000)
    url = f"https://lichess.org/api/games/user/{username.lower()}"
    headers = {
      "Accept": "application/x-ndjson",
      "Authorization": f"Bearer {token}"
    }
    params={
      "moves": "true",
      "pgnInJson": "true",
      "division": "false",
      "sort": "dateDesc",
      "since": since_ms,
      "rated": "true",
      "perfType": "bullet,blitz,rapid,classical,correspondence",
    }
    chess_games = []
    with requests.get(url, headers=headers, params=params, stream=True) as req_stream:
        req_stream.raise_for_status()
        for line in req_stream.iter_lines(decode_unicode=True):
            if line:
                game = json.loads(line).get("pgn")
                if game:
                    chess_games.append(game.strip())
    return chess_games

def parse_pgn(pgn: str) -> dict:
    game = chess.pgn.read_game(io.StringIO(pgn))
    if not game:
        raise ValueError("parsing an empty string!")
    white = game.headers.get("White", "?")
    black = game.headers.get("Black", "?")
    mainline_moves = [str(x) for x in game.mainline_moves()]
    result = game.headers.get("Result", "0-0")
    if white == LICHESS_UN or white == CHESSCOM_UN:
        col = "White"
        res = result.split('-')[0]
    else:
        col = "Black"
        res = result.split('-')[1]
    return {"white": white, "black": black, "moves": mainline_moves, "result": result, "user_color": col, "user_result": res}
