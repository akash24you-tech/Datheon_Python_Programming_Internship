"""Hangman, a word guessing game for the terminal."""

import random
import string
from pathlib import Path

LIMIT = 6

# One picture for each number of mistakes, from 0 to 6.
GALLOWS = [
    r"""
  +---+
  |   |
      |
      |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
      |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
  |   |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
 /    |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
 / \  |
      |
=========""",
]


def load():
    """Read the word list that sits next to this file."""
    path = Path(__file__).with_name("words.txt")
    return path.read_text(encoding="utf-8").split()


def mask(word, guessed):
    """Show the letters found so far and hide the rest."""
    return " ".join(letter.upper() if letter in guessed else "_" for letter in word)


def show(word, guessed, mistakes):
    """Print the gallows, the hidden word and the letters used."""
    used = " ".join(sorted(guessed)).upper() or "none"
    print(GALLOWS[mistakes])
    print()
    print("Word:", mask(word, guessed))
    print("Letters used:", used)
    print("Wrong guesses left:", LIMIT - mistakes)


def ask(guessed):
    """Keep asking until the player types one new letter."""
    while True:
        guess = input("\nGuess a letter: ").strip().lower()
        if len(guess) != 1 or guess not in string.ascii_lowercase:
            print("Please type one letter from A to Z.")
        elif guess in guessed:
            print(f"You already tried {guess.upper()}. You do not lose a guess.")
        else:
            return guess


def play(word):
    """Play one round. Return True for a win and False for a loss."""
    guessed = set()
    mistakes = 0

    while mistakes < LIMIT:
        show(word, guessed, mistakes)
        guess = ask(guessed)
        guessed.add(guess)

        if guess not in word:
            mistakes += 1
            print(f"Sorry, there is no {guess.upper()} in the word.")
        elif set(word) <= guessed:
            victory(word, mistakes)
            return True
        else:
            print(f"Yes, {guess.upper()} is in the word.")

    defeat(word)
    return False


def victory(word, mistakes):
    """Print the winning screen."""
    print()
    print("=" * 40)
    print("YOU WIN".center(40))
    print("=" * 40)
    print("The word was", word.upper())
    print("Wrong guesses:", mistakes, "of", LIMIT)


def defeat(word):
    """Print the losing screen."""
    print(GALLOWS[LIMIT])
    print()
    print("=" * 40)
    print("GAME OVER".center(40))
    print("=" * 40)
    print("The word was", word.upper())


def again():
    """Ask if the player wants another round."""
    while True:
        answer = input("\nPlay again? Type yes or no: ").strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please type yes or no.")


def main():
    """Run the game until the player stops."""
    words = load()
    wins = 0
    rounds = 0

    print("Welcome to Hangman")
    print(f"Find the hidden word. You can make {LIMIT} wrong guesses.")

    while True:
        rounds += 1
        if play(random.choice(words)):
            wins += 1
        print("Score:", wins, "won out of", rounds)
        if not again():
            break

    print("Thanks for playing.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGame stopped. Goodbye.")
