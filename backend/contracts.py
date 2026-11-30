from typing import Generic, TypeVar

from pydantic import BaseModel

from .domain import Finding


class OrderView(BaseModel):
    id: str
    correlation_id: str
    scenario: str
    state: str
    amount_cents: int
    created_at: str


class PaymentView(BaseModel):
    order_id: str
    state: str
    updated_at: str


class EventView(BaseModel):
    id: str
    order_id: str
    kind: str
    created_at: str
    external_note: str | None


class AttemptView(BaseModel):
    id: str
    event_id: str
    http_status: int
    received_at: str


class AccessView(BaseModel):
    processing: str
    access: int


class DestinationView(AccessView):
    order_id: str
    error_code: str | None
    updated_at: str


class IncidentView(BaseModel):
    id: str
    order_id: str
    category: str
    severity: str
    status: str
    opened_at: str
    resolved_at: str | None


class OrderReading(BaseModel):
    order: OrderView
    payment: PaymentView | None


class DeliveryReading(BaseModel):
    events: list[EventView]
    attempts: list[AttemptView]


class DestinationReading(BaseModel):
    destination: DestinationView | None


class Impact(BaseModel):
    operations: int
    gross_cents: int
    duration_seconds: int


class BlockedOrder(BaseModel):
    order_id: str
    reason: str


class RecoveryPreview(BaseModel):
    plan_id: str
    incident_id: str
    order_id: str
    action: str
    eligible: bool
    current: DestinationView | None
    expected: DestinationView | AccessView | None
    eligible_orders: list[str]
    blocked_orders: list[BlockedOrder]
    duplication_risk: str
    effects: list[str]
    conditions: list[str]


class ExecutionView(BaseModel):
    id: str
    plan_id: str
    order_id: str
    created_at: str


class RecoveryOutcome(BaseModel):
    execution: ExecutionView
    replayed: bool
    status: str


class Verification(BaseModel):
    confirmed: bool
    finding: Finding
    origin: PaymentView | None
    destination: DestinationView | None
    incident: IncidentView


class ToolError(BaseModel):
    error: str
    status: int
    code: str | None = None


Payload = TypeVar("Payload")


class ToolResult(BaseModel, Generic[Payload]):
    tool: str
    order_id: str
    correlation_id: str | None
    evidence_id: str | None
    created_at: str
    ok: bool
    data: Payload | ToolError
