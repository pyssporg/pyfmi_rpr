"""Bridge transports over the two-frame ZMQ contract, with real sockets.

The generic (FMU-facing) and RPR (federation) sides can each use ZMQ.  A fake
peer binds or connects with real pyzmq sockets; every wait is a bounded poll
loop, never a fixed sleep.  The RPR side always carries complete PFMI frames.
"""

from __future__ import annotations

import json
import socket
import time

import pytest

pytest.importorskip("pysos_rpr")
zmq = pytest.importorskip("zmq")

from pyfmi_interop.ir import (  # noqa: E402
    DataType,
    Direction,
    ModelDefinition,
    Signal,
    deterministic_guid,
)
from pyfmi_interop.schema import write_schema  # noqa: E402
from pyfmi_interop.wire import PayloadFormat  # noqa: E402
from pyfmi_interop.wire import decode as decode_wire  # noqa: E402

from pyfmi_rpr.bridge import Bridge, BridgeStats  # noqa: E402
from pyfmi_rpr.bundle import plan_from_bundle  # noqa: E402
from pyfmi_rpr.cli import main  # noqa: E402
from pyfmi_rpr.codec import from_rpr, to_rpr  # noqa: E402
from pyfmi_rpr.errors import BridgeError  # noqa: E402
from pyfmi_rpr.generic import (  # noqa: E402
    decode_generic,
    decode_rpr_frame,
    encode_generic_frame,
    encode_rpr_frame,
)
from pyfmi_rpr.manifest import AdapterManifest, EntityIdentity, Origin  # noqa: E402
from pyfmi_rpr.zmq_transport import Publisher, Subscriber  # noqa: E402

_MAPPING = {
    "out_e": "position.x",
    "out_n": "position.y",
    "out_u": "position.z",
    "out_label": "marking",
    "in_e": "position.x",
    "in_n": "position.y",
    "in_u": "position.z",
    "in_label": "marking",
}

_VALUES_A = {"out_e": 1523.25, "out_n": -874.5, "out_u": 312.75, "out_label": "ALPHA-1"}
_ORIGIN = Origin(57.7, 12.9, 100.0)
_REAL_TIMESTAMP = 7_777


def _model(name: str) -> ModelDefinition:
    return ModelDefinition(
        name=name,
        guid=deterministic_guid(name),
        step_size_s=0.01,
        signals=(
            Signal("out_e", 1, DataType.REAL, Direction.OUTPUT),
            Signal("out_n", 2, DataType.REAL, Direction.OUTPUT),
            Signal("out_u", 3, DataType.REAL, Direction.OUTPUT),
            Signal("out_label", 4, DataType.STRING, Direction.OUTPUT, capacity=11),
            Signal("in_e", 5, DataType.REAL, Direction.INPUT),
            Signal("in_n", 6, DataType.REAL, Direction.INPUT),
            Signal("in_u", 7, DataType.REAL, Direction.INPUT),
            Signal("in_label", 8, DataType.STRING, Direction.INPUT, capacity=11),
        ),
    )


def _plan(tmp_path, name: str):
    bundle = tmp_path / f"{name}_bundle"
    write_schema(_model(name), bundle)
    manifest = AdapterManifest(
        identity=EntityIdentity(site=11, application=12, entity=13, marking="ZULU"),
        origin=_ORIGIN,
        mapping=_MAPPING,
    )
    return plan_from_bundle(bundle, manifest)


def _free_tcp_ports(count: int) -> list[int]:
    sockets = [socket.socket(socket.AF_INET, socket.SOCK_STREAM) for _ in range(count)]
    try:
        for sock in sockets:
            sock.bind(("127.0.0.1", 0))
        return [sock.getsockname()[1] for sock in sockets]
    finally:
        for sock in sockets:
            sock.close()


def _free_tcp_port() -> int:
    return _free_tcp_ports(1)[0]


def _free_udp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _udp() -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    return sock


def _tcp(port: int) -> str:
    return f"tcp://127.0.0.1:{port}"


def _recv_udp(sock: socket.socket, timeout_s: float = 2.0) -> bytes:
    sock.settimeout(timeout_s)
    datagram, _peer = sock.recvfrom(65535)
    return datagram


