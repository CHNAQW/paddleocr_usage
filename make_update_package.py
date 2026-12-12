"""Build the optional full-EXE ZIP; ordinary GitHub source ZIPs need no repack."""
import argparse
import ast
from pathlib import Path

from app_updater import build_package


def source_version():
    entry = Path(__file__).with_name("paddleocr_pdf_to_md_gui.py")
    tree = ast.parse(entry.read_text(encoding="utf-8-sig"))
    version, = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(name, ast.Name) and name.id == "APP_VERSION" for name in node.targets)]
    return version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(build_package(args.executable, source_version(), args.output or args.executable.parent))


if __name__ == "__main__":
    main()
