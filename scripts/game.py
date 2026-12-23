"""Connect Four on the profile page: visitors play together against a small search bot.

A visitor opens an issue titled "Connect Four: column 4". GitHub Actions runs this script, which plays
the move, answers with the bot's move, redraws the board and updates the README. Standard library only.

    python3 scripts/game.py "Connect Four: column 4" visitor-login
    python3 scripts/game.py --reset
"""
import json
import re
import sys

from svg import BG, DIM, GOLD, HOT, INK, MAGMA, PANEL, ROOT, document, heading, save, text

COLS, ROWS, DEPTH = 7, 6, 5
STATE = ROOT / "game" / "state.json"
YOU, BOT = 1, 2
LINES = [
    [(c + i * dc, r + i * dr) for i in range(4)]
    for c in range(COLS) for r in range(ROWS) for dc, dr in ((1, 0), (0, 1), (1, 1), (1, -1))
    if 0 <= c + 3 * dc < COLS and 0 <= r + 3 * dr < ROWS
]
ORDER = [3, 2, 4, 1, 5, 0, 6]  # centre first: better moves early make the search prune more


def new_game(tally):
    return {"board": [[] for _ in range(COLS)], "turn": 0, "last": [], "win": [], "result": "", "message": "", "tally": tally}


def cell(board, c, r):
    return board[c][r] if r < len(board[c]) else 0


def winning_line(board, player):
    return next((line for line in LINES if all(cell(board, c, r) == player for c, r in line)), None)


def full(board):
    return all(len(col) == ROWS for col in board)


def score(board):
    total = 0
    for line in LINES:
        pieces = [cell(board, c, r) for c, r in line]
        mine, yours = pieces.count(BOT), pieces.count(YOU)
        if mine and not yours:
            total += (0, 1, 6, 30)[mine]
        elif yours and not mine:
            total -= (0, 1, 6, 30)[yours]
    return total


def search(board, depth, alpha, beta, player):
    """Alpha-beta search. Returns (score for the bot, best column)."""
    if winning_line(board, BOT):
        return 10000 + depth, None
    if winning_line(board, YOU):
        return -10000 - depth, None
    if full(board):
        return 0, None
    if depth == 0:
        return score(board), None
    best = None
    for c in ORDER:
        if len(board[c]) == ROWS:
            continue
        board[c].append(player)
        value, _ = search(board, depth - 1, alpha, beta, YOU if player == BOT else BOT)
        board[c].pop()
        if player == BOT and (best is None or value > alpha):
            alpha, best = max(alpha, value), c if best is None or value > alpha else best
        elif player == YOU and (best is None or value < beta):
            beta, best = min(beta, value), c if best is None or value < beta else best
        if alpha >= beta:
            break
    return (alpha if player == BOT else beta), best


def drop(state, column, player):
    state["board"][column].append(player)
    state["last"].append([column, len(state["board"][column]) - 1])
    line = winning_line(state["board"], player)
    if line:
        state["win"], state["result"] = [list(p) for p in line], "you" if player == YOU else "bot"
    elif full(state["board"]):
        state["result"] = "draw"
    if state["result"]:
        state["tally"][state["result"]] += 1


def play(state, column, login):
    """Play one visitor move and the reply. Returns (state, comment for the issue)."""
    if state["result"]:
        state = new_game(state["tally"]) | {"turn": state["turn"]}
    if len(state["board"][column]) == ROWS:
        return state, f"Column {column + 1} is full. Pick another one."
    state["turn"] += 1
    state["last"] = []
    drop(state, column, YOU)
    if state["result"] == "you":
        state["message"] = f"@{login} beat the bot!"
        return state, "You beat the bot! The next move starts a new game."
    if not state["result"]:
        _, reply = search(state["board"], DEPTH, -10**6, 10**6, BOT)
        drop(state, reply, BOT)
        if state["result"] == "bot":
            state["message"] = f"The bot won. @{login} made the last move."
            return state, f"The bot answered in column {reply + 1} and won. The next move starts a new game."
        state["message"] = f"@{login} played {column + 1}, the bot played {reply + 1}. Your turn."
    if state["result"] == "draw":
        state["message"] = "A draw. The next move starts a new game."
        return state, "A draw! The next move starts a new game."
    return state, f"You played column {column + 1} and the bot answered in column {reply + 1}. The board on the profile is updated."


# ---------- Drawing ----------

