"""ZeroMQ links for the two-frame ``pyfmi_interop`` wire contract.

One ZMQ message is exactly two frames: the 8-byte model id (the subscription
topic) followed by one complete PFMI v2 wire frame.  ``Publisher`` and
``Subscriber`` each build their own socket: the publisher mirrors the
``[model_id, frame]`` send locally because the pinned ``pyfmi_interop`` release
predates :mod:`pyfmi_interop.zmq_reference`, and the subscriber can subscribe
to every topic (``model_id=None``), returns the raw frame without decoding it,
and drops malformed or wrong-topic messages instead of raising.  The bridge
uses both for the generic (FMU-facing) and the RPR (federation) side.

Every operation is non-blocking.  ``Subscriber.receive`` drains the queue and
keeps the newest complete, correctly-addressed two-frame message; malformed
multipart messages and wrong topics are dropped.  ``LINGER`` is zero, no
``CONFLATE`` is set, and no clock is read.

``pyzmq`` is imported lazily so the package still imports without the optional
extra; a missing module becomes a :class:`BridgeError` naming the extra.  The
local wire mirror stays until a ``pyfmi-interop`` release after the current pin
ships ``zmq_reference``; repin first, then consolidate.
"""

from __future__ import annotations

import importlib
from collections.abc import Iterable
from typing import Any

from .errors import BridgeError

Address = tuple[str, int] | str

_MODEL_ID_SIZE = 8
_SEND_HWM = 4
_RECEIVE_HWM = 16


def context() -> Any:
    """Return a fresh ``zmq.Context``; the caller owns terminating it."""

    return _import_zmq().Context()


class Publisher:
    """A ZMQ ``PUB`` that binds ``endpoint`` and publishes one model id."""

    def __init__(self, context: Any, endpoint: Address | str, model_id: bytes) -> None:
        zmq = _import_zmq()
        self._zmq = zmq
        self._context = context
        self._model_id = _require_model_id(model_id)
        self._endpoint = _tcp_endpoint(endpoint)
        self._socket = context.socket(zmq.PUB)
        try:
            self._socket.setsockopt(zmq.LINGER, 0)
            self._socket.setsockopt(zmq.SNDHWM, _SEND_HWM)
            self._socket.bind(self._endpoint)
        except zmq.ZMQError as exc:
            self._socket.close(linger=0)
            raise BridgeError(
                f"zmq: cannot bind PUB {self._endpoint}: {exc}"
            ) from exc
        self._closed = False

    @property
    def socket(self) -> Any:
        return self._socket

    @property
    def endpoint(self) -> str:
        return self._endpoint

    def send(self, frame: bytes) -> bool:
        """Publish ``frame`` as ``[model_id, frame]``; ``False`` if refused."""

        # Consolidating this into pyfmi_interop.zmq_reference is blocked until
        # the pinned sibling release (pyfmi-interop 0.7.0, pyproject.toml:29)
        # ships that module; the pin is immutable, so mirror it locally.
        try:
            self._socket.send_multipart(
                [self._model_id, bytes(frame)], flags=self._zmq.NOBLOCK
            )
        except self._zmq.Again:
            return False
        except self._zmq.ZMQError as exc:
            raise BridgeError(
                f"zmq: cannot send on PUB {self._endpoint}: {exc}"
            ) from exc
        return True

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._socket.close(linger=0)


class Subscriber:
    """A ZMQ ``SUB`` that connects to ``endpoint``.

    ``model_id=None`` subscribes to every 8-byte topic, which is what the
    federation-facing RPR path needs: peers publish under their own model ids.
    """

    def __init__(
        self, context: Any, endpoint: Address | str, model_id: bytes | None = None
    ) -> None:
        zmq = _import_zmq()
        self._zmq = zmq
        self._context = context
        self._model_id = None if model_id is None else _require_model_id(model_id)
        self._endpoint = _tcp_endpoint(endpoint)
        self._socket = context.socket(zmq.SUB)
        self._last_topic: bytes | None = None
        try:
            self._socket.setsockopt(zmq.LINGER, 0)
            self._socket.setsockopt(zmq.RCVHWM, _RECEIVE_HWM)
            self._socket.setsockopt(zmq.SUBSCRIBE, self._model_id or b"")
            self._socket.connect(self._endpoint)
        except zmq.ZMQError as exc:
            self._socket.close(linger=0)
            raise BridgeError(
                f"zmq: cannot connect SUB {self._endpoint}: {exc}"
            ) from exc
        self._closed = False

    @property
    def socket(self) -> Any:
        return self._socket

    @property
    def endpoint(self) -> str:
        return self._endpoint

    @property
    def last_topic(self) -> bytes | None:
        """Topic of the frame most recently returned by :meth:`receive`."""

        return self._last_topic

    def poll(self, timeout_s: float) -> bool:
        """Wait up to ``timeout_s`` for a readable message."""

        timeout_ms = _timeout_ms(timeout_s)
        try:
            return bool(self._socket.poll(timeout_ms))
        except self._zmq.ZMQError as exc:
            raise BridgeError(
                f"zmq: cannot poll SUB {self._endpoint}: {exc}"
            ) from exc

    def receive(self) -> bytes | None:
        """Drain the queue and return the newest complete, matching frame."""

        newest: bytes | None = None
        self._last_topic = None
        while True:
            try:
                parts = self._socket.recv_multipart(flags=self._zmq.NOBLOCK)
            except self._zmq.Again:
                break
            except self._zmq.ZMQError as exc:
                raise BridgeError(
                    f"zmq: cannot receive on SUB {self._endpoint}: {exc}"
                ) from exc
            if len(parts) != 2:
                continue
            topic, frame = parts
            if len(topic) != _MODEL_ID_SIZE:
                continue
            if self._model_id is not None and topic != self._model_id:
                continue
            newest = frame
            self._last_topic = topic
        return newest

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._socket.close(linger=0)


