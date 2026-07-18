from project.idempotency import IdempotencyStore


def test_missing_key_always_calls_handler_hidden():
    store = IdempotencyStore()
    calls = []
    store.handle(None, lambda: calls.append(1) or "a")
    store.handle(None, lambda: calls.append(2) or "b")
    assert calls == [1, 2]
