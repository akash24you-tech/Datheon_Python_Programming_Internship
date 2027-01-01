"""Customer support chatbot for the terminal. It follows rules, not AI."""

import json
import re
from pathlib import Path

FAQ = Path(__file__).with_name("faq.json")

EXITS = {"bye", "goodbye", "exit", "quit"}
POLITE = {"ok", "okay", "thanks", "thank", "you", "please", "good", "now",
          "for", "there", "so", "much", "very", "a", "lot"}
THANKS = r"\b(thanks|thank you|thankyou)\b"
HELP = r"^(help|menu|topics|options)$|what can (you|i) (do|ask|help)|^(can you |please |i need )*help( me)?$"
MORE = r"^(tell me more|more|more details|more info|explain|go on|what else)( please| about (it|that|this))?$"
YES = r"^(yes|y|yeah|yep|yup|sure)\b"
NO = r"^(no|n|nope|nah|not really)\b"
QUESTION = r"^(what|when|where|which|who|why|how|can|could|do|does|is|are|will|should)\b"


def load(path):
    """Read the greetings and the questions from the JSON file."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    for faq in data["faqs"]:
        faq["question"], faq["answer"]
        for pattern in faq["keywords"] + faq["hints"]:
            re.compile(pattern)
    return data["greetings"], data["faqs"]


def normalize(text):
    """Make the text lowercase and remove symbols and extra spaces."""
    text = text.lower().replace("'", "").replace("\u2019", "")
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def split(text):
    """Cut a message into parts, so each part can hold its own question."""
    parts = re.split(r"[?!;,\n]+|\.(?=\s|$)|\b(?:and|also|then)\b", text, flags=re.I)
    return [part for part in map(normalize, parts) if part]


def found(patterns, text):
    """Check if any of the patterns is in the text as whole words."""
    return any(re.search(rf"\b(?:{pattern})\b", text) for pattern in patterns)


class Chatbot:
    """Keeps track of the conversation and picks the replies."""

    def __init__(self, greetings, faqs):
        self.greeting = rf"^(?:{'|'.join(map(re.escape, greetings))})\b"
        self.faqs = faqs
        self.stage = "greeting"  # then asking, confirming or finished
        self.topic = None        # the last question that was answered
        self.guess = None        # the question the bot wants to confirm
        self.misses = 0          # messages in a row that were not understood

    def topics(self):
        """List the questions the bot can answer."""
        lines = [f"  {number}. {faq['question']}"
                 for number, faq in enumerate(self.faqs, 1)]
        return "\n".join(["You can ask me things like these:"] + lines)

    def identify(self, part):
        """Find the questions that fit. Also say if the match is a sure one."""
        sure = [faq for faq in self.faqs if found(faq["keywords"], part)]
        if sure:
            return sure, True
        maybe = [faq for faq in self.faqs if found(faq["hints"], part)]
        # A weak match is enough if it fits what we were just talking about.
        if self.topic in maybe:
            return [self.topic], True
        return maybe, False

    def confirm(self, part):
        """Deal with a yes or no after the bot asked what the user meant."""
        guess, self.guess = self.guess, None
        self.stage = "asking"
        if re.search(YES, part):
            self.topic = guess
            return guess["answer"]
        if re.search(NO, part):
            return "Okay. Please ask me again in other words."
        return None

    def fallback(self):
        """Reply when the bot does not understand."""
        self.misses += 1
        if self.misses == 1:
            return "Sorry, I did not understand that. Type help to see what I can answer."
        return "Sorry, I still do not understand.\n" + self.topics()

    def reply(self, text):
        """Return the answer to one message."""
        parts = split(text)
        if not parts:
            return "Please type a question, or type help."

        answers = []
        if self.stage == "confirming":
            answer = self.confirm(parts[0])
            if answer:
                answers.append(answer)
                parts = parts[1:]
        self.stage = "asking"

        greeted = thanked = False
        answered, guesses, unknown = [], [], []
        for part in parts:
            if re.search(self.greeting, part):
                greeted = True
                part = re.sub(self.greeting, "", part).strip()
            if re.search(THANKS, part):
                thanked = True
            words = set(part.split()) - POLITE
            if not words:
                continue
            if words <= EXITS:
                self.stage = "finished"
            elif re.search(HELP, part):
                answers.append(self.topics())
            elif re.fullmatch("yes|no", part):
                answers.append("Okay. Ask me another question, or type bye to leave.")
            elif re.search(MORE, part) and self.topic:
                answers.append(self.topic.get(
                    "more", "That is all I know about this. " + self.topic["answer"]))
            else:
                matches, sure = self.identify(part)
                if sure:
                    self.topic = matches[-1]
                    answered += [faq for faq in matches if faq not in answered]
                elif matches:
                    guesses += matches
                else:
                    unknown.append(part)

        answers += [faq["answer"] for faq in answered]
        guesses = [faq for faq in guesses if faq not in answered]
        finished = self.stage == "finished"

        if answers:
            self.misses = 0
            missed = [part for part in unknown if re.search(QUESTION, part)]
            if missed and not finished:
                answers.append(f"I did not understand this part: {missed[0]}")
        elif guesses and not finished:
            self.misses = 0
            self.guess = guesses[0]
            self.stage = "confirming"
            answers.append(f"I am not sure what you mean. Did you want to ask this?\n"
                           f"  {self.guess['question']}\nType yes or no.")
        elif unknown and not finished:
            answers.append(self.fallback())

        if greeted and not finished:
            answers.insert(0, "Hello." if answers else "Hello. How can I help you?")
        elif thanked and not answers and not finished:
            answers.append("You are welcome. Do you have another question?")
        if finished:
            answers.append("Goodbye. Have a nice day.")
        return "\n".join(answers) or "How can I help you?"


def main():
    """Load the questions and chat until the user says bye."""
    try:
        bot = Chatbot(*load(FAQ))
    except FileNotFoundError:
        print(f"I cannot find {FAQ.name}. Keep it in the same folder as chatbot.py.")
        return
    except (ValueError, KeyError, TypeError, re.error) as error:
        print(f"There is a mistake in {FAQ.name}: {error}")
        return

    print("Welcome to the support chatbot")
    print("Ask me a question. Type help to see the topics or bye to leave.")
    while bot.stage != "finished":
        print("\nBot:", bot.reply(input("\nYou: ")))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nChat stopped. Goodbye.")
