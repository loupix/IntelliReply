from core.modem.detector import CallerId


def test_caller_id_dataclass_defaults():
    cid = CallerId()
    assert cid.date is None
    assert cid.time is None
    assert cid.number is None
    assert cid.name is None

