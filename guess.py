
"""
╔══════════════════════════════════════════════╗
║      NUMBER GUESSING GAME — CLI Edition      ║
║   Difficulty Levels · Hints · Leaderboard    ║
╚══════════════════════════════════════════════╝
"""

import random
import time
import os
import json
from datetime import datetime

#  CONFIGURATION


DIFFICULTY_CONFIG = {
    "easy":   {"label": "Easy",   "tries": 10, "hint_after": 3, "range": (1, 100),  "emoji": "🙂"},
    "medium": {"label": "Medium", "tries": 7,  "hint_after": 3, "range": (1, 100),  "emoji": "😐"},
    "hard":   {"label": "Hard",   "tries": 5,  "hint_after": 3, "range": (1, 100),  "emoji": "😈"},
}

SCORES_FILE = "high_scores.json"

#  ANSI COLORS

C = {
    "reset":   "\033[0m",
    "bold":    "\033[1m",
    "dim":     "\033[2m",
    "green":   "\033[92m",
    "red":     "\033[91m",
    "yellow":  "\033[93m",
    "cyan":    "\033[96m",
    "blue":    "\033[94m",
    "magenta": "\033[95m",
    "white":   "\033[97m",
}

def c(color, text):
    return f"{C.get(color,'')}{text}{C['reset']}"

def clear():
    os.system("cls" if os.name == "nt" else "clear")



def print_banner():
    clear()
    banner = r"""
  ╔══════════════════════════════════════════════╗
  ║                                              ║
  ║   ██████╗ ██╗   ██╗███████╗███████╗███████╗  ║
  ║  ██╔════╝ ██║   ██║██╔════╝██╔════╝██╔════╝  ║
  ║  ██║  ███╗██║   ██║█████╗  ███████╗███████╗  ║
  ║  ██║   ██║██║   ██║██╔══╝  ╚════██║╚════██║  ║
  ║  ╚██████╔╝╚██████╔╝███████╗███████║███████║  ║
  ║   ╚═════╝  ╚═════╝ ╚══════╝╚══════╝╚══════╝  ║
  ║                                              ║
  ║        N U M B E R   G U E S S E R          ║
  ╚══════════════════════════════════════════════╝
    """
    print(c("cyan", banner))

def sep(char="─", width=50):
    print(c("dim", char * width))

def lives_bar(remaining, total):
    """Render a visual lives indicator."""
    filled = "♥ " * remaining
    empty  = "♡ " * (total - remaining)
    color  = "green" if remaining > total * 0.5 else ("yellow" if remaining > 1 else "red")
    return c(color, filled) + c("dim", empty)

def progress_bar(attempts_used, total, width=20):
    """Visual progress bar of guesses used."""
    filled = int((attempts_used / total) * width)
    bar    = "█" * filled + "░" * (width - filled)
    color  = "green" if attempts_used < total * 0.5 else ("yellow" if attempts_used < total * 0.8 else "red")
    return c(color, f"[{bar}]")


#  SCORE MANAGEMENT

