# Prisoners' Dilemma — B4B33RPH

The course template for the "Prisoner's Dilemma" assignment (B4B33RPH, FEL ČVUT)
plus a set of 12 player implementations that evolved from one another, and a
tournament harness for comparing them.

`game.py` and `game_launch.py` are the teachers' code (Tomas Svoboda, RPH team)
and are best left untouched. Everything else is mine.

---

## 1. What is in here

| File | Purpose |
|---|---|
| `game.py` | The engine: takes two players, runs `number_of_iterations` rounds and scores them with the payoff matrix. **Do not modify.** |
| `game_launch.py` | Minimal example: `player.py` plays against itself for 20 rounds. |
| `player.py` | **The current submission.** Wary Tit-for-Tat. |
| `player_best.py` | The same code as `player.py` — a clean copy of the final version. |
| `player1.py` … `player10.py` | Strategy iterations (development history, see the table below). |
| `tournament.py` | Round-robin tournament of all players + profile against reference strategies. |

Python 3.8+ with the standard library is all you need — no dependencies.

---

## 2. Quick start

```bash
# 1. Basic check: player.py against itself, 20 rounds
python game_launch.py

# 2. Round-robin tournament of all 12 players (20 rounds per match)
python tournament.py

# 3. Longer tournament + profile against AllC / AllD / TFT / Alternator / Random
python tournament.py -n 100 --vs-fixed

# 4. One match with game.py's full per-round log
python tournament.py --pair player3 player7 -n 6
```

Expected output of `python game_launch.py`:

```
playerA got: 80
playerB got: 80
```

(20 rounds at 4 points each for mutual cooperation.)

---

## 3. How the game works

### Payoff matrix

`payoff_matrix[moveA][moveB]` = `(points for A, points for B)`, where `0` is
cooperate and `1` is defect. The standard course matrix:

| my move ↓ / opponent → | C | D |
|---|---|---|
| **C** (cooperate) | 4 / 4 | 1 / 6 |
| **D** (defect) | 6 / 1 | 2 / 2 |

### Move encoding

`game.py` describes moves as `0`/`1`, but every player returns booleans:

- `False` = **COOPERATE** (C)
- `True` = **DEFECT** (D)

### Player interface

```python
class MyPlayer:
    def __init__(self, payoff_matrix, number_of_iterations=0): ...
    def record_last_moves(self, my, enemy): ...   # engine reports moves after a round
    def move(self): ...                           # returns False (C) or True (D)
```

It is convenient to unpack the matrix once in `__init__`:

```python
self.reward     = payoff_matrix[0][0][0]  # C,C — both cooperate
self.temptation = payoff_matrix[1][0][0]  # D,C — I defected, they cooperated
self.punishment = payoff_matrix[1][1][0]  # D,D — both defect
self.sucker     = payoff_matrix[0][1][0]  # C,D — I was betrayed
```

---

## 4. Player variants

| File | Strategy | What `move()` does |
|---|---|---|
| `player.py`, `player_best.py` | **Wary Tit-for-Tat** | opens with C; D in the last round; D when more than 30% of the opponent's last 8 moves were defections (or 2 defections within the first 3 rounds); escapes the C-D-C-D trap; otherwise copies the last move |
| `player1.py` | Sucker punch | C once, then always D |
| `player2.py` | First impression | opens with C; then C for ever if the opponent's first move was C, otherwise D for ever |
| `player3.py` | Tit-for-Tat | opens with C, then copies the opponent's last move |
| `player4.py` | TFT + dead rules | as `player3`; the "30% punishment" never fires because of `//` |
| `player5.py` | TFT in matrix terms | as `player4`, plus an unreachable `len == number_of_iterations` branch |
| `player6.py` | Accidental AllC | `2*reward > temptation + sucker` is always true → always C after the first move |
| `player7.py` | Accidental AllD | a trailing `return True` overrides every rule → C once, then always D |
| `player8.py` | Wary TFT v1 | C, >30% punishment over the last 8 moves, C-D-C-D forgiveness, D in the last round |
| `player9.py` | Wary TFT v2 | + forgiveness before punishment, duplicated last-round check |
| `player10.py` | Wary TFT v3 | + short-game rule (2 defections before round 4 → D) |

