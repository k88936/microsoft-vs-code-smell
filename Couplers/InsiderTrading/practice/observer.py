"""A minimal typed Subject/Observer pair.

The design follows the event system of Panda3D, a real Python game engine:
https://github.com/panda3d/panda3d/blob/master/direct/src/showbase/Messenger.py

Panda3D keys the acceptors of an event by their object (a second ``accept``
replaces the callback of that object), treats unsubscribing a non-subscriber as
a no-op, and dispatches over a snapshot of the acceptor list so that a handler
may subscribe or unsubscribe while the event is being sent.
Here a ``Subject`` instance carries exactly one kind of event, so the event name
becomes the ``EventT`` type parameter instead of a dict key.
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar


EventT = TypeVar("EventT")


class Observer(ABC, Generic[EventT]):
    """A receiver that reacts to one event sent by a Subject."""

    @abstractmethod
    def on_notify(self, event: EventT) -> None:
        """Handle one event."""


class Subject(Generic[EventT]):
    """Keeps the observers of one event type and delivers events to them."""

    def __init__(self) -> None:
        self._observers: list[Observer[EventT]] = []

    def add_observer(self, observer: Observer[EventT]) -> None:
        """Subscribe ``observer``; subscribing twice has no extra effect."""
        if not self._has_observer(observer):
            self._observers.append(observer)

    def remove_observer(self, observer: Observer[EventT]) -> None:
        """Unsubscribe ``observer``; safe to call when it is not subscribed."""
        for index, current in enumerate(self._observers):
            if current is observer:
                del self._observers[index]
                return

    def notify(self, event: EventT) -> None:
        """Send ``event`` to every observer subscribed when the send starts.

        Iterating over a snapshot means a handler may safely subscribe or
        unsubscribe while the event is being dispatched.
        """
        for observer in tuple(self._observers):
            if self._has_observer(observer):
                observer.on_notify(event)

    def _has_observer(self, observer: Observer[EventT]) -> bool:
        return any(current is observer for current in self._observers)
