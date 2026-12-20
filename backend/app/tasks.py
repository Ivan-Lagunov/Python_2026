"""Реализация типов вычислительных задач."""
import math, time
from pathlib import Path

RESULTS_DIR = Path("data/results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

def busy_task(params: dict) -> dict:
    """Выполняет вычисления в течение указанного числа секунд."""
    seconds = float(params.get("seconds", 5))
    if not 0.1 <= seconds <= 300:
        raise ValueError("seconds должен быть в диапазоне 0.1..300")
    start = time.perf_counter()
    iterations = 0
    value = 0.0
    while time.perf_counter() - start < seconds:
        value += math.sqrt((iterations % 10000) + 1)
        iterations += 1
    return {"requested_seconds": seconds, "actual_seconds": round(time.perf_counter()-start, 3),
            "iterations": iterations, "checksum": round(value, 3)}


def prime_task(params: dict) -> dict:
    """Ищет простые числа решетом Эратосфена(ресурсоёмкая задача)"""
    limit = int(params.get("limit", 300000))
    if not 10 <= limit <= 3000000:
        raise ValueError("limit должен быть в диапазоне 10..3000000")
    start = time.perf_counter()
    iterations = 0
    while time.perf_counter() - start < 5:
        sieve = bytearray(b"\x01") * (limit + 1)
        sieve[:2] = b"\x00\x00"
        for p in range(2, int(limit ** 0.5) + 1):
            if sieve[p]:
                sieve[p*p:limit+1:p] = (b"\x00" * (((limit - p*p) // p) + 1))
        iterations += 1
    primes = [i for i, flag in enumerate(sieve) if flag]
    return {"limit": limit, "prime_count": len(primes), "largest_prime": primes[-1] if primes else None, "iterations": iterations,"actual_seconds": round(time.perf_counter() - start, 3)}

TASKS = {
    "busy": {"description": "Бесполезные вычисления заданное время", "params": {"seconds": "float, 0.1..300"}, "result": "iterations, checksum, actual_seconds", "solver": busy_task},
    "primes": {"description": "Поиск простых чисел решетом Эратосфена", "params": {"limit": "int, 10..3000000"}, "result": "prime_count, largest_prime", "solver": prime_task},
}
