# Datheon Python Programming Internship

This is my work for the Datheon Python programming internship. Each task has its own folder.

## Hangman

This is a word guessing game for the terminal. The computer picks a hidden word and you guess it one letter at a time. You can make 6 wrong guesses. Each wrong guess adds a new part to the drawing.

The game shows the letters you have used. If you type the same letter twice, you do not lose a guess. It also asks again if you type a number, a symbol or more than one letter. At the end you see the word and your score, and you can play again.

Here is a round in progress. The word is python.

```
  +---+
  |   |
  O   |
      |
      |
      |
=========

Word: P Y T _ _ _
Letters used: A P T Y
Wrong guesses left: 5

Guess a letter: h
Yes, H is in the word.
```

### What is in the hangman folder

1. [hangman.py](hangman/hangman.py) is the game.
2. [words.txt](hangman/words.txt) has the 538 words the game can pick.

### How to run it

You need Python 3. There is nothing else to install.

```
cd hangman
python hangman.py
```

### Where the words come from

The words come from the English word list that Datheon gives with the task. The full list has very short words, names, brands and some rude words, so I kept 538 common words with 5 to 10 letters.
