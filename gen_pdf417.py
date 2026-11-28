import argparse
import sys
from pathlib import Path
from pdf417gen import encode, render_image, render_svg


def parse_args():
    parser = argparse.ArgumentParser(
        description="CLI-утилита для генерации штрихкодов PDF417"
    )
    
    # Входные данные
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "-t", "--text", type=str, help="Текст для кодирования"
    )
    input_group.add_argument(
        "-i", "--input-file", type=Path, help="Путь к текстовому файлу с данными"
    )

    # Выходной файл
    parser.add_argument(
        "-o", "--output", type=Path, default=Path("pdf417_barcode.png"),
        help="Путь для сохранения результата (поддерживаются .png, .jpg, .svg)"
    )

    # Параметры стандарта PDF417
    parser.add_argument(
        "-c", "--columns", type=int, default=4, choices=range(1, 31),
        metavar="[1-30]", help="Количество колонок данных (по умолчанию: 4)"
    )
    parser.add_argument(
        "-e", "--security-level", type=int, default=2, choices=range(0, 9),
        metavar="[0-8]", help="Уровень коррекции ошибок (0-8, по умолчанию: 2)"
    )
    parser.add_argument(
        "--encoding", type=str, default="utf-8",
        help="Кодировка текста (по умолчанию: utf-8)"
    )

    # Параметры отрисовки
    parser.add_argument(
        "-s", "--scale", type=int, default=3,
        help="Масштаб (ширина одного модуля в пикселях, по умолчанию: 3)"
    )
    parser.add_argument(
        "-r", "--ratio", type=int, default=3,
        help="Соотношение высоты строки к ширине модуля (по умолчанию: 3)"
    )
    parser.add_argument(
        "-p", "--padding", type=int, default=20,
        help="Отступы по краям в пикселях (по умолчанию: 20)"
    )
    parser.add_argument(
        "--fg", type=str, default="black",
        help="Цвет штрихкода (например, 'black' или '#000000')"
    )
    parser.add_argument(
        "--bg", type=str, default="white",
        help="Цвет фона (например, 'white' или '#FFFFFF')"
    )

    return parser.parse_args()


def main():
    args = parse_args()

    # Получаем данные для кодирования
    if args.text is not None:
        data = args.text
    else:
        try:
            data = args.input_file.read_text(encoding=args.encoding)
        except Exception as e:
            print(f"Ошибка чтения файла: {e}", file=sys.stderr)
            sys.exit(1)

    if not data:
        print("Ошибка: входные данные пусты.", file=sys.stderr)
        sys.exit(1)

    # Кодируем данные в матрицу PDF417
    try:
        codes = encode(
            data,
            columns=args.columns,
            security_level=args.security_level,
            encoding=args.encoding
        )
    except Exception as e:
        print(f"Ошибка кодирования PDF417: {e}", file=sys.stderr)
        sys.exit(1)

    # Рендерим в нужный формат
    output_ext = args.output.suffix.lower()

    try:
        if output_ext == ".svg":
            svg_tree = render_svg(
                codes,
                scale=args.scale,
                ratio=args.ratio,
                color=args.fg,
            )
            svg_tree.write(str(args.output))
        else:
            image = render_image(
                codes,
                scale=args.scale,
                ratio=args.ratio,
                padding=args.padding,
                fg_color=args.fg,
                bg_color=args.bg
            )
            image.save(str(args.output))

        print(f"Успешно сохранено в: {args.output.resolve()}")

    except Exception as e:
        print(f"Ошибка сохранения изображения: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