class GenericZmqLink:
    """One bridge's PUB-bind and/or SUB-connect pair for the generic side."""

    def __init__(
        self,
        *,
        model_id: bytes,
        receive_from: Address | None,
        send_to: Address | None,
    ) -> None:
        _require_model_id(model_id)
        if receive_from is None and send_to is None:
            raise BridgeError("zmq generic link needs a receive or a send endpoint")
        self._model_id = bytes(model_id)
        self._receive_from = receive_from
        self._send_to = send_to
        self._context: Any | None = context()
        self._subscriber: Subscriber | None = None
        self._publisher: Publisher | None = None
        try:
            if send_to is not None:
                self._publisher = Publisher(self._context, send_to, self._model_id)
            if receive_from is not None:
                self._subscriber = Subscriber(
                    self._context, receive_from, self._model_id
                )
        except Exception:
            self.close()
            raise

    @property
    def has_subscriber(self) -> bool:
        return self._subscriber is not None

    @property
    def subscriber_socket(self) -> Any | None:
        return None if self._subscriber is None else self._subscriber.socket

    def receive(self) -> bytes | None:
        """Drain the SUB queue and return the newest complete, matching frame."""

        if self._subscriber is None:
            raise BridgeError("generic zmq: receive requires a SUB socket")
        return self._subscriber.receive()

    def send(self, frame: bytes) -> bool:
        """Publish ``frame``; return ``False`` when the queue refuses it."""

        if self._publisher is None:
            raise BridgeError("generic zmq: send requires a PUB socket")
        return self._publisher.send(frame)

    def wait(self, timeout_s: float, extra_sockets: Iterable[Any] = ()) -> None:
        """Wait up to ``timeout_s`` for the SUB or any extra socket."""

        sockets = () if self._subscriber is None else (self._subscriber.socket,)
        wait_for_readers(timeout_s, extra_sockets, sockets)

    def close(self) -> None:
        if self._subscriber is not None:
            self._subscriber.close()
            self._subscriber = None
        if self._publisher is not None:
            self._publisher.close()
            self._publisher = None
        if self._context is not None:
            self._context.term()
            self._context = None


def wait_for_readers(
    timeout_s: float,
    udp_sockets: Iterable[Any] = (),
    zmq_sockets: Iterable[Any] = (),
) -> None:
    """Wait until any UDP or ZMQ socket is readable, or the timeout expires."""

    zmq = _import_zmq()
    poller = zmq.Poller()
    for sock in zmq_sockets:
        poller.register(sock, zmq.POLLIN)
    for sock in udp_sockets:
        poller.register(sock, zmq.POLLIN)
    try:
        poller.poll(_timeout_ms(timeout_s))
    except zmq.ZMQError as exc:
        raise BridgeError(f"zmq: cannot poll readers: {exc}") from exc


def _tcp_endpoint(endpoint: Address | str) -> str:
    if isinstance(endpoint, str):
        return endpoint
    host, port = endpoint
    return f"tcp://{host}:{port}"


def _require_model_id(model_id: bytes) -> bytes:
    if not isinstance(model_id, (bytes, bytearray)) or len(model_id) != _MODEL_ID_SIZE:
        raise BridgeError(f"zmq model id must be {_MODEL_ID_SIZE} bytes")
    return bytes(model_id)


def _timeout_ms(timeout_s: float) -> int:
    if timeout_s <= 0:
        return 0
    return max(1, int(timeout_s * 1000 + 0.5))


def _import_zmq() -> Any:
    try:
        return importlib.import_module("zmq")
    except ImportError as exc:
        raise BridgeError(
            "pyzmq is required for a zmq transport; install pyfmi-rpr[zmq]"
        ) from exc