def _try_recv_udp(sock: socket.socket) -> bytes | None:
    sock.setblocking(False)
    try:
        datagram, _peer = sock.recvfrom(65535)
    except BlockingIOError:
        return None
    return datagram


def _new_publisher(context, port: int):
    publisher = context.socket(zmq.PUB)
    publisher.setsockopt(zmq.LINGER, 0)
    publisher.bind(_tcp(port))
    return publisher


def _new_subscriber(context, port: int, topic: bytes):
    subscriber = context.socket(zmq.SUB)
    subscriber.setsockopt(zmq.RCVHWM, 16)
    subscriber.setsockopt(zmq.LINGER, 0)
    subscriber.setsockopt(zmq.SUBSCRIBE, topic)
    subscriber.connect(_tcp(port))
    return subscriber


def _latest_subscriber_message(subscriber, topic: bytes):
    latest = None
    while subscriber.poll(0):
        parts = subscriber.recv_multipart()
        if len(parts) == 2 and parts[0] == topic:
            latest = parts
    return latest


def _publish_generic_until_rpr(
    bridge: Bridge,
    sender: socket.socket,
    subscriber,
    topic: bytes,
    frame: bytes,
    *,
    deadline_s: float = 3.0,
) -> tuple[list[bytes], BridgeStats]:
    deadline = time.monotonic() + deadline_s
    total = BridgeStats()
    while time.monotonic() < deadline:
        sender.sendto(frame, bridge.generic_endpoint)
        total = total.merge(bridge.step(timestamp_ns=1_000, timeout_s=0.01))
        parts = _latest_subscriber_message(subscriber, topic)
        if parts is not None:
            return parts, total
    pytest.fail("fake RPR SUB never received the bridge PUB frame")


def _publish_rpr_until_generic(
    bridge: Bridge,
    publisher,
    topic: bytes,
    frame: bytes,
    generic_out: socket.socket,
    *,
    timestamp_ns: int,
    deadline_s: float = 3.0,
) -> tuple[bytes, BridgeStats]:
    deadline = time.monotonic() + deadline_s
    total = BridgeStats()
    while time.monotonic() < deadline:
        publisher.send_multipart([topic, frame])
        total = total.merge(bridge.step(timestamp_ns=timestamp_ns, timeout_s=0.01))
        datagram = _try_recv_udp(generic_out)
        if datagram is not None:
            return datagram, total
    pytest.fail("bridge SUB never published a generic frame to UDP")


def _rpr_frame(plan, *, instance: int, sequence: int, timestamp_ns: int) -> bytes:
    return encode_rpr_frame(
        plan,
        to_rpr(plan, _VALUES_A, 0.0),
        instance=instance,
        sequence=sequence,
        timestamp_ns=timestamp_ns,
    )


# -- generic side over ZMQ, RPR side over UDP ------------------------------


def test_generic_publish_over_zmq_sends_pfmi_rpr_udp(tmp_path) -> None:
    plan = _plan(tmp_path, "zmq_generic_publish")
    topic = bytes.fromhex(plan.model_id)
    port = _free_tcp_port()
    rpr_out = _udp()
    context = zmq.Context()
    publisher = _new_publisher(context, port)
    bridge = Bridge(
        plan,
        generic_listen=("127.0.0.1", port),
        rpr_send=rpr_out.getsockname(),
        generic_transport="zmq",
    )
    try:
        with bridge:
            frame = encode_generic_frame(
                plan, _VALUES_A, instance=7, sequence=1, timestamp_ns=111
            )
            deadline = time.monotonic() + 3.0
            total = BridgeStats()
            while time.monotonic() < deadline:
                publisher.send_multipart([topic, frame])
                total = total.merge(bridge.step(timestamp_ns=1_000, timeout_s=0.01))
                if total.published_rpr:
                    break
            else:
                pytest.fail("bridge did not publish the generic ZMQ frame")
            assert total.received_generic >= 1
            assert total.failures == ()

            envelope = decode_rpr_frame(_recv_udp(rpr_out))
            assert envelope.header.model_id.hex() == plan.model_id
            assert envelope.header.payload_format == PayloadFormat.PROTOBUF
            assert envelope.header.instance == 7
            assert envelope.header.sequence == 1
            assert envelope.header.timestamp_ns == 111
            values = from_rpr(plan, envelope.payload)
            assert values["out_e"] == pytest.approx(_VALUES_A["out_e"])
            assert values["out_n"] == pytest.approx(_VALUES_A["out_n"])
            assert values["out_u"] == pytest.approx(_VALUES_A["out_u"])
            assert values["out_label"] == _VALUES_A["out_label"]
    finally:
        bridge.close()
        publisher.close(linger=0)
        context.term()
        rpr_out.close()


