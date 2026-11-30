from datetime import timedelta

import pytest

from backend.domain import now, reconcile


@pytest.mark.parametrize(("scenario", "status", "category", "recoverable"), [
    ("normal", "consistente", "entregue", False),
    ("missing_event", "inconsistente", "evento_nao_enviado", True),
    ("http_error", "inconsistente", "erro_http", True),
    ("http_200", "inconsistente", "recebido_sem_processamento", True),
    ("missing_access", "inconsistente", "acesso_nao_concedido", True),
    ("duplicate", "consistente", "evento_duplicado", False),
    ("out_of_order", "consistente", "fora_de_ordem", False),
    ("pending", "pendente", "janela_assincrona", False),
    ("unpaid", "inconsistente", "acesso_sem_pagamento", False),
    ("incomplete", "indeterminado", "dados_incompletos", False),
])
def test_business_rules(store, scenario, status, category, recoverable):
    result = store.inject(scenario, seed=42)
    assert (result["finding"]["status"], result["finding"]["category"], result["finding"]["recoverable"]) == (status, category, recoverable)


def test_pending_window_boundary(store):
    order_id = store.inject("pending", seed=1)["order_id"]
    with store.tx() as conn:
        snapshot = store.snapshot(conn, order_id)
    at = now()
    assert reconcile(snapshot, 300, at).status == "pendente"
    assert reconcile(snapshot, 300, at + timedelta(seconds=300)).status == "inconsistente"


def test_async_window_never_masks_conflicting_granted_access(store):
    order_id = store.inject("pending", seed=1)["order_id"]
    with store.tx(write=True) as conn:
        conn.execute("UPDATE destinations SET access = 1 WHERE order_id = ?", (order_id,))
        snapshot = store.snapshot(conn, order_id)
    assert reconcile(snapshot, 300, now()).category == "estado_conflitante"


def test_seed_and_dashboard(store):
    metrics = store.dashboard()["metrics"]
    assert metrics == {"orders": 7, "events": 7, "consistent": 3, "active": 4, "affected": 4,
                       "gross_cents": 63600, "executions": 0, "resolved": 0}
    store.inject("normal", seed=99)
    assert store.dashboard()["metrics"]["orders"] == 8
    store.reset()
    assert store.dashboard()["metrics"] == metrics
