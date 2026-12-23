# algorithm.py
# HabNet: a payment travels as a key that nobody can read.

import hashlib
import secrets


# 1. MIX
# Mixes a text with a secret. Mix it a second time, and the text comes back.

def mix(text, secret):
    hidden = hashlib.shake_256(secret).digest(len(text))
    return bytes(a ^ b for a, b in zip(text, hidden))


# 2. LOCK AND UNLOCK
# lock turns a text into a key. unlock turns the key back into the text.

def lock(text, secret):
    number = secrets.token_bytes(8)          # a new random number for every key
    return (number + mix(text.encode(), secret + number)).hex()


def unlock(key, secret):
    key = bytes.fromhex(key)
    number, locked_text = key[:8], key[8:]
    return mix(locked_text, secret + number).decode()


# 3. ONE PAYMENT

ray_secret = secrets.token_bytes(32)         # only Ray's card and the bank have it
store_secret = secrets.token_bytes(32)       # only the store and the bank have it
ray_money = 3580.59
store_money = 1250.00

# The client: Ray's card locks the payment
key = lock("Ray Haber, 9909 8361 1212 4821, 1.00", ray_secret)
print("Key for the bank: ", key)

# The bank server: opens the key, checks the money, locks the amount for the store
name, card, amount = unlock(key, ray_secret).split(", ")
if float(amount) > ray_money:
    exit("Not enough money")
ray_money -= float(amount)
store_key = lock(amount, store_secret)
print("Key for the store:", store_key)

# The store: opens its key and gets the amount
store_money += float(unlock(store_key, store_secret))
print(f"Ray has ${ray_money:,.2f} and the store has ${store_money:,.2f}")