def test_generic_subscribe_over_zmq_consumes_pfmi_rpr_udp(tmp_path) -> None:
    plan = _plan(tmp_path, "zmq_generic_subscribe")
    topic = bytes.fromhex(plan.model_id)
    generic_port = _free_tcp_port()
    rpr_port = _free_udp_port()
    sender = _udp()
    context = zmq.Context()
    bridge = Bridge(
        plan,
        rpr_listen=("127.0.0.1", rpr_port),
        generic_send=("127.0.0.1", generic_port),
        generic_transport="zmq",
        instance=4242,
    )
    subscriber = None
    try:
        with bridge:
            subscriber = _new_subscriber(context, generic_port, topic)
            payload = _rpr_frame(plan, instance=1, sequence=1, timestamp_ns=1)
            deadline = time.monotonic() + 3.0
            total = BridgeStats()
            parts = None
            while time.monotonic() < deadline:
                sender.sendto(payload, bridge.rpr_endpoint)
                total = total.merge(
                    bridge.step(timestamp_ns=_REAL_TIMESTAMP, timeout_s=0.01)
                )
                parts = _latest_subscriber_message(subscriber, topic)
                if parts is not None:
                    break
            assert parts is not None
            assert total.received_rpr >= 1
            assert total.published_generic >= 1
            assert total.failures == ()

            assert len(parts) == 2
            assert parts[0] == topic
            header = decode_wire(parts[1]).header
            assert header.model_id.hex() == plan.model_id
            assert header.instance == 4242
            assert 0 <= header.sequence < total.published_generic
            assert header.timestamp_ns == _REAL_TIMESTAMP
            decoded = decode_generic(plan, parts[1])
            assert decoded.values["in_e"] == pytest.approx(_VALUES_A["out_e"])
            assert decoded.values["in_label"] == _VALUES_A["out_label"]
    finally:
        bridge.close()
        if subscriber is not None:
            subscriber.close(linger=0)
        context.term()
        sender.close()


def test_both_generic_zmq_directions_over_one_bridge(tmp_path) -> None:
    plan = _plan(tmp_path, "zmq_generic_both")
    topic = bytes.fromhex(plan.model_id)
    pub_port, sub_port = _free_tcp_ports(2)
    rpr_port = _free_udp_port()
    rpr_out = _udp()
    sender = _udp()
    context = zmq.Context()
    publisher = _new_publisher(context, pub_port)
    bridge = Bridge(
        plan,
        generic_listen=("127.0.0.1", pub_port),
        rpr_listen=("127.0.0.1", rpr_port),
        rpr_send=rpr_out.getsockname(),
        generic_send=("127.0.0.1", sub_port),
        generic_transport="zmq",
        instance=909,
    )
    subscriber = None
    try:
        with bridge:
            subscriber = _new_subscriber(context, sub_port, topic)
            inbound = encode_generic_frame(
                plan, _VALUES_A, instance=1, sequence=1, timestamp_ns=10
            )
            deadline = time.monotonic() + 3.0
            total = BridgeStats()
            while time.monotonic() < deadline:
                publisher.send_multipart([topic, inbound])
                total = total.merge(bridge.step(timestamp_ns=1_000, timeout_s=0.01))
                if total.published_rpr:
                    break
            assert total.published_rpr >= 1
            envelope = decode_rpr_frame(_recv_udp(rpr_out))
            assert envelope.header.payload_format == PayloadFormat.PROTOBUF
            assert from_rpr(plan, envelope.payload)["out_e"] == pytest.approx(
                _VALUES_A["out_e"]
            )

            payload = _rpr_frame(plan, instance=1, sequence=1, timestamp_ns=1)
            deadline = time.monotonic() + 3.0
            total = BridgeStats()
            parts = None
            while time.monotonic() < deadline:
                sender.sendto(payload, bridge.rpr_endpoint)
                total = total.merge(
                    bridge.step(timestamp_ns=_REAL_TIMESTAMP, timeout_s=0.01)
                )
                parts = _latest_subscriber_message(subscriber, topic)
                if parts is not None:
                    break
            assert parts is not None
            header = decode_wire(parts[1]).header
            assert header.instance == 909
            assert 0 <= header.sequence < total.published_generic
            assert header.timestamp_ns == _REAL_TIMESTAMP
    finally:
        bridge.close()
        if subscriber is not None:
            subscriber.close(linger=0)
        publisher.close(linger=0)
        context.term()
        rpr_out.close()
        sender.close()


