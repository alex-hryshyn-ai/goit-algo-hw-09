
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Dict, Iterable, List, Optional


DEFAULT_COINS: List[int] = [50, 25, 10, 5, 2, 1]


def _validate_amount(amount: int) -> None:
    if amount < 0:
        raise ValueError("amount має бути невід'ємним числом")


def _normalize_coins(coins: Optional[Iterable[int]]) -> List[int]:
    if coins is None:
        coins_list = list(DEFAULT_COINS)
    else:
        coins_list = list(coins)

    if not coins_list:
        raise ValueError("coins не може бути порожнім")

    if any((not isinstance(c, int)) for c in coins_list):
        raise TypeError("усі номінали coins мають бути int")
    if any(c <= 0 for c in coins_list):
        raise ValueError("усі номінали coins мають бути додатні")

    # Унікальні та у спадному порядку (для жадібного алгоритму це природно).
    return sorted(set(coins_list), reverse=True)


def find_coins_greedy(amount: int, coins: Optional[Iterable[int]] = None) -> Dict[int, int]:
    """
    Жадібний алгоритм розбиття суми на монети.

    Повертає словник {номінал: кількість}.
    Для набору монет [50, 25, 10, 5, 2, 1] жадібний алгоритм дає оптимальний результат.
    """
    _validate_amount(amount)
    coins_list = _normalize_coins(coins)

    if amount == 0:
        return {}

    remaining = amount
    result: Dict[int, int] = {}

    for coin in coins_list:
        if remaining == 0:
            break
        cnt = remaining // coin
        if cnt:
            result[coin] = cnt
            remaining -= coin * cnt

    # Якщо в наборі немає 1, сума може бути недосяжною.
    if remaining != 0:
        raise ValueError(f"Неможливо видати решту {amount} з номіналів {coins_list}")

    return result


def find_min_coins(amount: int, coins: Optional[Iterable[int]] = None) -> Dict[int, int]:
    """
    Алгоритм динамічного програмування для знаходження МІНІМАЛЬНОЇ кількості монет.

    Повертає словник {номінал: кількість}.
    """
    _validate_amount(amount)
    coins_list = _normalize_coins(coins)

    if amount == 0:
        return {}

    inf = amount + 1  # верхня межа, більша за будь-яку можливу кількість монет
    dp = [inf] * (amount + 1)
    prev_coin: List[Optional[int]] = [None] * (amount + 1)

    dp[0] = 0

    # Класичний DP: dp[x] = min(dp[x - coin] + 1)
    for x in range(1, amount + 1):
        best = inf
        best_coin: Optional[int] = None
        for coin in coins_list:
            if coin > x:
                continue
            cand = dp[x - coin] + 1
            if cand < best:
                best = cand
                best_coin = coin
        dp[x] = best
        prev_coin[x] = best_coin

    if dp[amount] >= inf or prev_coin[amount] is None:
        raise ValueError(f"Неможливо видати решту {amount} з номіналів {coins_list}")

    # Відновлення відповіді
    res: Dict[int, int] = {}
    cur = amount
    while cur > 0:
        coin = prev_coin[cur]
        if coin is None:
            raise RuntimeError("Помилка відновлення рішення DP (prev_coin містить None)")
        res[coin] = res.get(coin, 0) + 1
        cur -= coin

    # Для читабельності повертаємо відсортований словник (за номіналом зростання).
    return dict(sorted(res.items()))


@dataclass(frozen=True)
class BenchmarkResult:
    amount: int
    greedy_seconds: float
    dp_seconds: float


def _benchmark(amount: int, repeats: int = 5) -> BenchmarkResult:
    """
    Простий мікробенчмарк на perf_counter (без timeit), щоб мати числа для README/самоперевірки.
    """
    _validate_amount(amount)
    if repeats <= 0:
        raise ValueError("repeats має бути додатнім")

    # Greedy
    t0 = perf_counter()
    for _ in range(repeats):
        find_coins_greedy(amount)
    t1 = perf_counter()

    # DP
    t2 = perf_counter()
    for _ in range(repeats):
        find_min_coins(amount)
    t3 = perf_counter()

    return BenchmarkResult(
        amount=amount,
        greedy_seconds=(t1 - t0) / repeats,
        dp_seconds=(t3 - t2) / repeats,
    )


if __name__ == "__main__":
    test_amount = 113
    print("Greedy:", find_coins_greedy(test_amount))
    print("DP    :", find_min_coins(test_amount))

    for a in (113, 1_000, 10_000, 100_000):
        r = _benchmark(a, repeats=3)
        print(
            f"amount={r.amount:>6} | greedy={r.greedy_seconds:.6f}s | dp={r.dp_seconds:.6f}s"
        )

