"""A draughts engine for make.fun's tiny-checkers bounty.

Talk to the harness at MAKEFUN_ENV_URL: read one event at a time, answer with the
squares a piece walks over in order, e.g. c3e5e7 for a double capture.
"""

import json
import os
import time
import urllib.request as net

BLACK, WHITE = 1, -1
CROWN = {BLACK: 7, WHITE: 0}
MATE = 100000
INF = MATE * 2
BUDGET = 15000
QUIET_LIMIT = 39


def name_of(sq):
    return "abcdefgh"[2 * (sq & 3) + ((sq >> 2) & 1)] + str((sq >> 2) + 1)


def index_of(row, file):
    return row * 4 + (file >> 1)


def read_position(text):
    head, side, plies = text.split()
    board = [{"b": 1, "B": 2, "w": -1, "W": -2}.get(c, 0) for c in head]
    return board, (BLACK if side == "b" else WHITE), int(plies)


STEPS = {BLACK: [[] for _ in range(32)], WHITE: [[] for _ in range(32)]}
JUMPS = {BLACK: [[] for _ in range(32)], WHITE: [[] for _ in range(32)]}
KING_STEPS = [[] for _ in range(32)]
KING_JUMPS = [[] for _ in range(32)]
for sq in range(32):
    row, file = sq >> 2, 2 * (sq & 3) + ((sq >> 2) & 1)
    for dr in (1, -1):
        facing = BLACK if dr > 0 else WHITE
        for df in (-1, 1):
            r, f = row + dr, file + df
            if 0 <= r < 8 and 0 <= f < 8:
                STEPS[facing][sq].append((index_of(r, f), dr))
                KING_STEPS[sq].append((index_of(r, f), dr))
            r2, f2 = row + 2 * dr, file + 2 * df
            if 0 <= r2 < 8 and 0 <= f2 < 8:
                JUMPS[facing][sq].append((index_of(r, f), index_of(r2, f2), dr))
                KING_JUMPS[sq].append((index_of(r, f), index_of(r2, f2), dr))


def captures(board, at, side, piece, path, eaten, found):
    hop = False
    royal = abs(piece) == 2
    for over, dest, dr in (KING_JUMPS[at] if royal else JUMPS[side][at]):
        if board[over] * side >= 0 or board[dest]:
            continue
        if not royal and dr != side:
            continue
        hop = True
        board[over] = board[at] = 0
        crowned = royal or dest >> 2 == CROWN[side]
        board[dest] = piece * 2 if crowned else piece
        if dest >> 2 == CROWN[side] and not royal:
            found.append((path + [dest], eaten + [over]))
        else:
            captures(board, dest, side, piece, path + [dest], eaten + [over], found)
        board[dest] = 0
        board[at] = piece
        board[over] = -piece
    if not hop and len(path) > 1:
        found.append((path, eaten))



def has_capture(board, side):
    for sq in range(32):
        piece = board[sq]
        if piece * side <= 0:
            continue
        royal = abs(piece) == 2
        for over, dest, dr in (KING_JUMPS[sq] if royal else JUMPS[side][sq]):
            if board[over] * side < 0 and not board[dest]:
                if royal or dr == side:
                    return True
    return False

def moves(board, side):
    found = []
    for sq in range(32):
        if board[sq] * side > 0:
            captures(board, sq, side, board[sq], [sq], [], found)
    if found:
        return sorted(found, key=lambda m: -len(m[1]))
    for sq in range(32):
        piece = board[sq]
        if piece * side <= 0:
            continue
        royal = abs(piece) == 2
        for dest, dr in (KING_STEPS[sq] if royal else STEPS[side][sq]):
            if not board[dest]:
                if royal or dr == side:
                    found.append(([sq, dest], []))
    return found


def play(board, path, eaten, side):
    after = board[:]
    piece = after[path[0]]
    for sq in eaten:
        after[sq] = 0
    after[path[0]] = 0
    if abs(piece) == 1 and path[-1] >> 2 == CROWN[side]:
        piece *= 2
    after[path[-1]] = piece
    return after


ADVANCE = [0, 0, 2, 4, 7, 11, 16, 0]
REAR = {2: 8, 4: 4, 6: 8}


def man_value(row, file, rear_row):
    value = 100 + ADVANCE[row]
    if 2 <= row <= 5 and 2 <= file <= 5:
        value += 3
    if file in (0, 7):
        value -= 1
    if row == rear_row and file in REAR:
        value += REAR[file]
    return value


def king_value(row, file):
    return 130 - 6 + 3 * min(file, 7 - file) + 3 * min(row, 7 - row)


SQUARE, WHITE_SQUARE, KING_SQUARE = [0] * 32, [0] * 32, [0] * 32
for sq in range(32):
    row, file = sq >> 2, 2 * (sq & 3) + ((sq >> 2) & 1)
    SQUARE[sq] = man_value(row, file, 0)
    WHITE_SQUARE[sq] = 100 + ADVANCE[7 - row]
    WHITE_SQUARE[sq] += 3 if (2 <= row <= 5 and 2 <= file <= 5) else 0
    WHITE_SQUARE[sq] -= 1 if file in (0, 7) else 0
    WHITE_SQUARE[sq] += REAR[file] if (row == 7 and file in REAR) else 0
    KING_SQUARE[sq] = king_value(row, file)