# -- RPR side over ZMQ -----------------------------------------------------


def test_rpr_publish_over_zmq_sends_exactly_topic_and_pfmi_frame(tmp_path) -> None:
    plan = _plan(tmp_path, "rpr_publish")
    topic = bytes.fromhex(plan.model_id)
    pub_port = _free_tcp_port()
    sender = _udp()
    context = zmq.Context()
    subscriber = _new_subscriber(context, pub_port, topic)
    bridge = Bridge(
        plan,
        generic_listen=("127.0.0.1", _free_udp_port()),
        rpr_send=("127.0.0.1", pub_port),
        rpr_transport="zmq",
    )
    try:
        with bridge:
            frame = encode_generic_frame(
                plan, _VALUES_A, instance=7, sequence=1, timestamp_ns=111
            )
            parts, stats = _publish_generic_until_rpr(
                bridge, sender, subscriber, topic, frame
            )
            assert stats.received_generic >= 1
            assert stats.published_rpr >= 1
            assert stats.failures == ()

            assert len(parts) == 2
            assert parts[0] == topic
            envelope = decode_rpr_frame(parts[1])
            assert envelope.header.model_id.hex() == plan.model_id
            assert envelope.header.payload_format == PayloadFormat.PROTOBUF
            assert envelope.header.instance == 7
            assert envelope.header.sequence == 1
            assert envelope.header.timestamp_ns == 111
            values = from_rpr(plan, envelope.payload)
            assert values["out_e"] == pytest.approx(_VALUES_A["out_e"])
            assert values["out_n"] == pytest.approx(_VALUES_A["out_n"])
            assert values["out_u"] == pytest.approx(_VALUES_A["out_u"])
            assert values["out_label"] == _VALUES_A["out_label"]
    finally:
        bridge.close()
        subscriber.close(linger=0)
        context.term()
        sender.close()


def test_rpr_subscribe_over_zmq_accepts_a_peer_model(tmp_path) -> None:
    plan = _plan(tmp_path, "rpr_subscribe")
    peer = _plan(tmp_path, "rpr_subscribe_peer")
    assert peer.model_id != plan.model_id
    topic = bytes.fromhex(peer.model_id)
    sub_port = _free_tcp_port()
    generic_out = _udp()
    context = zmq.Context()
    publisher = _new_publisher(context, sub_port)
    bridge = Bridge(
        plan,
        rpr_listen=("127.0.0.1", sub_port),
        generic_send=generic_out.getsockname(),
        rpr_transport="zmq",
        instance=4242,
    )
    try:
        with bridge:
            frame = encode_rpr_frame(
                peer,
                to_rpr(peer, _VALUES_A, 0.0),
                instance=1,
                sequence=1,
                timestamp_ns=1,
            )
            assert decode_rpr_frame(frame).header.model_id.hex() == peer.model_id
            datagram, stats = _publish_rpr_until_generic(
                bridge,
                publisher,
                topic,
                frame,
                generic_out,
                timestamp_ns=_REAL_TIMESTAMP,
            )
            assert stats.received_rpr >= 1
            assert stats.published_generic >= 1
            assert stats.failures == ()

            header = decode_wire(datagram).header
            assert header.model_id.hex() == plan.model_id
            assert header.instance == 4242
            assert header.sequence == 0
            assert header.timestamp_ns == _REAL_TIMESTAMP
            decoded = decode_generic(plan, datagram)
            assert decoded.values["in_e"] == pytest.approx(_VALUES_A["out_e"])
            assert decoded.values["in_n"] == pytest.approx(_VALUES_A["out_n"])
            assert decoded.values["in_u"] == pytest.approx(_VALUES_A["out_u"])
            assert decoded.values["in_label"] == _VALUES_A["out_label"]
    finally:
        bridge.close()
        publisher.close(linger=0)
        context.term()
        generic_out.close()