def load_scores():
    """Load high scores from JSON file."""
    try:
        with open(SCORES_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_score(player, difficulty, attempts, total_tries, won):
    """Save a score entry to the JSON file."""
    scores = load_scores()
    # Score formula: more attempts left = higher score; scale by difficulty
    diff_multiplier = {"easy": 1, "medium": 2, "hard": 3}
    mult = diff_multiplier.get(difficulty, 1)
    score_val = (total_tries - attempts + 1) * mult * 100 if won else 0

    entry = {
        "player":     player,
        "difficulty": difficulty,
        "attempts":   attempts,
        "won":        won,
        "score":      score_val,
        "date":       datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    scores.append(entry)
    # top 20 entries per difficulty
    scores.sort(key=lambda x: x["score"], reverse=True)

    try:
        with open(SCORES_FILE, "w") as f:
            json.dump(scores, f, indent=2)
    except IOError as e:
        print(c("yellow", f"  ⚠  Could not save score: {e}"))

    return score_val

def show_leaderboard():
    """Display the leaderboard."""
    scores = load_scores()
    if not scores:
        print(c("dim", "\n  No scores yet. Be the first!\n"))
        return

    print(c("bold", "\n    LEADERBOARD\n"))
    sep()

    headers = f"  {'Rank':<5} {'Player':<14} {'Diff':<8} {'Score':>6} {'Tries':>6}  {'Date':<16}"
    print(c("dim", headers))
    sep("╌")

    winners = [s for s in scores if s["won"]]
    winners.sort(key=lambda x: x["score"], reverse=True)

    medals = ["1", "2", "3"]

    for i, entry in enumerate(winners[:10], 1):
        medal = medals[i-1] if i <= 3 else f"  {i}."
        diff_color = {"easy": "green", "medium": "yellow", "hard": "red"}.get(entry["difficulty"], "white")
        print(
            f"  {medal:<5} "
            f"{c('white', entry['player']):<14} "
            f"{c(diff_color, entry['difficulty']):<8} "
            f"{c('cyan', str(entry['score'])):>6}  "
            f"{c('dim', str(entry['attempts']) + ' tries'):>10}  "
            f"{c('dim', entry['date']):<16}"
        )

    sep()
    print()


#  HINTS


def generate_hint(secret):
    """Return a useful hint about the secret number."""
    hints = []

    if secret % 2 == 0:
        hints.append("it is an even number")
    else:
        hints.append("it is an odd number")

    if secret % 5 == 0:
        hints.append("it is divisible by 5")
    elif secret % 3 == 0:
        hints.append("it is divisible by 3")

    if secret <= 25:
        hints.append("it is in the lower quarter (1-25)")
    elif secret <= 50:
        hints.append("it is in the second quarter (26-50)")
    elif secret <= 75:
        hints.append("it is in the third quarter (51-75)")
    else:
        hints.append("it is in the upper quarter (76-100)")

    # Pick a random hint that's not too obvious
    hint = random.choice(hints)
    return f"    Hint: {c('yellow', hint.capitalize())}."


#  GAME SETUP


def get_player_name():
    sep()
    name = input(c("yellow", "\n  Enter your name: ")).strip()
    return name if name else "Player"

def choose_difficulty():
    print(c("bold", "\n  Choose difficulty:\n"))
    options = list(DIFFICULTY_CONFIG.items())

    for i, (key, cfg) in enumerate(options, 1):
        bar = "♥ " * cfg["tries"]
        tries_info = f"{cfg['tries']} guesses | range 1-{cfg['range'][1]}"
        print(
            f"    {c('cyan', str(i))}. {c('white', cfg['label'])} {cfg['emoji']}"
            f"  {c('dim', tries_info)}"
        )

    print()
    while True:
        try:
            raw = input(c("yellow", "  Enter 1, 2, or 3 [default: 1]: ")).strip()
            if raw == "":
                return "easy"
            idx = int(raw) - 1
            if 0 <= idx < len(options):
                chosen_key = options[idx][0]
                print(c("green", f"\n  ✓  Difficulty set to: {DIFFICULTY_CONFIG[chosen_key]['label']}"))
                return chosen_key
            else:
                print(c("red", "  ✗  Enter 1, 2, or 3."))
        except ValueError:
            print(c("red", "  ✗  Invalid input. Please enter a number."))


#  MAIN GAME LOOP

def play_round(player, difficulty):
    cfg      = DIFFICULTY_CONFIG[difficulty]
    lo, hi   = cfg["range"]
    secret   = random.randint(lo, hi)
    total    = cfg["tries"]
    max_hint = cfg["hint_after"]

    guess_history = []
    attempts      = 0
    won           = False

    clear()
    print_banner()
    print(c("bold", f"\n  Welcome, {c('cyan', player)}! I've picked a number between {lo} and {hi}.\n"))
    print(c("dim",  f"  Difficulty: {cfg['label']} {cfg['emoji']}  |  You have {total} guesses.\n"))
    sep()

    while attempts < total:
        remaining = total - attempts
        print(f"\n  {lives_bar(remaining, total)}")
        print(f"  Guesses used: {progress_bar(attempts, total)}  {c('dim', f'{attempts}/{total}')}\n")

        if guess_history:
            history_str = "  ".join(
                [c("green", f"✓{g}") if g == secret else (c("red", f"↑{g}") if g < secret else c("blue", f"↓{g}"))
                 for g in guess_history]
            )
            print(f"  History: {history_str}\n")

        # Show hint after N wrong guesses
        if attempts >= max_hint and not won:
            print(generate_hint(secret))
            print()

        # Get user guess
        try:
            raw = input(c("yellow", f"  Guess #{attempts + 1} ({lo}-{hi}): ")).strip()
            guess = int(raw)

            if not (lo <= guess <= hi):
                print(c("red", f"  ✗  Please guess between {lo} and {hi}."))
                continue

        except ValueError:
            print(c("red", "  ✗  Invalid input — please enter a whole number."))
            continue
        except KeyboardInterrupt:
            print(c("yellow", "\n\n  Game interrupted.\n"))
            return False

        attempts += 1
        guess_history.append(guess)

        if guess == secret:
            won = True
            break
        elif guess < secret:
            diff_val = secret - guess
            warmth = " Getting warmer!" if diff_val <= 10 else ("↑  Too low!" if diff_val <= 30 else "↑↑ Way too low!")
            print(c("red", f"\n  {warmth}"))
        else:
            diff_val = guess - secret
            warmth = " Getting warmer!" if diff_val <= 10 else ("↓  Too high!" if diff_val <= 30 else "↓↓ Way too high!")
            print(c("blue", f"\n  {warmth}"))

        time.sleep(0.3)

    #  Round outcome
    sep()
    score_val = save_score(player, difficulty, attempts, total, won)

    if won:
        stars     = "★" * min(5, total - attempts + 1)
        print(c("green", c("bold", f"\n    CORRECT! The number was {secret}!\n")))
        print(c("green",  f"  You got it in {attempts} guess{'es' if attempts != 1 else ''}!"))
        print(c("cyan",   f"  Score: {score_val} points  {c('yellow', stars)}\n"))
    else:
        print(c("red",   c("bold", f"\n  oops!  Out of guesses! The number was {c('white', str(secret))}.\n")))
        print(c("dim",   "  Better luck next time!\n"))

    return won

def main_menu(player):
    """Show the main menu and handle choice."""
    print(c("bold", f"\n  What would you like to do, {c('cyan', player)}?\n"))
    print(f"    {c('cyan','1')}.  Play")
    print(f"    {c('cyan','2')}.  View leaderboard")
    print(f"    {c('cyan','3')}.  Change name")
    print(f"    {c('cyan','4')}.  Quit\n")

    while True:
        try:
            choice = input(c("yellow", "  Enter choice: ")).strip()
            if choice in ["1","2","3","4"]:
                return choice
            print(c("red", "  ✗  Enter 1-4."))
        except (ValueError, KeyboardInterrupt):
            return "4"

def main():
    print_banner()
    player = get_player_name()

    while True:
        print_banner()
        choice = main_menu(player)

        if choice == "1":
            difficulty = choose_difficulty()
            print(c("dim", "\n  Starting in 1 second..."))
            time.sleep(1)
            play_round(player, difficulty)
            input(c("dim", "\n  Press Enter to continue..."))

        elif choice == "2":
            print_banner()
            show_leaderboard()
            input(c("dim", "  Press Enter to go back..."))

        elif choice == "3":
            print_banner()
            player = get_player_name()

        elif choice == "4":
            print(c("cyan", f"\n  Thanks for playing, {player}! Goodbye! 👋\n"))
            break

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(c("yellow", "\n\n  Game exited. Goodbye!\n"))