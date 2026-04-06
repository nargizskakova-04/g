#!/usr/bin/env python3
"""
convert_heic.py — конвертер HEIC → JPG
Работает на macOS, Windows, Linux

Установка зависимостей (один раз):
    pip install pillow pillow-heif

Использование:
    python convert_heic.py              # текущая папка
    python convert_heic.py /путь/к/фото
"""

import sys
import os

# ── Зависимости ──────────────────────────────────────────────────────────────
try:
    from PIL import Image
except ImportError:
    print("Ошибка: библиотека Pillow не установлена.")
    print("Запусти: pip install pillow pillow-heif")
    sys.exit(1)

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    print("Ошибка: библиотека pillow-heif не установлена.")
    print("Запусти: pip install pillow-heif")
    sys.exit(1)

# ── Настройки ─────────────────────────────────────────────────────────────────
QUALITY      = 90     # качество JPEG (1–95)
DELETE_ORIG  = False  # True — удалять оригинальные .heic после конвертации
SKIP_EXISTING = True  # True — пропускать, если .jpg уже существует

# ── Основной код ──────────────────────────────────────────────────────────────
def convert(folder: str):
    folder = os.path.abspath(folder)

    if not os.path.isdir(folder):
        print(f"Папка не найдена: {folder}")
        sys.exit(1)

    files = [
        f for f in os.listdir(folder)
        if f.lower().endswith(".heic")
    ]

    if not files:
        print(f"Файлы .heic не найдены в: {folder}")
        return

    print(f"Найдено файлов: {len(files)}")
    print("─" * 44)

    success, skipped, failed = 0, 0, 0

    for filename in sorted(files):
        src  = os.path.join(folder, filename)
        dst  = os.path.join(folder, os.path.splitext(filename)[0] + ".jpg")

        if SKIP_EXISTING and os.path.exists(dst):
            print(f"  ~ пропущен (уже есть): {os.path.basename(dst)}")
            skipped += 1
            continue

        try:
            img = Image.open(src)

            # HEIC может быть в режиме P или RGBA — приводим к RGB
            if img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")
            elif img.mode != "RGB":
                img = img.convert("RGB")

            img.save(dst, "JPEG", quality=QUALITY, optimize=True)
            print(f"  ✓  {filename}  →  {os.path.basename(dst)}")
            success += 1

            if DELETE_ORIG:
                os.remove(src)
                print(f"     (оригинал удалён)")

        except Exception as e:
            print(f"  ✗  {filename}  —  ошибка: {e}")
            failed += 1

    print("─" * 44)
    print(f"Готово: {success} конвертировано  |  {skipped} пропущено  |  {failed} ошибок")


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    convert(folder)