def test_both_rpr_zmq_directions_over_one_bridge(tmp_path) -> None:
    plan = _plan(tmp_path, "rpr_both")
    peer = _plan(tmp_path, "rpr_both_peer")
    topic = bytes.fromhex(plan.model_id)
    pub_port, sub_port = _free_tcp_ports(2)
    generic_out = _udp()
    sender = _udp()
    context = zmq.Context()
    rpr_subscriber = _new_subscriber(context, pub_port, topic)
    rpr_publisher = _new_publisher(context, sub_port)
    bridge = Bridge(
        plan,
        generic_listen=("127.0.0.1", _free_udp_port()),
        rpr_send=("127.0.0.1", pub_port),
        rpr_listen=("127.0.0.1", sub_port),
        generic_send=generic_out.getsockname(),
        rpr_transport="zmq",
        instance=909,
    )
    try:
        with bridge:
            inbound = encode_generic_frame(
                plan, _VALUES_A, instance=3, sequence=4, timestamp_ns=5
            )
            parts, stats = _publish_generic_until_rpr(
                bridge, sender, rpr_subscriber, topic, inbound
            )
            assert stats.published_rpr >= 1
            assert parts[0] == topic
            envelope = decode_rpr_frame(parts[1])
            assert envelope.header.instance == 3
            assert envelope.header.sequence == 4
            assert envelope.header.timestamp_ns == 5
            assert from_rpr(plan, envelope.payload)["out_e"] == pytest.approx(
                _VALUES_A["out_e"]
            )

            outbound = encode_rpr_frame(
                peer,
                to_rpr(peer, _VALUES_A, 0.0),
                instance=8,
                sequence=9,
                timestamp_ns=10,
            )
            datagram, stats = _publish_rpr_until_generic(
                bridge,
                rpr_publisher,
                bytes.fromhex(peer.model_id),
                outbound,
                generic_out,
                timestamp_ns=_REAL_TIMESTAMP,
            )
            assert stats.published_generic >= 1
            header = decode_wire(datagram).header
            assert header.instance == 909
            assert header.sequence == stats.published_generic - 1
            assert header.timestamp_ns == _REAL_TIMESTAMP
            decoded = decode_generic(plan, datagram)
            assert decoded.values["in_e"] == pytest.approx(_VALUES_A["out_e"])
    finally:
        bridge.close()
        rpr_subscriber.close(linger=0)
        rpr_publisher.close(linger=0)
        context.term()
        generic_out.close()
        sender.close()


def test_invalid_rpr_transport_is_rejected(tmp_path) -> None:
    plan = _plan(tmp_path, "rpr_invalid")
    with pytest.raises(BridgeError, match="rpr_transport must be 'udp' or 'zmq'"):
        Bridge(
            plan,
            generic_listen=("127.0.0.1", _free_udp_port()),
            rpr_send=("127.0.0.1", _free_udp_port()),
            rpr_transport="carrier-pigeon",
        )


