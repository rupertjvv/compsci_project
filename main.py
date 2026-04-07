"""
main.py - Entry point for Cosmic Conquistadors.
A Space Invaders-style game built with stddraw.

Run this file to start the game.
Controls:
  [A]     Move left
  [D]     Move right
  [S]     Stop moving
  [Q]     Rotate turret left
  [E]     Rotate turret right
  [W]     Stop rotation
  [Space] Shoot
  [H]     Help screen
  [X]     Quit

Author: [Your Name]
"""

from game_state import GameState


# Author: [Your Name]
def main() -> None:
    """Create and run the game."""
    game = GameState()
    game.run()


if __name__ == "__main__":
    main()
