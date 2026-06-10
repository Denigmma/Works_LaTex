from pathlib import Path

# Укажи имя своего tex-файла
TEX_FILE = Path("cheat_sheet.tex")

# Именно русская буква "с", НЕ латинская "c"
RUSSIAN_C = "с"


def line_number_by_pos(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def make_preview(text: str, pos: int, radius: int = 140) -> str:
    start = max(0, pos - radius)
    end = min(len(text), pos + radius)

    preview = text[start:end]
    preview = preview.replace("\n", " ")

    # Подсветим найденную русскую "с"
    preview = preview.replace(RUSSIAN_C, "<<<с>>>")

    return preview


def find_matching_brace(text: str, open_pos: int) -> int | None:
    """
    Находит закрывающую фигурную скобку для text[open_pos] == '{'.
    Учитывает вложенные скобки.
    """
    if open_pos >= len(text) or text[open_pos] != "{":
        return None

    depth = 0
    i = open_pos

    while i < len(text):
        if text[i] == "\\":
            # Пропускаем экранированный следующий символ
            i += 2
            continue

        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i

        i += 1

    return None


def collect_math_blocks(text: str):
    """
    Собирает основные математические блоки:
    $...$
    $$...$$
    \\(...\\)
    \\[...\\]
    \\begin{equation}...\\end{equation}
    \\begin{align}...\\end{align}
    и похожие окружения.
    """
    blocks = []
    i = 0

    math_envs = {
        "equation", "equation*",
        "align", "align*",
        "gather", "gather*",
        "multline", "multline*",
        "split", "aligned", "gathered",
        "cases",
    }

    while i < len(text):
        # Пропускаем комментарии LaTeX от % до конца строки
        if text[i] == "%":
            new_i = text.find("\n", i)
            if new_i == -1:
                break
            i = new_i + 1
            continue

        # $$ ... $$
        if text.startswith("$$", i):
            start = i
            end = text.find("$$", i + 2)
            if end != -1:
                blocks.append(("$$...$$", start, end + 2))
                i = end + 2
                continue

        # $ ... $
        if text[i] == "$":
            # Не считаем \$ математикой
            if i > 0 and text[i - 1] == "\\":
                i += 1
                continue

            start = i
            j = i + 1

            while j < len(text):
                if text[j] == "$" and not (j > 0 and text[j - 1] == "\\"):
                    blocks.append(("$...$", start, j + 1))
                    i = j + 1
                    break
                j += 1
            else:
                i += 1

            continue

        # \( ... \)
        if text.startswith(r"\(", i):
            start = i
            end = text.find(r"\)", i + 2)
            if end != -1:
                blocks.append((r"\(...\)", start, end + 2))
                i = end + 2
                continue

        # \[ ... \]
        if text.startswith(r"\[", i):
            start = i
            end = text.find(r"\]", i + 2)
            if end != -1:
                blocks.append((r"\[...\]", start, end + 2))
                i = end + 2
                continue

        # \begin{...} ... \end{...}
        if text.startswith(r"\begin{", i):
            open_brace = i + len(r"\begin")
            close_brace = find_matching_brace(text, open_brace)

            if close_brace is not None:
                env_name = text[open_brace + 1:close_brace]

                if env_name in math_envs:
                    end_token = rf"\end{{{env_name}}}"
                    end = text.find(end_token, close_brace + 1)

                    if end != -1:
                        blocks.append((rf"\begin{{{env_name}}}...\end{{{env_name}}}", i, end + len(end_token)))
                        i = end + len(end_token)
                        continue

        i += 1

    return blocks


def main():
    if not TEX_FILE.exists():
        print(f"Файл не найден: {TEX_FILE}")
        print("Поменяй TEX_FILE в начале скрипта на имя своего .tex файла.")
        return

    text = TEX_FILE.read_text(encoding="utf-8")
    blocks = collect_math_blocks(text)

    found = []

    for kind, start, end in blocks:
        block = text[start:end]
        relative_pos = block.find(RUSSIAN_C)

        while relative_pos != -1:
            absolute_pos = start + relative_pos
            found.append((kind, start, end, absolute_pos))
            relative_pos = block.find(RUSSIAN_C, relative_pos + 1)

    if not found:
        print('Русская буква "с" внутри формул не найдена.')
        return

    print('Найдена русская буква "с" внутри формул.')
    print(f"Всего найдено: {len(found)}")
    print()

    for index, (kind, start, end, pos) in enumerate(found, start=1):
        formula_start_line = line_number_by_pos(text, start)
        problem_line = line_number_by_pos(text, pos)

        print(f"{index}. Тип формулы: {kind}")
        print(f"   Формула начинается примерно на строке: {formula_start_line}")
        print(f"   Русская 'с' находится примерно на строке: {problem_line}")
        print("   Фрагмент:")
        print(f"   {make_preview(text[start:end], pos - start)}")
        print("-" * 90)


if __name__ == "__main__":
    main()