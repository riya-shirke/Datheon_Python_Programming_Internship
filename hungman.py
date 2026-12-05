# Hangman Word Guessing Game (Console)
# Task 1 - Python Programming
#
# How to play: guess the hidden word one letter at a time.
# You get 6 wrong guesses before the game is over.

import random

# ASCII art for each stage of the gallows (0 to 6 wrong guesses)
stages = [
    """
     +---+
     |   |
         |
         |
         |
         |
    =========""",
    """
     +---+
     |   |
     O   |
         |
         |
         |
    =========""",
    """
     +---+
     |   |
     O   |
     |   |
         |
         |
    =========""",
    """
     +---+
     |   |
     O   |
    /|   |
         |
         |
    =========""",
    """
     +---+
     |   |
     O   |
    /|\\  |
         |
         |
    =========""",
    """
     +---+
     |   |
     O   |
    /|\\  |
    /    |
         |
    =========""",
    """
     +---+
     |   |
     O   |
    /|\\  |
    / \\  |
         |
    =========""",
]

# Words used if words.txt is not found
backup_words = ["python", "variable", "function", "algorithm", "keyboard",
                "network", "database", "compiler", "software", "program"]

# The word list has some words that are not suitable for a game,

skip_words = ["naked", "lesbian", "lesbians", "lingerie", "fetish", "thong",
              "thongs", "pantyhose", "nudist", "erotica", "spanking", "babes",
              "booty", "swingers", "bikini", "sexual", "sexually", "sexuality",
              "naughty", "gay", "teen", "teens", "casino", "casinos",
              "gambling", "poker", "blackjack", "roulette", "holdem",
              "phentermine", "tramadol", "cialis", "levitra", "xanax",
              "valium", "ambien", "zoloft", "prozac", "viagra", "porn"]


def load_words():
    """Read words from words.txt and keep only the good ones."""
    words = []
    try:
        file = open("words.txt", "r")
        for line in file:
            word = line.strip().lower()
            # keep only letters, length between 4 and 10, and not in skip list
            if word.isalpha() and 4 <= len(word) <= 10 and word not in skip_words:
                words.append(word)
        file.close()
    except FileNotFoundError:
        print("words.txt not found, using the built-in word list.")

    if len(words) == 0:
        words = backup_words
    return words


def show_word(word, guessed_letters):
    """Return the word with _ for letters not guessed yet. Example: P _ T _ O N"""
    display = ""
    for letter in word:
        if letter in guessed_letters:
            display = display + letter.upper() + " "
        else:
            display = display + "_ "
    return display


def get_guess(all_guesses):
    """Keep asking until the player types one new letter."""
    while True:
        guess = input("Guess a letter: ").lower().strip()

        if len(guess) != 1 or not guess.isalpha():
            print("Please type only one letter (A-Z).")
        elif guess in all_guesses:
            print("You already tried that letter. Try a different one!")
        else:
            return guess


def play_game(words):
    word = random.choice(words)
    correct_letters = set()   # letters that are in the word
    wrong_letters = set()     # letters that are not in the word
    max_wrong = 6

    print("\n===== HANGMAN =====")
    print("The word has", len(word), "letters.")

    while len(wrong_letters) < max_wrong:
        # show the current state of the game
        print(stages[len(wrong_letters)])
        print("\nWord:", show_word(word, correct_letters))
        print("Wrong letters:", " ".join(sorted(wrong_letters)).upper())
        print("Lives left:", max_wrong - len(wrong_letters), "\n")

        guess = get_guess(correct_letters | wrong_letters)

        if guess in word:
            correct_letters.add(guess)
            print("Nice! '" + guess.upper() + "' is in the word.")

            # check if all letters have been guessed
            won = True
            for letter in word:
                if letter not in correct_letters:
                    won = False
            if won:
                print("\n*** YOU WIN! The word was", word.upper(), "***")
                return
        else:
            wrong_letters.add(guess)
            print("Oops! '" + guess.upper() + "' is not in the word.")

    # if the loop ends, the player has used all 6 lives
    print(stages[max_wrong])
    print("\n*** GAME OVER! The word was", word.upper(), "***")


def main():
    words = load_words()

    while True:
        play_game(words)
        again = input("\nDo you want to play again? (y/n): ").lower().strip()
        if again != "y":
            print("Thanks for playing!")
            break


main()