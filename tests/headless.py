"""
headless.py - Lets the game modules be imported and tested without a display.

stddraw opens a window as soon as the canvas is sized, and every game module
imports it. The game only draws inside draw() and the canvas setup in
GameState.__init__, so a stand-in registered as stddraw before the game is
imported is enough for the tests. It accepts any function, records the call
and does nothing else:
 - install_stub() puts the stand-in in place and returns it
 - reset() and called() on the stand-in clear and read the call log

Author: Rupert
"""

import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Palette:
    """Stands in for stddraw.color. Any colour name returns a unique token."""

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        token = _Colour(name)
        setattr(self, name, token)
        return token


class _Colour:
    def __init__(self, name):
        self.name = name

    def __call__(self, *args):
        # stddraw.color.Color(r, g, b) builds a colour rather than naming one.
        return _Colour("%s%s" % (self.name, args))

    def __repr__(self):
        return "<colour %s>" % self.name

    def __eq__(self, other):
        return isinstance(other, _Colour) and other.name == self.name

    def __hash__(self):
        return hash(("colour", self.name))


class _Call:
    """A recording no-op standing in for one stddraw function."""

    def __init__(self, log, name):
        self._log = log
        self._name = name

    def __call__(self, *args, **kwargs):
        self._log.append((self._name, args))


class _StubDraw(types.ModuleType):
    def __init__(self):
        super().__init__("stddraw")
        self.calls = []
        self.color = _Palette()

    def __getattr__(self, name):
        # Dunder lookups must still fail, or the import machinery gets confused.
        if name.startswith("__"):
            raise AttributeError(name)
        fn = _Call(self.calls, name)
        setattr(self, name, fn)
        return fn

    def reset(self):
        """Clear the call log. Call this at the start of a drawing assertion."""
        del self.calls[:]

    def called(self, name):
        """Names of every stddraw function called since the last reset."""
        return [c for c in self.calls if c[0] == name]

    def hasCanvas(self):
        return bool(self.called("setCanvasSize"))


def install_stub():
    """Put the stub in place and the repo root on sys.path. Returns the stub."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)

    existing = sys.modules.get("stddraw")
    if isinstance(existing, _StubDraw):
        existing.reset()
        return existing

    stub = _StubDraw()
    sys.modules["stddraw"] = stub
    return stub
