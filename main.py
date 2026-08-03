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

Author: Jandre
"""

from game_state import GameState


#Jandre - Created main function, start the game by creating a GameState object and calls its run method
def main() -> None:
    game = GameState()
    game.run()  


if __name__ == "__main__":
    main()
