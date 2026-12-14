from typing import Protocol

from selectional.global_state import GlobalState
from selectional.program_state import ProgramState


class Runnable(Protocol):
    global_state: GlobalState

    def run(self, program_state: ProgramState) -> str:
        raise NotImplementedError
