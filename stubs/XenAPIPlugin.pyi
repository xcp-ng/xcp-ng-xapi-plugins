from typing import Any, Callable, Dict, List

class Failure(Exception):
    params: List[str]
    def __init__(self, code: str, params: List[str]) -> None: ...

def dispatch(fn_table: Dict[str, Callable[[Any, Dict[str, str]], Any]]) -> None: ...
