from dataclasses import dataclass, asdict
from datetime import UTC, datetime
from typing import Any


def now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def stamp(value: datetime | None = None) -> str:
    return (value or now()).isoformat()


def elapsed(start: str, end: datetime) -> int:
    return max(0, int((end - datetime.fromisoformat(start)).total_seconds()))


@dataclass(frozen=True)
class Finding:
    status: str
    category: str
    severity: str
    stage: str
    message: str
    recoverable: bool = False

    def export(self) -> dict:
        return asdict(self)


def reconcile(snapshot: dict[str, Any], tolerance: int, at: datetime) -> Finding:
    order, payment, dest = (snapshot[key] for key in ("order", "payment", "destination"))
    events, attempts = snapshot["events"], snapshot["attempts"]
    if payment is None or dest is None:
        return Finding("indeterminado", "dados_incompletos", "media", "dados",
                       "O pagamento ou o estado do destino está ausente.")
    if payment["state"] != "approved":
        if dest["access"] or dest["processing"] == "attempted":
            return Finding("inconsistente", "acesso_sem_pagamento", "alta", "acesso",
                           "O destino registrou uma tentativa de acesso sem pagamento aprovado.")
        return Finding("pendente", "aguardando_pagamento", "baixa", "pagamento",
                       "A operação aguarda aprovação do pagamento.")
    if order["state"] == "confirmed" and dest["access"] and dest["processing"] == "processed":
        if len(events) > 1:
            return Finding("consistente", "evento_duplicado", "baixa", "transporte",
                           "Há eventos duplicados correlacionados e uma única concessão de acesso.")
        if any(attempt["received_at"] < event["created_at"] for event in events
               for attempt in attempts if attempt["event_id"] == event["id"]):
            return Finding("consistente", "fora_de_ordem", "baixa", "transporte",
                           "A entrega está concluída e os timestamps indicam evento fora de ordem.")
        return Finding("consistente", "entregue", "baixa", "acesso",
                       "Pagamento aprovado e acesso confirmado no destino.")
    if order["state"] != "confirmed" or dest["access"]:
        return Finding("inconsistente", "estado_conflitante", "alta", "acesso",
                       "Os estados requerem revisão manual antes de uma intervenção.")
    if elapsed(payment["updated_at"], at) < tolerance and dest["processing"] == "pending":
        return Finding("pendente", "janela_assincrona", "baixa", "processamento",
                       "O destino ainda está dentro da janela de tolerância.")
    if not events or not attempts:
        return Finding("inconsistente", "evento_nao_enviado", "alta", "transporte",
                       "O pagamento foi aprovado e nenhuma tentativa de entrega foi registrada.", True)
    if not any(200 <= entry["http_status"] < 300 for entry in attempts):
        return Finding("inconsistente", "erro_http", "alta", "transporte",
                       "As tentativas registradas terminaram com erro HTTP.", True)
    if dest["processing"] != "processed":
        return Finding("inconsistente", "recebido_sem_processamento", "alta", "processamento",
                       "Há confirmação HTTP de recebimento, mas o destino não concluiu o processamento.", True)
    return Finding("inconsistente", "acesso_nao_concedido", "alta", "acesso",
                   "O destino processou o evento e o acesso permanece pendente.", True)
