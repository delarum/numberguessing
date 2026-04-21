# Number Guessing Game

A command-line number guessing game written in Python. The computer picks a random number between 1 and 100 and the player tries to guess it within a limited number of attempts depending on the chosen difficulty.

## Features

- Three difficulty levels: Easy (10 guesses), Medium (7 guesses), Hard (5 guesses)
- Feedback after each guess: too high, too low, or getting warmer
- Hints unlock after 3 wrong guesses, revealing properties of the secret number
- Visual lives bar and guess history displayed each round
- Score system that rewards fewer guesses and harder difficulties
- Persistent leaderboard saved to a local JSON file
- Player name support with the option to change it from the main menu

## Requirements

Python 3.6 or higher. No external libraries are needed — the game uses only the Python standard library.

## How to Run

```bash
python guess.py
```

## How Scoring Works

Points are calculated as follows:

```
score = (total_tries - attempts_used + 1) x difficulty_multiplier x 100
```

The difficulty multipliers are 1 for Easy, 2 for Medium, and 3 for Hard. A score of 0 is recorded for a lost game.

## Files

- `guess.py` — main game script
- `high_scores.json` — created automatically after the first completed game, stores all scores

## Controls

Run the script and follow the on-screen prompts. All input is a single number or name typed at the keyboard. Press Ctrl+C at any time to exit.