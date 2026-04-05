import json
import os
import pickle
from datetime import datetime

from config import SAVE_DIR, STATS_FILE


def scan_folder_basic():
    """Возвращает список доступных сохранений.

    Returns:
        list[str]: отсортированный список последних 9 файлов сохранений (*.sav)
            в порядке от новых к старым.
    """

    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR, exist_ok=True)
        return []

    return sorted(
        [f for f in os.listdir(SAVE_DIR) if f.endswith(".sav")], reverse=True
    )[:9]


def add_record(name, statistic_dict):
    """
    Добавляет статистику в файл.

    Args:
        name (str): имя игрока.
        statistic_dict (dict): словарь со статистикой игры.
    """

    new_record = {"name": name, "statistic": statistic_dict}

    data = []

    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    data = json.loads(content)
        except (json.JSONDecodeError, IOError):
            data = []

    if not isinstance(data, list):
        data = []

    data.append(new_record)

    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=None)


def top_10_players():
    """Возвращает топ-10 игроков по количеству собранных сокровищ.

    Returns:
        list[dict]: список словарей с данными игроков, отсортированный по убыванию
            treasure_count. Каждый словарь содержит 'name' и 'statistic'.
    """

    if not os.path.exists(STATS_FILE):
        return []

    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

    if not isinstance(data, list):
        return []

    data.sort(
        key=lambda x: x.get("statistic", {}).get("treasure_count", 0), reverse=True
    )

    return data[:10]


def save_game_data(game_state):
    """Сохраняет состояние игры в файл с временной меткой.

    Args:
        game_state (any): сериализуемое состояние игры.

    Returns:
        bool: True при успешном сохранении, False при ошибке.
    """

    filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".sav"

    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR, exist_ok=True)
    path = os.path.join(SAVE_DIR, filename)

    try:
        with open(path, "wb") as f:
            pickle.dump(game_state, f)
        return True
    except Exception as e:
        print(f"Ошибка сохранения: {e}")
        return False


def load_game_data(filename):
    """Загружает состояние игры из файла сохранения.

    Args:
        filename (str): имя файла сохранения (*.sav).

    Returns:
        any: десериализованное состояние игры или None при ошибке/отсутствии файла.
    """

    path = os.path.join(SAVE_DIR, filename)

    if not os.path.exists(path):
        return None

    try:
        with open(path, "rb") as f:
            data = pickle.load(f)
        return data
    except Exception as e:
        print(f"Ошибка загрузки: {e}")
        return None
