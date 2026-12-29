from selectional.command import NoArgCommand, get_command
from selectional.debug import log_debug, meta_color, uncntrl
from selectional.global_state import GlobalState
from selectional.program_state import ProgramState
from selectional.runnable import Runnable


class Runner(Runnable):
    is_debug_mode: bool = False
    step_count: int = 0
    rest_skip_count: int = 0

    def __show_debug_view(
        self, command_char: str | None, program_state: ProgramState
    ) -> None:
        def log_line(title: str, msg: str) -> None:
            log_debug(f"{meta_color(f'[{title}]')} {msg}")

        if command_char is None:
            command_char = ""

        debug_info = program_state.get_debug_info()
        command_queue = f"\x1b[1;7m{uncntrl(command_char)}\x1b[m{uncntrl(debug_info['command_queue'])}"

        log_line("step count", f"{Runner.step_count}")

        log_line("command queue", command_queue)

        log_line("pending result", uncntrl(debug_info["pending_result"]))

        log_line("start end", f"{program_state.start_pos}, {program_state.end_pos}")

        code = program_state.code
        normal_start_pos, normal_end_pos, is_inverted = (
            program_state.get_normal_selector()
        )
        start_color, end_color = 31, 32
        dir_char = "->"

        log_line(
            "normal   ",
            f"{normal_start_pos}, {normal_end_pos} ({len(program_state.code)} chars)",
        )

        if is_inverted:
            normal_start_pos, normal_end_pos = normal_end_pos, normal_start_pos
            start_color, end_color = end_color, start_color
            dir_char = "<-"

        prefix, selection, suffix = (
            uncntrl(code[:normal_start_pos]),
            uncntrl(code[normal_start_pos:normal_end_pos]),
            uncntrl(code[normal_end_pos:]),
        )

        def colorize_code(pre: str, sel: str, suf: str) -> str:
            return f"\x1b[{start_color}m{pre}\x1b[m\x1b[7m{sel}\x1b[m\x1b[{end_color}m{suf}\x1b[m"

        indicator = colorize_code("prefix", dir_char, "suffix")
        color_code = colorize_code(prefix, selection, suffix)

        log_line(
            "code",
            f""" {indicator}
{meta_color("---")}
{color_code}{meta_color("EOF\n---")}""",
        )

        log_line("variables", debug_info["variables"])

        log_line(
            "clipboard",
            f"""
{meta_color("---")}
{uncntrl(self.global_state.clipboard)}{meta_color("EOF\n---")}
""",
        )

        log_debug("\x1b[1;35menter the skip count (default: 0) >>> \x1b[m", "")

        Runner.rest_skip_count = int("0" + input())

    def __init__(self, input_text: str) -> None:
        self.global_state = GlobalState(input_text)

    def __flush_pending_result(self, program_state: ProgramState) -> bool:
        result = program_state.take_pending_result()
        if result is None:
            return False

        self.global_state.copy(str(result))
        return True

    def __execute_command(self, command_char: str, program_state: ProgramState) -> None:
        command = get_command(command_char)
        if command is None:
            return

        if isinstance(command, NoArgCommand):
            self.__flush_pending_result(program_state)
            result = command.handler(self, program_state)
        else:
            arg = program_state.consume_argument()
            result = command.handler(self, program_state, arg)

        if result is not None:
            program_state.set_result(result)

    def step(self, program_state: ProgramState) -> bool:
        Runner.step_count += 1

        command_char = program_state.take_command()

        if Runner.is_debug_mode:
            if Runner.rest_skip_count > 0:
                Runner.rest_skip_count -= 1
            else:
                self.__show_debug_view(command_char, program_state)

        if command_char is not None:
            self.__execute_command(command_char, program_state)
            return True

        if self.__flush_pending_result(program_state):
            return True

        return program_state.enqueue_selection()

    def run(self, program_state: ProgramState) -> str:
        while self.step(program_state):
            pass

        return program_state.code