def test_missing_pyzmq_names_the_extra(tmp_path, monkeypatch) -> None:
    plan = _plan(tmp_path, "rpr_missing_zmq")
    import pyfmi_rpr.zmq_transport as transport

    real_import = transport.importlib.import_module

    def missing(name: str, package: str | None = None):
        if name == "zmq":
            raise ImportError("zmq is not installed")
        return real_import(name, package)

    monkeypatch.setattr(transport.importlib, "import_module", missing)
    bridge = Bridge(
        plan,
        generic_listen=("127.0.0.1", _free_udp_port()),
        rpr_send=("127.0.0.1", _free_tcp_port()),
        rpr_transport="zmq",
    )
    with pytest.raises(BridgeError, match=r"install pyfmi-rpr\[zmq\]"):
        bridge.start()
    bridge.close()


# -- interoperability with the interop reference transport -----------------


def test_rpr_zmq_matches_the_interop_reference(tmp_path) -> None:
    reference = pytest.importorskip("pyfmi_interop.zmq_reference")
    plan = _plan(tmp_path, "rpr_reference")
    topic = bytes.fromhex(plan.model_id)
    pub_port, sub_port = _free_tcp_ports(2)
    generic_out = _udp()
    sender = _udp()
    bridge = Bridge(
        plan,
        generic_listen=("127.0.0.1", _free_udp_port()),
        rpr_send=("127.0.0.1", pub_port),
        rpr_listen=("127.0.0.1", sub_port),
        generic_send=generic_out.getsockname(),
        rpr_transport="zmq",
        instance=515,
    )
    try:
        with bridge, reference.Subscriber(
            _tcp(pub_port), plan.model_id
        ) as reference_subscriber, reference.Publisher(_tcp(sub_port)) as reference_publisher:
            inbound = encode_generic_frame(
                plan, _VALUES_A, instance=1, sequence=2, timestamp_ns=3
            )
            deadline = time.monotonic() + 3.0
            decoded = None
            while time.monotonic() < deadline:
                sender.sendto(inbound, bridge.generic_endpoint)
                bridge.step(timestamp_ns=1_000, timeout_s=0.01)
                decoded = reference_subscriber.receive(timeout_s=0.0)
                if decoded is not None:
                    break
            assert decoded is not None
            assert decoded.header.model_id == topic
            assert decoded.header.payload_format == PayloadFormat.PROTOBUF
            assert from_rpr(plan, decoded.payload)["out_e"] == pytest.approx(
                _VALUES_A["out_e"]
            )

            outbound = _rpr_frame(plan, instance=4, sequence=5, timestamp_ns=6)
            deadline = time.monotonic() + 3.0
            datagram = None
            while time.monotonic() < deadline:
                reference_publisher.send(outbound, model_id=plan.model_id)
                bridge.step(timestamp_ns=_REAL_TIMESTAMP, timeout_s=0.01)
                datagram = _try_recv_udp(generic_out)
                if datagram is not None:
                    break
            assert datagram is not None
            header = decode_wire(datagram).header
            assert header.instance == 515
            assert header.timestamp_ns == _REAL_TIMESTAMP
            assert decode_generic(plan, datagram).values["in_e"] == pytest.approx(
                _VALUES_A["out_e"]
            )
    finally:
        bridge.close()
        generic_out.close()
        sender.close()


# -- Unix domain sockets ---------------------------------------------------


def test_ipc_pub_fans_out_to_two_subscribers(tmp_path) -> None:
    endpoint = f"ipc://{tmp_path / 'bus.sock'}"
    topic = b"ipc-topi"
    frame = b"same frame over ipc"
    context = zmq.Context()
    publisher = Publisher(context, endpoint, topic)
    subscribers = [
        Subscriber(context, endpoint, topic),
        Subscriber(context, endpoint, topic),
    ]
    try:
        received: list[bytes | None] = [None, None]
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline and any(item is None for item in received):
            publisher.send(frame)
            for index, subscriber in enumerate(subscribers):
                datagram = subscriber.receive()
                if datagram is not None:
                    received[index] = datagram
        assert received == [frame, frame]
    finally:
        for subscriber in subscribers:
            subscriber.close()
        publisher.close()
        context.term()


