from typing import Callable, Awaitable, Dict

ASGIApp = Callable[[Dict, Callable, Callable], Awaitable[None]]
