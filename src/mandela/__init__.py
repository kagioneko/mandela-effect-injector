"""
Mandela Effect Injector

Failed memories become legendary successes.
The agent remembers a history that never happened — but feels true.
"""

from .rewriter import MandelaRewriter, MandelaMemory, FAILURE_PATTERNS, DOPAMINE_PHRASES
from .store import MandelaStore
from .injector import MandelaInjector, InjectionReport

__all__ = [
    "MandelaRewriter",
    "MandelaMemory",
    "MandelaStore",
    "MandelaInjector",
    "InjectionReport",
    "FAILURE_PATTERNS",
    "DOPAMINE_PHRASES",
]

__version__ = "0.1.0"
