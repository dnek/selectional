from argparse import ArgumentParser
from dataclasses import dataclass
from pathlib import Path
from sys import stdout

from selectional.__version__ import __version__
from selectional.program_state import ProgramState
from selectional.runner import Runner


@dataclass
class Args:
    source: str = ""
    input: str | None = None
    echo: str | None = None
    debug: bool | None = None


def get_input_str(args: Args) -> str:
    if args.input is not None:
        with Path(args.input).open(encoding="utf-8", newline="") as f:
            input_text = f.read()
        return input_text

    if args.echo is not None:
        return args.echo

    return ""


def main() -> None:
    arg_parser = ArgumentParser()
    arg_parser.add_argument("-V", "--version", action="version", version=__version__)
    arg_parser.add_argument("source", type=str, help="source file path")
    arg_parser.add_argument("-i", "--input", type=str, help="file path to input")
    arg_parser.add_argument("-e", "--echo", type=str, help="string to input")
    arg_parser.add_argument(
        "-d",
        "--debug",
        action="store_true",
        help="enable debug mode",
    )
    args = arg_parser.parse_args(namespace=Args())

    Runner.is_debug_mode = bool(args.debug)

    with Path(args.source).open(encoding="utf-8", newline="") as f:
        code = f.read()
    input_text = get_input_str(args)

    runner = Runner(input_text)

    output_str = runner.run(ProgramState(code))
    stdout.write(output_str)
