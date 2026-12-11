import hashlib
import re
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
BASE = "stoneforger10/morse-interval-decoder/" + "a" * 40 + "/fixtures/"
HOST = "https://raw.githubusercontent.com/"


@pytest.fixture
def decoder(direct_deploy, monkeypatch):
    contract = direct_deploy(str(ROOT / "contracts/MorseIntervalDecoder.py"))
    module = sys.modules[type(contract._instance).__module__]
    vm = module.gl.vm

    def direct_sandbox(callback):
        # gltest 0.29.2 does not supply the SDK's sandbox result envelope.
        try:
            return vm.Return(callback())
        except vm.UserError as error:
            return error

    monkeypatch.setattr(vm, "spawn_sandbox", direct_sandbox)
    return contract, module


def fixture(vm, name, *, body_override=None):
    body = (ROOT / "fixtures" / name).read_bytes()
    coordinate = BASE + name
    vm.clear_mocks()
    vm.mock_web(re.escape(HOST + coordinate) + "$", {
        "method": "GET", "response": {"status": 200, "headers": {},
                                     "body": body if body_override is None else body_override},
    })
    return coordinate, hashlib.sha256(body).hexdigest()


def test_unique_record_is_indexed_once(decoder, direct_vm):
    contract, _ = decoder
    args = fixture(direct_vm, "a-seven.wav")
    result = contract.record(*args)
    assert direct_vm.run_validator()
    assert result["status"] == "UNIQUE"
    assert result["candidates_ms"] == {"A 7": [50, 55, 60, 65, 70, 75]}
    assert contract.get_recording(args[1]) == result
    assert contract.record(*args) == result
    assert contract.find("A 7", 0, 10) == {"count": 1, "digests": [args[1]]}
    assert contract.find("A 7", 1, 10) == {"count": 1, "digests": []}


def test_ambiguous_record_is_readable_by_digest_only(decoder, direct_vm):
    contract, _ = decoder
    args = fixture(direct_vm, "single-pulse.wav")
    result = contract.record(*args)
    assert direct_vm.run_validator()
    assert result["status"] == "AMBIGUOUS"
    assert result["runs_5ms"] == [24]
    assert result["candidates_ms"] == {"E": list(range(100, 151, 5)), "T": [40, 45, 50]}
    assert contract.get_recording(args[1]) == result
    assert contract.find("E", 0, 10) == {"count": 0, "digests": []}
    assert contract.find("T", 0, 10) == {"count": 0, "digests": []}


def test_validator_rejects_substitution(decoder, direct_vm):
    contract, _ = decoder
    args = fixture(direct_vm, "a-seven.wav")
    contract.record(*args)
    fixture(direct_vm, "a-seven.wav", body_override=(ROOT / "fixtures" / "single-pulse.wav").read_bytes())
    assert not direct_vm.run_validator()


def test_measure_checks_header_and_trims_silence(decoder):
    _, module = decoder
    body = (ROOT / "fixtures" / "a-seven.wav").read_bytes()
    assert module.measure(body) == [12, 12, 36, 84, 36, 12, 36, 12, 12, 12, 12, 12, 12]
    assert module.measure(body[:44] + bytes(len(body) - 44)) == []
    with pytest.raises(ValueError):
        module.measure(body[:24] + b"\x00" * 4 + body[28:])


def test_every_character_and_tempo(decoder):
    _, module = decoder
    for pattern, letter in module.MORSE.items():
        for unit in range(8, 41):
            runs = []
            for mark in pattern:
                runs += [unit if mark == "." else 3 * unit, unit]
            assert unit * 5 in module.decode(runs[:-1])[letter]
    assert module.decode([1]) == {}
