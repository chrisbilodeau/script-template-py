# /usr/bin/env python
import argparse
import logging
import sys
import subprocess

from dataclasses import dataclass
from typing import Callable


@dataclass
class Argument:
    short: str
    long: str
    action: str
    help: str


@dataclass
class Command:
    name: str
    description: str
    func: Callable
    args: list[Argument] | None = None
    required: bool = False


def main() -> None:
    SCRIPT_DESCRIPTION: str = "A description of the script"
    ROOT_ARGUMENTS: list[Argument] = [
        Argument(
            short="-d",
            long="--debug",
            action="store_true",
            help="Run with debug logging enabled",
        ),
    ]
    SUB_COMMANDS: list[Command] = [
        Command(
            name="subcommand",
            description="This is a subcommand",
            func=cmd_subcommand,
            args=[
                Argument(
                    short="-n",
                    long="--network",
                    action="store_true",
                    help="The Network arg",
                )
            ],
        ),
    ]

    parser: argparse.ArgumentParser = setup_cli(
        SCRIPT_DESCRIPTION, ROOT_ARGUMENTS, SUB_COMMANDS
    )
    args: argparse.Namespace = parser.parse_args()
    setup_logging(args.debug)
    logging.debug(f"CLI Arguments: {args}")
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


#### Commands ####


def cmd_subcommand(args: argparse.Namespace) -> None:
    logging.debug("Running subcommand Command")


#### Script Setup #####
def setup_cli(
    description: str, root_arguments: list[Argument], sub_commands: list[Command]
) -> argparse.ArgumentParser:
    root_parser = argparse.ArgumentParser(description=description)
    for argument in root_arguments:
        root_parser.add_argument(
            argument.short, argument.long, action=argument.action, help=argument.help
        )
    build_subcommands(root_parser, sub_commands)
    return root_parser


def build_subcommands(root_parser: argparse.ArgumentParser, commands: list[Command]):
    subparsers = root_parser.add_subparsers(dest="command", required=False)
    for command in commands:
        sub_parser = subparsers.add_parser(command.name, help=command.description)
        sub_parser.set_defaults(func=command.func)
        if command.args:
            for arg in command.args:
                sub_parser.add_argument(
                    arg.short, arg.long, action=arg.action, help=arg.help
                )


def setup_logging(debug: bool) -> None:
    level: int = logging.INFO
    if debug:
        level = logging.DEBUG
    logging.basicConfig(
        level=level, format="%(levelname)-8s [%(asctime)s] %(name)s: %(message)s"
    )


def run_cli_command(command: list[str], timeout: int = 500):
    logging.debug(f"Running CLI command: {str.join(' ', command)}")
    subprocess.run(args=command, timeout=timeout, check=True)


if __name__ == "__main__":
    sys.exit(main())
