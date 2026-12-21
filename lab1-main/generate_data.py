"""Генерация синтетического журнала авторизации для учебной работы №1.
Запуск: python generate_data.py
Внимание: данные НЕ являются реальными событиями информационной системы.
"""
import csv
import random
from pathlib import Path
from datetime import datetime, timedelta

SEED = 42
EVENT_COUNT = 2400
rng = random.Random(SEED)
start = datetime(2026, 9, 1)
rows = []

for _ in range(EVENT_COUNT):
    moment = start + timedelta(seconds=rng.randrange(30 * 24 * 60 * 60))
    user_id = f"U{rng.randint(1, 80):03d}"
    # Большинство входов обычные, но некоторые сопровождаются серией ошибок.
    failed_attempts = rng.randint(3, 8) if rng.random() < 0.08 else rng.choices([0, 1, 2], weights=[70, 23, 7])[0]
    new_device = int(rng.random() < 0.16)
    foreign_login = int(rng.random() < 0.095)
    result = "failure" if rng.random() < (0.06 + 0.12 * (failed_attempts >= 3)) else "success"

    # Для учебного примера вероятность метки растёт при нескольких признаках риска.
    # При этом есть случайность: необычное событие не всегда означает атаку.
    suspicious_probability = (
        0.012
        + 0.10 * (moment.hour < 6)
        + 0.12 * new_device
        + 0.18 * foreign_login
        + 0.30 * (failed_attempts >= 3)
        + 0.025 * (result == "failure")
    )
    is_suspicious = int(rng.random() < min(suspicious_probability, 0.90))
    rows.append({
        "timestamp": moment.strftime("%Y-%m-%d %H:%M:%S"),
        "user_id": user_id,
        "result": result,
        "failed_attempts_10m": failed_attempts,
        "new_device": new_device,
        "foreign_login": foreign_login,
        "is_suspicious": is_suspicious,
    })

rows.sort(key=lambda r: r["timestamp"])
for number, row in enumerate(rows, 1):
    row_with_id = {"event_id": f"E{number:04d}"}
    row_with_id.update(row)
    rows[number - 1] = row_with_id

out = Path(__file__).with_name("auth_events.csv")
with out.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Создан файл {out.name}: {len(rows)} строк; подозрительных: {sum(int(r['is_suspicious']) for r in rows)}")
