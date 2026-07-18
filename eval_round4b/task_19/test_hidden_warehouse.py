from project.warehouse import allocate


def test_partial_lot_allocation_hidden():
    lots = [
        {"id": "a", "available": 10, "received_at": "2026-01-01"},
        {"id": "b", "available": 10, "received_at": "2026-01-02"},
    ]
    assert allocate(lots, 4) == [{"lot_id": "a", "quantity": 4}]
    assert lots[0]["available"] == 10