A detailed breakdown of every strategy (order of checks, strengths, weaknesses,
dead code) is in the header of the corresponding file.

---

## 5. The tournament

`tournament.py` reuses the logic from `game.py` (`class Game`) and only decides
who plays whom:

- **round robin** — every pair plays one match; the matrix is symmetric, so
  swapping the seats would only swap the two payoffs;
- **profile** (`--vs-fixed`) — every player against five reference strategies:
  `AllC` (always C), `AllD` (always D), `TFT`, `Alt` (C,D,C,D…), `Rand` (random).

| Flag | Effect |
|---|---|
| `-n, --iterations N` | rounds per match (default 20) |
| `--vs-fixed` | add the profile against the reference strategies |
| `--no-iterations` | do not pass `number_of_iterations` to the players — exactly like `game_launch.py` |
| `--pair A B` | a single match between modules `A` and `B` with `game.py`'s per-round log |
| `--seed N` | seed for `Rand` (default 0; re-applied before every match, so a run is reproducible) |

Sample output of `python tournament.py --vs-fixed` (20 rounds):

```
RANKING (total points, average per match)
   1. player           804  ( 73.09 per match)
   2. player_best      804  ( 73.09 per match)
   3. player8          804  ( 73.09 per match)
   ...
  11. player1          646  ( 58.73 per match)
  12. player7          646  ( 58.73 per match)

PROFILE AGAINST REFERENCE STRATEGIES - my payoff

            AllC        AllD        TFT         Alt         Rand        mean
player      82          39          82          62          82          69.4
player1     118         39          46          78          90          74.2
player6     80          20          80          50          59          57.8
...
```

How to read it: 20 rounds mean a maximum of 120 points against AllC and 40
against AllD. `player1`/`player7` beat the naive opponents (118 against AllC)
but lose to everything that punishes defection (`46` against TFT), so they end
up at the bottom overall. Wary TFT holds a steady `82` against AllC and TFT and
`39` against AllD — that is the "don't get exploited, don't burn bridges"
compromise.

### Adding your own player to the tournament

1. Drop a `playerX.py` with `class MyPlayer` in the project root.
2. Add `"playerX"` to `PLAYER_MODULES` in `tournament.py`.

Modules are loaded with `importlib`, so living next to the script is enough.

---

## 6. Pitfalls I ran into

1. **`number_of_iterations` = 0.** `game_launch.py` builds the player as
   `MyPlayer(payoff_matrix)`, so every "defect in the last round" rule is
   silently disabled. `tournament.py` passes the round count by default;
   `--no-iterations` reproduces exactly what `game_launch.py` does.
2. **`False` = C, `True` = D**, even though `game.py` writes 0/1 — easy to mix
   up while reading.
3. **Integer division.** `falses // len(...) > 0.3` in `player4.py`/`player5.py`
   yields 0, so the punishment rule never fires. It needs `/`, as in
   `player6.py`.
4. **`==` instead of `=`.** In `player2.py` the line
   `self.enemy_moves[0]==True` is a comparison, not an assignment; it does
   nothing.
5. **One condition that shadows everything.** In `player6.py`/`player7.py` a
   single unconditional check makes the remaining rules unreachable — which is
   why the headers of those two files describe the actual behaviour rather than
   the intended one.
6. **`game.py` prints every round** (including `playerB.my_moves`), therefore:
   - `tournament.py` silences that output with `contextlib.redirect_stdout`,
     except in `--pair` mode;
   - any opponent must expose `my_moves`, `enemy_moves` and
     `record_last_moves`, otherwise `game.Game.run()` raises.

---

## 7. Credits

- `game.py`, `game_launch.py` — Tomas Svoboda and the RPH team, FEL ČVUT
  (course material for B4B33RPH).
- `player*.py`, `tournament.py`, `README.md` — my own work.
