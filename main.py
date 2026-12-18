import math
import os

LIMIT = 1000
sieve = bytearray(b"\x01") * (LIMIT + 1)
sieve[0:2] = b"\x00\x00"
for candidate in range(2, math.isqrt(LIMIT) + 1):
    if sieve[candidate]:
        start = candidate * candidate
        sieve[start::candidate] = b"\x00" * (((LIMIT - start) // candidate) + 1)
SMALL_PRIMES = tuple(number for number, flag in enumerate(sieve) if flag)
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
FACTOR_CACHE = {}


def is_prime(number):
    for prime in SMALL_PRIMES[:12]:
        if number % prime == 0:
            return number == prime
    odd_part = number - 1
    shifts = 0
    while odd_part % 2 == 0:
        shifts += 1
        odd_part //= 2
    for base in MR_BASES:
        if base % number == 0:
            continue
        value = pow(base, odd_part, number)
        if value == 1 or value == number - 1:
            continue
        for _ in range(shifts - 1):
            value = value * value % number
            if value == number - 1:
                break
        else:
            return False
    return True


def pollard_brent(number):
    for attempt in range(1, 100):
        y = (attempt * 2 + 1) % (number - 1) + 1
        c = (attempt * 2 + 3) % (number - 1) + 1
        q = 1
        divisor = 1
        rounds = 1
        while divisor == 1:
            x = y
            for _ in range(rounds):
                y = (y * y + c) % number
            consumed = 0
            while consumed < rounds and divisor == 1:
                saved = y
                for _ in range(min(128, rounds - consumed)):
                    y = (y * y + c) % number
                    q = q * abs(x - y) % number
                divisor = math.gcd(q, number)
                consumed += 128
            rounds *= 2
        if divisor == number:
            while True:
                saved = (saved * saved + c) % number
                divisor = math.gcd(abs(x - saved), number)
                if divisor > 1:
                    break
        if divisor != number:
            return divisor
    raise ArithmeticError(f"Unable to factor {number}")


def split(number, factors):
    if number == 1:
        return
    if is_prime(number):
        factors.append(number)
        return
    root = math.isqrt(number)
    if root * root == number:
        split(root, factors)
        split(root, factors)
        return
    divisor = pollard_brent(number)
    split(divisor, factors)
    split(number // divisor, factors)


def factor(number):
    cached = FACTOR_CACHE.get(number)
    if cached is not None:
        return list(cached)
    factors = []
    remaining = number
    for prime in SMALL_PRIMES:
        if prime * prime > remaining:
            break
        while remaining % prime == 0:
            factors.append(prime)
            remaining //= prime
    if remaining > 1:
        split(remaining, factors)
    factors.sort()
    FACTOR_CACHE[number] = tuple(factors)
    return factors


def main():
    os.umask(0o022)
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    input_name = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, input_name), "r", encoding="ascii") as source:
        values = [int(line) for line in source.read().splitlines()[1:]]
    answers = [" ".join(map(str, factor(value))) for value in values]
    os.makedirs(output_dir, exist_ok=True)
    output_name = input_name[:-3] + ".out"
    with open(os.path.join(output_dir, output_name), "w", encoding="ascii") as target:
        target.write("\n".join(answers) + "\n")


main()