def evaluate(board, side):
    black = white = 0
    for sq, piece in enumerate(board):
        if piece == 1:
            black += SQUARE[sq]
        elif piece == -1:
            white += WHITE_SQUARE[sq]
        elif piece == 2:
            black += KING_SQUARE[sq]
        elif piece == -2:
            white += KING_SQUARE[sq]
    return (black - white) * side


TABLE = {}
nodes = 0
deepest = 0


class OutOfTime(Exception):
    pass


DEADLINE = 0.0


def search(board, side, depth, alpha, beta, quiet=0):
    global nodes
    if quiet > QUIET_LIMIT:
        return 0
    nodes += 1
    if nodes & 1023 == 0 and DEADLINE and time.time() > DEADLINE:
        raise OutOfTime
    if depth < 1 and not has_capture(board, side):
        return evaluate(board, side)
    options = moves(board, side)
    if not options:
        return -MATE + depth
    if depth < 1 and not options[0][1]:
        return evaluate(board, side)
    if len(options) == 1:
        depth += 1
    key = (tuple(board), side, quiet)
    note = TABLE.get(key)
    pin = None
    floor = alpha
    if note and note[3] >= depth:
        value, kind, pin = note[0], note[1], note[2]
        if kind == 0:
            return value
        if kind == 1:
            if value >= beta:
                return value
            if value > alpha:
                alpha = value
        else:
            if value <= alpha:
                return value
            if value < beta:
                beta = value
    if pin is not None and len(options) > 1:
        for pos in range(len(options)):
            if options[pos][0] == pin:
                if pos:
                    options[0], options[pos] = options[pos], options[0]
                break
    best = alpha
    first = True
    pin = None
    for path, eaten in options:
        child = play(board, path, eaten, side)
        follow = 0 if eaten else quiet + 1
        if first:
            value = -search(child, -side, depth - 1, -beta, -best, follow)
            first = False
        else:
            value = -search(child, -side, depth - 1, -best - 1, -best, follow)
            if value > best:
                value = -search(child, -side, depth - 1, -beta, -best, follow)
        if value > best:
            best = value
            pin = path
            if best >= beta:
                break
    if best >= beta:
        TABLE[key] = (best, 1, pin, depth)
    elif best <= floor:
        TABLE[key] = (best, 2, pin, depth)
    else:
        TABLE[key] = (best, 0, pin, depth)
    return best


BY_NAME = {}
for _sq in range(32):
    BY_NAME[name_of(_sq)] = _sq


def parse_legal(lines):
    out = []
    for line in lines:
        squares = [BY_NAME[line[i:i + 2]] for i in range(0, len(line), 2)]
        eaten = []
        for a, b in zip(squares, squares[1:]):
            ra, fa = a >> 2, 2 * (a & 3) + ((a >> 2) & 1)
            rb, fb = b >> 2, 2 * (b & 3) + ((b >> 2) & 1)
            if abs(rb - ra) == 2:
                eaten.append(index_of((ra + rb) // 2, (fa + fb) // 2))
        out.append((squares, eaten))
    return out


def choose(board, side, legal=None, limit=BUDGET, seconds=None):
    global nodes, deepest, DEADLINE
    DEADLINE = time.time() + seconds if seconds else 0.0
    options = legal or moves(board, side)
    if not options:
        return None
    best = options[0]
    if len(options) == 1:
        return best
    TABLE.clear()
    nodes = 0
    for depth in range(1, 40):
        alpha = -INF
        pick = None
        first = True
        try:
            for path, eaten in options:
                child = play(board, path, eaten, side)
                if first:
                    value = -search(child, -side, depth - 1, -INF, -alpha)
                    first = False
                else:
                    value = -search(child, -side, depth - 1, -alpha - 1, -alpha)
                    if value > alpha:
                        value = -search(child, -side, depth - 1, -INF, -alpha)
                if value > alpha:
                    alpha = value
                    pick = (path, eaten)
        except OutOfTime:
            return best
        if pick:
            best = pick
            options.remove(pick)
            options.insert(0, pick)
        deepest = depth
        if alpha >= MATE - 200:
            break
        if nodes > limit:
            break
    return best


HOST = []


def call(route, body):
    request = net.Request(
        HOST[0] + route,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    return json.loads(net.urlopen(request, timeout=30).read())


def main():
    HOST.append(os.environ["MAKEFUN_ENV_URL"])
    game = call("/game", {})
    idle = 0
    while game.get("status") != "done":
        if game.get("status") == "your_move":
            board, side, ply = read_position(game["position"])
            legal = parse_legal(game["legal_moves"]) if game.get("legal_moves") else None
            picked = choose(board, side, legal, BUDGET)
            if picked is None:
                game = call("/resign", {"game": game["game"]})
                continue
            path, eaten = picked
            game = call("/move", {"game": game["game"], "move": "".join(name_of(x) for x in path)})
        else:
            idle += 1
            if idle > 60:
                break
            game = call("/game", {})


if __name__ == "__main__":
    main()
