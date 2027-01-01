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

## Support Chatbot

This is a customer support chatbot for the terminal. It answers common questions about the internship, such as office hours, how to submit, certificates and tasks. It follows rules that I wrote and does not use AI.

You can ask more than one question in the same message. If the chatbot is not sure what you mean, it asks you to confirm with yes or no. If it does not understand at all, it says so and shows what you can ask. It also remembers the last question, so you can type more to get extra details. Type bye, exit or quit to leave.

Here is an example.

```
You: Hi, when are you open and when do I get my certificate?

Bot: Hello.
We operate Monday through Friday from 9:00 AM to 6:00 PM IST.
Certificates are reviewed and issued within 3-5 business days after your code review.

You: how long

Bot: Certificates are reviewed and issued within 3-5 business days after your code review.

You: folders

Bot: I am not sure what you mean. Did you want to ask this?
  What should my GitHub repository include?
Type yes or no.

You: yes

Bot: Make a public repository named Datheon_Python_Programming_Internship. Put your source code, clear folders and a short README file in it.

You: bye

Bot: Goodbye. Have a nice day.
```

### What is in the chatbot folder

1. [chatbot.py](chatbot/chatbot.py) is the program.
2. [faq.json](chatbot/faq.json) has the questions, the answers and the words the chatbot looks for. You can add a new question here without changing the program.

### How to run it

You need Python 3. There is nothing else to install.

```
cd chatbot
python chatbot.py
```

### Where the answers come from

The greetings and the first three questions and answers come from the sample file that Datheon gives with the task. I wrote the other six questions and all the extra details myself, using what the internship page says. They are for practice and are not official answers from Datheon.