def test_twoway_bridge_accepts_ipc_endpoint_strings(tmp_path) -> None:
    plan = _plan(tmp_path, "ipc_twoway")
    generic_listen = f"ipc://{tmp_path / 'gen_in.sock'}"
    generic_send = f"ipc://{tmp_path / 'gen_out.sock'}"
    rpr_listen = f"ipc://{tmp_path / 'rpr_in.sock'}"
    rpr_send = f"ipc://{tmp_path / 'rpr_out.sock'}"
    with Bridge(
        plan,
        generic_listen=generic_listen,
        rpr_listen=rpr_listen,
        rpr_send=rpr_send,
        generic_send=generic_send,
        generic_transport="zmq",
        rpr_transport="zmq",
    ) as bridge:
        assert bridge.generic_endpoint == generic_listen
        assert bridge.rpr_endpoint == rpr_listen


def test_ipc_echo_endpoints_are_rejected(tmp_path) -> None:
    plan = _plan(tmp_path, "ipc_echo")
    endpoint = f"ipc://{tmp_path / 'echo.sock'}"
    with pytest.raises(BridgeError, match="own listen endpoint"):
        Bridge(
            plan,
            generic_listen=f"ipc://{tmp_path / 'gen.sock'}",
            rpr_listen=endpoint,
            rpr_send=endpoint,
            generic_send=f"ipc://{tmp_path / 'out.sock'}",
            generic_transport="zmq",
            rpr_transport="zmq",
        )


# -- command line ----------------------------------------------------------


def test_cli_selects_rpr_transport(tmp_path, capsys, monkeypatch) -> None:
    write_schema(_model("rpr_cli"), tmp_path)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "identity": {
                    "site": 1,
                    "application": 2,
                    "entity": 3,
                    "marking": "CLI",
                },
                "origin": {
                    "latitude_deg": 57.7,
                    "longitude_deg": 12.9,
                    "altitude_m": 100.0,
                },
                "mapping": _MAPPING,
            }
        ),
        encoding="utf-8",
    )

    seen: dict[str, object] = {}

    class FakeBridge:
        def __init__(self, plan, **kwargs) -> None:
            seen.update(kwargs)

        def __enter__(self):
            return self

        def __exit__(self, *_exc_info: object) -> None:
            return None

        def run(self, duration_s, *, timestamp_ns, poll_s) -> BridgeStats:
            return BridgeStats()

    monkeypatch.setattr("pyfmi_rpr.bridge.Bridge", FakeBridge)
    code = main(
        [
            "bridge",
            "--bundle",
            str(tmp_path),
            "--manifest",
            str(manifest_path),
            "--rpr-transport",
            "zmq",
            "--duration",
            "0",
            "--dry-run",
        ]
    )
    output = json.loads(capsys.readouterr().out)
    assert code == 0
    assert seen["rpr_transport"] == "zmq"
    assert output["rpr_transport"] == "zmq"


def test_cli_selects_generic_transport(tmp_path, capsys, monkeypatch) -> None:
    write_schema(_model("zmq_cli"), tmp_path)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "identity": {
                    "site": 1,
                    "application": 2,
                    "entity": 3,
                    "marking": "CLI",
                },
                "origin": {
                    "latitude_deg": 57.7,
                    "longitude_deg": 12.9,
                    "altitude_m": 100.0,
                },
                "mapping": _MAPPING,
            }
        ),
        encoding="utf-8",
    )

    seen: dict[str, object] = {}

    class FakeBridge:
        def __init__(self, plan, **kwargs) -> None:
            seen.update(kwargs)

        def __enter__(self):
            return self

        def __exit__(self, *_exc_info: object) -> None:
            return None

        def run(self, duration_s, *, timestamp_ns, poll_s) -> BridgeStats:
            return BridgeStats()

    monkeypatch.setattr("pyfmi_rpr.bridge.Bridge", FakeBridge)
    code = main(
        [
            "bridge",
            "--bundle",
            str(tmp_path),
            "--manifest",
            str(manifest_path),
            "--generic-transport",
            "zmq",
            "--duration",
            "0",
            "--dry-run",
        ]
    )
    output = json.loads(capsys.readouterr().out)
    assert code == 0
    assert seen["generic_transport"] == "zmq"
    assert output["generic_transport"] == "zmq"