def draw_board(state):
    size, left, top = 48, 32, 24
    css = (".n{animation:n .7s cubic-bezier(.5,0,.8,.6) both}@keyframes n{from{transform:translateY(-330px)}to{transform:none}}"
           ".w{animation:w .8s ease-in-out infinite alternate}@keyframes w{from{stroke-opacity:.2}to{stroke-opacity:1}}")
    body = f'<rect x="{left - 10}" y="{top - 10}" width="{COLS * size + 20}" height="{ROWS * size + 20}" rx="18" fill="{PANEL}"/>'
    last, win = [tuple(p) for p in state["last"]], [tuple(p) for p in state["win"]]
    for c in range(COLS):
        for r in range(ROWS):
            x, y = left + c * size + size / 2, top + (ROWS - 1 - r) * size + size / 2
            body += f'<circle cx="{x}" cy="{y}" r="19" fill="{BG}"/>'
            owner = cell(state["board"], c, r)
            if owner:
                new = (c, r) in last
                delay = f' style="animation-delay:{0.2 + 0.9 * last.index((c, r)):.1f}s"' if new else ""
                fill = GOLD if owner == YOU else MAGMA[3]
                body += f'<g{" class=" + chr(34) + "n" + chr(34) if new else ""}{delay}><circle cx="{x}" cy="{y}" r="19" fill="{fill}"/>'
                body += f'<circle cx="{x}" cy="{y}" r="12" fill="none" stroke="{BG}" stroke-opacity=".25" stroke-width="3"/></g>'
            if (c, r) in win:
                body += f'<circle class="w" cx="{x}" cy="{y}" r="21" fill="none" stroke="{INK}" stroke-width="4"/>'
    x, t = 412, state["tally"]
    body += heading(x, 58, "Beat my bot", 30)
    body += text(x, 90, "Connect Four, played by everyone who visits.", 17, DIM)
    for i, line in enumerate(wrap(state["message"] or "Nobody has moved yet. Go first.", 42)):
        body += text(x, 128 + i * 23, line, 17, GOLD, extra='font-weight="600"')
    for i, (label, key, color) in enumerate((("Visitors", "you", GOLD), ("Bot", "bot", MAGMA[3]), ("Draws", "draw", DIM))):
        body += f'<circle cx="{x + 9 + i * 135}" cy="222" r="9" fill="{color}"/>' + text(x + 26 + i * 135, 228, label, 16, DIM)
        body += heading(x + i * 135, 278, str(t[key]), 36)
    return document(846, 336, f"Connect Four board. {state['message']}", body, css)


def wrap(message, width):
    lines = [""]
    for word in message.split():
        if len(lines[-1]) + len(word) + 1 > width and lines[-1]:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return lines[:3]


def draw_buttons():
    for n in range(1, COLS + 1):
        css = (f".a{{animation:a 2.1s {n * 0.15:.2f}s ease-in-out infinite}}"
               "@keyframes a{0%,70%,100%{transform:none}85%{transform:translateY(4px)}}")
        body = (f'<rect x="1.5" y="1.5" width="97" height="61" rx="15" fill="{PANEL}" stroke="{GOLD}" stroke-width="2"/>'
                + heading(36, 40, str(n), 23, center=True)
                + f'<path class="a" d="M66 24v14m-6-6 6 7 6-7" fill="none" stroke="{HOT}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
        save(f"game/drop-{n}.svg", document(100, 64, f"Drop in column {n}", body, css, radius=16))


def publish(state):
    """Every turn gets a new file name, because GitHub caches pictures for a few minutes."""
    for old in (ROOT / "game").glob("board-*.svg"):
        old.unlink()
    save(f"game/board-{state['turn']}.svg", draw_board(state))
    STATE.write_text(json.dumps(state) + "\n", encoding="utf-8")
    readme = ROOT / "README.md"
    readme.write_text(re.sub(r"game/board-\d+\.svg", f"game/board-{state['turn']}.svg", readme.read_text(encoding="utf-8")), encoding="utf-8")


def main():
    if sys.argv[1:] == ["--reset"]:
        draw_buttons()
        publish(new_game({"you": 0, "bot": 0, "draw": 0}))
        return
    title, login = sys.argv[1:3]
    move = re.fullmatch(r"Connect Four: column ([1-7])", title.strip())
    if not move or not re.fullmatch(r"[A-Za-z0-9-]{1,39}(\[bot\])?", login):
        print("That is not a move. Use one of the column buttons on the profile.")
        return
    state, comment = play(json.loads(STATE.read_text(encoding="utf-8")), int(move[1]) - 1, login)
    publish(state)
    print(comment)


if __name__ == "__main__":
    main()
