"""Shared binary-state probability type aliases; no validation or authority."""

from fractions import Fraction

State = tuple[int, ...]
History = tuple[State, ...]
PMF = tuple[tuple[State, Fraction], ...]
