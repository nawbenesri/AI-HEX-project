# AI Hex Project

Python implementation of the board game Hex with command-line and GUI modes.
The project supports human games, human-vs-agent games, local agent matches,
and remote network games. It also includes baseline agents and a custom AI
player using alpha-beta search with Hex-specific heuristics.

## Features

- Full Hex board and game-state implementation.
- GUI for interactive games and visual match playback.
- Local and remote match modes through the Seahorse framework.
- Baseline random and greedy agents.
- Custom AI agent in `my_player.py`.
- Smoke test for validating the main agent flow.

## Requirements

- Python 3.11
- Dependencies listed in `requirements.txt`

Install dependencies:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Human vs human:

```bash
python main_hex.py -t human_vs_human
```

Human vs AI:

```bash
python main_hex.py -t human_vs_computer my_player.py
```

Local agent match:

```bash
python main_hex.py -t local my_player.py random_player_hex.py
```

Remote hosted game:

```bash
python main_hex.py -t host_game -a <host_ip> agent1.py agent2.py
python main_hex.py -t connect -a <host_ip> agent2.py
```

Run the smoke test:

```bash
python smoke_test_hex.py
```

## Rules

Red connects the top and bottom sides of the board. Blue connects the left and
right sides. The swap rule is supported: after the first move, the second player
may choose to swap colors instead of placing a piece.
