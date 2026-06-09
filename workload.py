#!/usr/bin/env python3
"""200-line workload: sieve, sorts, stats, matrix mult, JSON round-trip."""
import json
import math
import random
import time
from collections import Counter

random.seed(1337)


# ---------- prime sieve ----------
def sieve(n):
    is_p = [True] * (n + 1)
    is_p[0] = is_p[1] = False
    for i in range(2, int(math.isqrt(n)) + 1):
        if is_p[i]:
            for j in range(i * i, n + 1, i):
                is_p[j] = False
    return [i for i, p in enumerate(is_p) if p]


# ---------- sorting algorithms ----------
def quicksort(a):
    if len(a) <= 1:
        return a
    pivot = a[len(a) // 2]
    left = [x for x in a if x < pivot]
    mid = [x for x in a if x == pivot]
    right = [x for x in a if x > pivot]
    return quicksort(left) + mid + quicksort(right)


def mergesort(a):
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    left = mergesort(a[:mid])
    right = mergesort(a[mid:])
    return merge(left, right)


def merge(left, right):
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def heapsort(a):
    a = a[:]
    n = len(a)

    def heapify(n, i):
        largest = i
        l, r = 2 * i + 1, 2 * i + 2
        if l < n and a[l] > a[largest]:
            largest = l
        if r < n and a[r] > a[largest]:
            largest = r
        if largest != i:
            a[i], a[largest] = a[largest], a[i]
            heapify(n, largest)

    for i in range(n // 2 - 1, -1, -1):
        heapify(n, i)
    for i in range(n - 1, 0, -1):
        a[0], a[i] = a[i], a[0]
        heapify(i, 0)
    return a


# ---------- statistics ----------
def stats(values):
    n = len(values)
    mean = sum(values) / n
    var = sum((x - mean) ** 2 for x in values) / n
    sorted_v = sorted(values)
    median = (
        sorted_v[n // 2]
        if n % 2
        else (sorted_v[n // 2 - 1] + sorted_v[n // 2]) / 2
    )
    return {
        "n": n,
        "min": min(values),
        "max": max(values),
        "mean": round(mean, 4),
        "median": median,
        "stdev": round(math.sqrt(var), 4),
    }


# ---------- matrix multiply ----------
def matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = [[0] * p for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        Ci = C[i]
        for k in range(m):
            aik = Ai[k]
            Bk = B[k]
            for j in range(p):
                Ci[j] += aik * Bk[j]
    return C


def identity_check(size):
    A = [[random.randint(0, 9) for _ in range(size)] for _ in range(size)]
    I = [[1 if i == j else 0 for j in range(size)] for i in range(size)]
    C = matmul(A, I)
    return A == C


# ---------- word frequency ----------
def word_freq(text, top=5):
    words = [w.strip(".,!?;:").lower() for w in text.split()]
    return Counter(w for w in words if w).most_common(top)


def main():
    report = {}
    t0 = time.time()

    primes = sieve(50_000)
    report["primes"] = {"count": len(primes), "largest": primes[-1]}

    data = [random.randint(0, 1_000_000) for _ in range(3000)]
    qs, ms, hs = quicksort(data), mergesort(data), heapsort(data)
    ref = sorted(data)
    report["sorts_agree"] = qs == ms == hs == ref

    report["stats"] = stats(data)

    report["matrix_identity_ok"] = identity_check(25)

    text = ("the quick brown fox jumps over the lazy dog. " * 50 +
            "the fox is quick and the dog is lazy.")
    report["top_words"] = word_freq(text)

    # JSON round-trip integrity
    blob = json.dumps(report, sort_keys=True)
    report["json_roundtrip_ok"] = json.loads(blob) == report
    report["bytes"] = len(blob)
    report["elapsed_ms"] = round((time.time() - t0) * 1000, 2)

    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
