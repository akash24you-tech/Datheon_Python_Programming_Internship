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

## Stock Portfolio Tracker

This program shows how your stocks are doing. You type a stock symbol, the price you paid and the number of shares. You can add as many stocks as you like. If you add the same stock twice, it works out the average price you paid.

It then finds the current price of each stock and shows the gain or loss for each one, the total you invested and the total value now. Every run is also added to the end of a CSV file, so you can look back at older results.

Here is an example. It uses the sample prices, which are not real.

```
Symbol      Shares         Buy         Now       Invested          Value    Change  Price
AAPL            10      200.00      250.00       2,000.00       2,500.00   +25.00%  sample
MSFT             5      500.00      480.00       2,500.00       2,400.00    -4.00%  sample
KO              20       60.00       70.00       1,200.00       1,400.00   +16.67%  sample

Total invested: $5,700.00
Value now: $6,300.00
Total gain: $600.00 or 10.53%
```

### What is in the portfolio folder

1. [portfolio.py](portfolio/portfolio.py) is the program.
2. [companies.csv](portfolio/companies.csv) is the list of S&P 500 companies that Datheon gives with the task. The program uses it to check each symbol and show the company name.
3. [prices.csv](portfolio/prices.csv) has sample prices for 30 well known companies. I made these up for practice. They are not real prices.
4. [portfolio_summary.csv](portfolio/portfolio_summary.csv) has the saved results. It starts with the example above.

### How to run it

```
cd portfolio
python portfolio.py
```

To get live prices from Yahoo Finance, install one package first.

```
pip install yfinance
```

### Where the prices come from

The program tries to get a live price first. If yfinance is not installed or there is no internet, it uses the sample price. If there is no sample price either, it asks you to type the current price. The last column of the table shows which one was used.
