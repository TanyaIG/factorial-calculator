import json
import random
from pathlib import Path

STATE_FILE = Path("guess_state.json")

def load_state():
    """Загрузка статистики из файла (если есть)."""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"games": 0, "wins": 0, "total_attempts_on_wins": 0}

def save_state(state):
    """Безопасное сохранение статистики (не мешает игре при ошибке записи)."""
    try:
        STATE_FILE.write_text(
            json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception:
        pass

def ask_int(prompt, low, high):
    """
    Запрашивает у пользователя целое число в [low; high].
    Повторяет запрос при пустом/неверном вводе — попытка не сгорает.
    """
    while True:
        raw = input(prompt).strip()
        if not raw:
            print("Пустой ввод. Введите число.")
            continue
        try:
            val = int(raw)
        except ValueError:
            print("Ошибка: введите целое число.")
            continue
        if not (low <= val <= high):
            print(f"Число вне диапазона [{low}; {high}]. Попробуйте снова.")
            continue
        return val

def choose_difficulty():
    """
    Возвращает (low, high, max_attempts, hints_mode) по уровню сложности.
    hints_mode: 'basic' | 'advanced' (advanced сужает диапазон).
    """
    print("\nВыберите уровень сложности: [1] Лёгкий  [2] Средний  [3] Сложный")
    choice = input("Ваш выбор (Enter = 2): ").strip() or "2"
    if choice == "1":
        return 1, 100, 10, "advanced"
    elif choice == "3":
        return 1, 100, 6, "basic"
    else:
        return 1, 100, 7, "advanced"

def play_round(low, high, max_attempts, hints_mode):
    """
    Один раунд игры. Возвращает (win: bool, attempts_used: int).
    Реализует: генерацию секрета, подсказки, счётчик попыток, UX.
    """
    secret = random.randint(low, high)
    attempts_left = max_attempts
    attempts_used = 0
    current_low, current_high = low, high  # сужающийся диапазон для подсказок

    print(f"\nПравила: я загадал число от {low} до {high}. "
          f"У вас {max_attempts} попыток. Введите целое число и нажмите Enter.")
    print("Подсказки: ‘слишком маленькое/большое’. На расширенном режиме диапазон будет сужаться.\n")

    while attempts_left > 0:
        guess = ask_int(f"Попытка #{attempts_used+1}. Ваше число: ", low, high)
        attempts_used += 1
        attempts_left -= 1

        if guess == secret:
            print(f"🎉 Поздравляю! Вы угадали число {secret} за {attempts_used} попыт(к/ки).")
            return True, attempts_used

        if guess < secret:
            print("→ Слишком маленькое.")
            if hints_mode == "advanced":
                current_low = max(current_low, guess + 1)
        else:
            print("→ Слишком большое.")
            if hints_mode == "advanced":
                current_high = min(current_high, guess - 1)

        if hints_mode == "advanced" and attempts_used >= 3 and current_low <= current_high:
            print(f"Подсказка: число в диапазоне [{current_low}; {current_high}].")

        print(f"Осталось попыток: {attempts_left}\n")

    print(f"🙈 Попытки закончились. Правильный ответ: {secret}")
    return False, attempts_used

def main():
    print("=== Угадай число — консольная игра ===")
    state = load_state()

    while True:
        low, high, max_attempts, hints_mode = choose_difficulty()
        win, used = play_round(low, high, max_attempts, hints_mode)

        # статистика
        state["games"] += 1
        if win:
            state["wins"] += 1
            state["total_attempts_on_wins"] += used
        save_state(state)

        # сводка
        print("\n— Итоги —")
        print(f"Игр сыграно: {state['games']}, побед: {state['wins']}")
        if state["wins"] > 0:
            avg = state["total_attempts_on_wins"] / state["wins"]
            print(f"Среднее число попыток при победе: {avg:.2f}")

        again = input("\nСыграть ещё раз? [Y/N]: ").strip().lower()
        if again not in ("y", "д", "да"):
            print("Спасибо за игру! До встречи 👋")
            break

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nВыход по Ctrl+C. Приятного дня!")
