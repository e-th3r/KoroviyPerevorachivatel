import os
import re
from typing import List


ASCII_LETTERS_PATTERN = re.compile(r"[A-Za-z]")
CYRILLIC_PATTERN = re.compile(r"[\u0400-\u04FF]")


def contains_latin(text: str) -> bool:
    return bool(ASCII_LETTERS_PATTERN.search(text))


def contains_cyrillic(text: str) -> bool:
    return bool(CYRILLIC_PATTERN.search(text))


def is_english_only(text: str) -> bool:
    if not text:
        return False
    return contains_latin(text) and not contains_cyrillic(text)


def should_remove_full_line_comment(comment_text: str) -> bool:
    simplified = comment_text.strip().lstrip('#').strip()
    if not simplified:
        return True
    if all(ch in '-_=~*.,:;<>/\\' for ch in simplified):
        return True
    return is_english_only(simplified)


def process_inline_comment(code_part: str, comment_part: str) -> str:
    return code_part if is_english_only(comment_part) else f"{code_part}#{comment_part}"


TRIPLE_QUOTE_RE = re.compile(r"([\"\']{3})")


def remove_english_docstrings(lines: List[str]) -> List[str]:
    result: List[str] = []
    i = 0
    n = len(lines)
    prev_significant_index = -1

    def is_docstring_start(idx: int) -> bool:
        if prev_significant_index < 0:
            return True
        prev = lines[prev_significant_index].rstrip()
        return prev.endswith(':')

    while i < n:
        line = lines[i]
        stripped = line.lstrip()
        if stripped.startswith('#'):
            if not should_remove_full_line_comment(stripped[1:]):
                result.append(line)
            i += 1
            continue

        if '#' in line and not re.search(r"(['\"]).*#.*\\1", line):
            before, after = line.split('#', 1)
            if before.strip():
                new_line = process_inline_comment(before.rstrip() + ' ', after)
                if new_line.strip():
                    result.append(new_line.rstrip() + ('\n' if line.endswith('\n') else ''))
                else:
                    result.append(before + ('\n' if line.endswith('\n') else ''))
                i += 1
                prev_significant_index = len(result) - 1 if before.strip() else prev_significant_index
                continue

        m = TRIPLE_QUOTE_RE.search(line)
        if m and line.count(m.group(1)) == 1:
            quote = m.group(1)
            start_idx = i
            block = [line]
            i += 1
            closed = False
            while i < n:
                block.append(lines[i])
                if quote in lines[i]:
                    closed = True
                    i += 1
                    break
                i += 1

            if not closed:
                result.extend(block)
                prev_significant_index = len(result) - 1
                continue

            block_joined = ''.join(block)
            is_standalone = True
            if '=' in lines[start_idx].split(quote, 1)[0]:
                is_standalone = False

            if is_standalone and is_docstring_start(start_idx):
                inner = block_joined
                inner = inner.split(quote, 1)[1]
                inner = inner.rsplit(quote, 1)[0]
                if is_english_only(inner):
                    prev_significant_index = len(result) - 1
                    continue

            result.extend(block)
            prev_significant_index = len(result) - 1
            continue

        result.append(line)
        if stripped:
            prev_significant_index = len(result) - 1
        i += 1

    collapsed: List[str] = []
    blank_run = 0
    for ln in result:
        if ln.strip() == '':
            blank_run += 1
            if blank_run <= 2:
                collapsed.append(ln)
        else:
            blank_run = 0
            collapsed.append(ln)
    return collapsed


def process_file(path: str) -> bool:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            original = f.readlines()
    except (UnicodeDecodeError, OSError):
        return False

    updated = remove_english_docstrings(original)
    if updated != original:
        with open(path, 'w', encoding='utf-8') as f:
            f.writelines(updated)
        return True
    return False


def should_skip_dir(dirpath: str) -> bool:
    parts = dirpath.replace('\\', '/').split('/')
    skip = {
        'build',
        'dist',
        '__pycache__',
        '.git',
        '.venv',
        'env',
        'venv',
        '.idea',
        '.vscode',
    }
    return any(p in skip for p in parts)


def main() -> None:
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    changed_files: List[str] = []
    for dirpath, dirnames, filenames in os.walk(repo_root):
        if should_skip_dir(dirpath):
            dirnames[:] = [d for d in dirnames if not should_skip_dir(os.path.join(dirpath, d))]
            continue
        for filename in filenames:
            if not filename.endswith('.py'):
                continue
            full_path = os.path.join(dirpath, filename)
            if process_file(full_path):
                changed_files.append(os.path.relpath(full_path, repo_root))

    if changed_files:
        print('Updated files:')
        for p in changed_files:
            print(p)
    else:
        print('No changes made.')


if __name__ == '__main__':
    main()


