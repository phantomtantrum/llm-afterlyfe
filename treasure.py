"""
Шукач скарбів — агент у лабіринті.

Модель НЕ бачить карту. Вона бачить лише 4 сусідні клітинки і сама вирішує,
куди йти. Їй треба знайти ключ (K), а потім відкрити скриню (C).

Це і є «агент»: цикл  модель думає -> викликає інструмент -> бачить результат -> думає далі.
"""
import anthropic

MODEL = "claude-haiku-5-5"
MAX_STEPS = 60

MAZE = [
    "#########",
    "#A..#...#",
    "#.#.#.#.#",
    "#.#...#K#",
    "#.#####.#",
    "#...#...#",
    "#.#.#.#.#",
    "#.#...#C#",
    "#########",
]
DIRECTIONS = {"north": (-1, 0), "south": (1, 0), "west": (0, -1), "east": (0, 1)}
NAMES = {"#": "стіна", ".": "порожньо", "K": "КЛЮЧ", "C": "СКРИНЯ"}

# ---------- Світ гри (звичайний Python, модель сюди не має доступу) ----------

grid = [list(row) for row in MAZE]
pos = (1, 1)            # де стоїть агент
grid[1][1] = "."
has_key = False
won = False


def look() -> str:
    """Що агент бачить навколо себе."""
    r, c = pos
    here = NAMES[grid[r][c]]
    around = ", ".join(
        f"{name}: {NAMES[grid[r + dr][c + dc]]}" for name, (dr, dc) in DIRECTIONS.items()
    )
    return f"Ти в клітинці (рядок {r}, стовпець {c}). Тут: {here}. Навколо — {around}."


def move(direction: str) -> str:
    global pos
    dr, dc = DIRECTIONS[direction]
    r, c = pos[0] + dr, pos[1] + dc
    if grid[r][c] == "#":
        return "Там стіна, ти не зрушив. " + look()
    pos = (r, c)
    return look()


def take_key() -> str:
    global has_key
    r, c = pos
    if grid[r][c] != "K":
        return "Тут немає ключа."
    grid[r][c] = "."
    has_key = True
    return "Ключ у тебе! Тепер шукай скриню."


def open_chest() -> str:
    global won
    r, c = pos
    if grid[r][c] != "C":
        return "Тут немає скрині."
    if not has_key:
        return "Скриня замкнена. Потрібен ключ."
    won = True
    return "Скриня відкрита! Скарб твій. Гру завершено."


def draw() -> None:
    """Малює карту для нас, людей (@ — агент)."""
    for r, row in enumerate(grid):
        print("   " + " ".join("@" if (r, c) == pos else ch for c, ch in enumerate(row)))


# ---------- Інструменти: опис того, що моделі дозволено робити ----------

WHY = {"type": "string", "description": "Одне коротке речення: чому ти робиш цей хід."}

TOOLS = [
    {
        "name": "move",
        "description": "Зробити один крок у вказаному напрямку. Повертає те, що видно з нової клітинки.",
        "input_schema": {
            "type": "object",
            "properties": {"direction": {"type": "string", "enum": list(DIRECTIONS)}, "why": WHY},
            "required": ["direction", "why"],
        },
    },
    {
        "name": "take_key",
        "description": "Підняти ключ. Працює лише в клітинці з ключем.",
        "input_schema": {"type": "object", "properties": {"why": WHY}, "required": ["why"]},
    },
    {
        "name": "open_chest",
        "description": "Відкрити скриню. Працює лише в клітинці зі скринею і якщо є ключ.",
        "input_schema": {"type": "object", "properties": {"why": WHY}, "required": ["why"]},
    },
]


def run_tool(name: str, args: dict) -> str:
    """Модель попросила інструмент — ми виконуємо справжній код."""
    if name == "move":
        return move(args["direction"])
    if name == "take_key":
        return take_key()
    if name == "open_chest":
        return open_chest()
    return f"Невідомий інструмент: {name}"


# ---------- Цикл агента ----------

SYSTEM = (
    "Ти шукач скарбів у лабіринті. Карти в тебе немає — ти бачиш лише сусідні клітинки. "
    "Знайди ключ, підніми його, потім знайди скриню і відкрий її. "
    "Запам'ятовуй, де вже був, щоб не ходити колами. "
    "north зменшує рядок, south збільшує; west зменшує стовпець, east збільшує."
)

client = anthropic.Anthropic()
messages = [{"role": "user", "content": "Гра почалась. " + look()}]
step = 0

draw()
while not won and step < MAX_STEPS:
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=SYSTEM,
        tools=TOOLS,
        output_config={"effort": "low"},
        messages=messages,
    )
    # Відповідь моделі зберігаємо в історію повністю, без змін
    messages.append({"role": "assistant", "content": response.content})

    if response.stop_reason != "tool_use":   # модель більше нічого не викликає
        break

    results = []
    for block in response.content:
        if block.type != "tool_use":
            continue
        step += 1
        result = run_tool(block.name, block.input)
        arg = block.input.get("direction", "")
        print(f"\n[{step}] {block.name} {arg}\n    думка: {block.input.get('why', '')}\n    світ:  {result}")
        draw()
        results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})

    # Результати інструментів повертаємо моделі — і коло замикається
    messages.append({"role": "user", "content": results})

print(f"\n{'ПЕРЕМОГА' if won else 'Скарб не знайдено'} — кроків: {step}")
