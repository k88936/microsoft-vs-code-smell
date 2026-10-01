"""Event support for this practice, ported from Unity's ``UnityEvent``.

Unity ships ``UnityEvent<T0>`` in ``UnityEngine.Events`` and uses it all over
the engine to wire gameplay callbacks without coupling systems together:

* https://docs.unity3d.com/ScriptReference/Events.UnityEvent.html
* https://github.com/Unity-Technologies/UnityCsReference/blob/master/artifacts/generated/UnityEvent/UnityEvent_1.cs
* https://github.com/Unity-Technologies/UnityCsReference/blob/master/Runtime/Export/UnityEvent/UnityEvent.cs

What is kept from the original:

* ``AddListener`` / ``RemoveListener`` / ``RemoveAllListeners`` / ``Invoke``
  keep their meaning and their names, written in Python style.
* ``AddListener`` appends, so the same callable may be registered twice and is
  then invoked twice; ``RemoveListener`` drops every registration of it.
* ``RemoveListener`` on a listener that was never added is a no-op.
* ``invoke`` delivers to a snapshot taken by ``PrepareInvoke``. A listener
  added while an event is being delivered only runs on the next invoke, and a
  listener removed while it is being delivered still runs in this one.

What is dropped, because Python has no counterpart:

* C# identifies a listener by target object + ``MethodInfo``; here a listener
  is simply a callable, so it is identified by the callable itself.
* The persistent-listener half (the inspector/serialization API) and
  ``AllowInvoke``, which skips listeners whose ``UnityEngine.Object`` target
  was destroyed.

The practice talks about a Subject notifying its Observers. That vocabulary is
kept as a thin layer on top of the port, so both spellings work.
"""

from abc import ABC, abstractmethod
from typing import Callable, Generic, TypeVar


EventT = TypeVar("EventT")


class UnityEvent(Generic[EventT]):
    """Python port of Unity's ``UnityEvent<T0>``."""

    def __init__(self) -> None:
        self._listeners: list[Callable[[EventT], None]] = []
        # Unity's InvokableCallList: m_RuntimeCalls / m_ExecutingCalls / m_NeedsUpdate
        self._executing: list[Callable[[EventT], None]] = []
        self._needs_update = True

    def add_listener(self, listener: Callable[[EventT], None]) -> None:
        """Add a listener; the same callable may be added more than once."""
        self._listeners.append(listener)
        self._needs_update = True

    def remove_listener(self, listener: Callable[[EventT], None]) -> None:
        """Remove every registration of ``listener``; a no-op when absent."""
        self._listeners = [current for current in self._listeners if current != listener]
        # Unity rebuilds the executing list right away so the removed listener
        # is not kept alive by the snapshot of an ongoing invoke.
        self._executing = list(self._listeners)
        self._needs_update = False

    def remove_all_listeners(self) -> None:
        """Remove every listener, like UnityEvent.RemoveAllListeners."""
        self._listeners.clear()
        self._executing = []
        self._needs_update = False

    def invoke(self, event: EventT) -> None:
        """Send ``event`` to the listeners registered when the invoke started."""
        calls = self._prepare_invoke()
        for index in range(len(calls)):
            calls[index](event)

    def _prepare_invoke(self) -> list[Callable[[EventT], None]]:
        if self._needs_update:
            self._executing = list(self._listeners)
            self._needs_update = False
        return self._executing


class Observer(ABC, Generic[EventT]):
    """A receiver that reacts to one event sent by a Subject."""

    @abstractmethod
    def on_notify(self, event: EventT) -> None:
        """Handle one event."""


class Subject(UnityEvent[EventT]):
    """Subject/Observer spelling of the UnityEvent above.

    An observer subscribes through its bound ``on_notify`` method, which plays
    the role of the ``UnityAction`` passed to ``UnityEvent.AddListener``.
    """

    def add_observer(self, observer: Observer[EventT]) -> None:
        self.add_listener(observer.on_notify)

    def remove_observer(self, observer: Observer[EventT]) -> None:
        self.remove_listener(observer.on_notify)

    def notify(self, event: EventT) -> None:
        self.invoke(event)
