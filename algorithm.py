# algorithm.py
# HabNet: a payment travels as a key that nobody can read.
#
# This program is a demonstration for a school project.
# You type a payment, and the program turns it into a secret code (the key).
# Then the bank server opens the code, and the store receives the money.
# To start it, type in a terminal: python algorithm.py

# Two tools that come with Python:
# hashlib makes the hidden bytes that cover the text (with SHAKE-256, an official standard).
# secrets makes random numbers that nobody can guess.
import hashlib
import secrets


# 1. MIX
# Mixes a text with a secret. Mix it a second time, and the text comes back.

def mix(text, secret):
    # Make hidden bytes from the secret, exactly as many as the text has.
    # The same secret always gives the same hidden bytes.
    hidden = hashlib.shake_256(secret).digest(len(text))

    # zip puts each byte of the text next to one hidden byte.
    # The sign ^ mixes the two: equal bits give 0, different bits give 1.
    return bytes(a ^ b for a, b in zip(text, hidden))


# 2. LOCK AND UNLOCK
# lock turns a text into a key. unlock turns the key back into the text.

def lock(text, secret):
    # Take a new random number for every key.
    # This is why the same payment gives a different code each time.
    number = secrets.token_bytes(8)

    # encode() turns the letters into bytes, and mix hides them.
    # The random number goes in front, because unlock will need it.
    # hex() writes the result with the digits 0 to 9 and the letters a to f.
    return (number + mix(text.encode(), secret + number)).hex()


def unlock(key, secret):
    # Turn the written code back into bytes.
    key = bytes.fromhex(key)

    # The first 8 bytes are the random number. The rest is the locked text.
    number, locked_text = key[:8], key[8:]

    # Mix a second time with the same secret and the same number: the text comes back.
    # decode() turns the bytes back into letters.
    return mix(locked_text, secret + number).decode()


# 3. ONE PAYMENT

# Two random secrets of 32 bytes. Without the right secret, a code cannot be opened.
# The first one is known only by the client's card and the bank.
# The second one is known only by the store and the bank.
client_secret = secrets.token_bytes(32)
store_secret = secrets.token_bytes(32)

# The money in the two accounts before the payment (examples).
client_money = 3580.59
store_money = 1250.00

# INPUT: the client types the name and the card number.
name = input("Name: ")
card = input("Card number: ")

# The client types the amount. The program asks again until it is a number.
# To check it, replace() takes away one dot, and isdecimal() looks if only digits are left.
# strip() removes extra spaces.
amount = ""
while not amount.replace(".", "", 1).isdecimal():
    amount = input("Amount in dollars, for example 1.00: ").strip()

# OUTPUT: put the three pieces of information in one text, lock it, and show the secret code.
# "\n" starts a new line on the screen.
key = lock(f"{name}, {card}, {amount}", client_secret)
print("\nSecret code:", key)

# THE BANK SERVER: open the code with the client's secret.
# rsplit() cuts the text at the last two commas, to get the three pieces back.
name, card, amount = unlock(key, client_secret).rsplit(", ", 2)

# Check the money. If the client does not have enough, the program stops here.
# float() turns the text "1.00" into the number 1.00.
if float(amount) > client_money:
    exit("Not enough money")

# Take the amount out of the client's account.
client_money -= float(amount)

# Make a new code for the store, with only the amount inside.
# The store never sees the name or the card number of the client.
store_key = lock(amount, store_secret)
print("Secret code for the store:", store_key)

# THE STORE: open the code with the store's secret, and add the amount to its account.
store_money += float(unlock(store_key, store_secret))

# Show the two accounts after the payment. ",.2f" writes a number like 3,579.59.
print(f"{name} has ${client_money:,.2f} and the store has ${store_money:,.2f}")
