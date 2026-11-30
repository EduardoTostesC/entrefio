export type Incident = {
  id: string; order_id: string; status: string; category: string; severity: string
  opened_at: string; resolved_at: string | null; amount_cents?: number; duration_seconds?: number
}
export type Order = {
  id: string; scenario: string; correlation_id: string; amount_cents: number; created_at: string; state: string
}
export type Row = {order: Order; finding: {status: string; category: string; message: string}; incident: Incident | null}
export type Dashboard = {
  orders: Row[]; incidents: Incident[]
  metrics: {orders: number; events: number; consistent: number; active: number; affected: number; gross_cents: number; executions: number; resolved: number}
}
export type Snapshot = {
  order: Order
  payment: {state: string; updated_at: string} | null
  events: {id: string; created_at: string; kind: string; external_note: string | null}[]
  attempts: {id: string; event_id: string; received_at: string; http_status: number}[]
  destination: {processing: string; access: number; error_code: string | null; updated_at: string} | null
}
export type Evidence = {id: string; tool: string; created_at: string; payload: unknown}
type Claim = {key?: string; text: string; evidence_ids: string[]}
export type Investigation = {
  snapshot_current?: boolean | null
  question: string; mode: string; model?: string; created_at: string; summary: string; category: string
  facts: Claim[]; hypotheses: Claim[]; missing: string[]; recommendation: string; restrictions: string[]
  approval_required: boolean; provider_note: string | null
  answer?: Claim[]; not_consulted?: string[]; insufficient?: boolean
  decisions?: {action: string; status: string; name?: string}[]
  token_usage?: {input: number; output: number; measured_responses: number}
  model_synthesis?: {summary: string; hypothesis: string; evidence_ids: string[]}
  impact: {operations: number; gross_cents: number; duration_seconds: number} | null
  calls: {tool: string; observations?: string[]; arguments?: Record<string,string>; duration_ms?: number; ok: boolean; evidence_id: string | null}[]
}
export type Plan = {
  plan_id: string; eligible: boolean; current: unknown; expected: unknown; eligible_orders: string[]
  created_at?: string
  blocked_orders: {order_id: string; reason: string}[]; duplication_risk: string; effects: string[]; conditions: string[]
}
export type Detail = {
  incident: Incident; snapshot: Snapshot; plan: Plan | null; approved: boolean
  execution: {id: string; created_at: string} | null; investigation: Investigation | null
  verification: {confirmed: boolean; finding?: {message: string}} | null; evidence: Evidence[]
}
export type Audit = {seq: number; kind: string; actor: string; order_id: string | null; created_at: string; detail: unknown}
export type Lab = {scenarios: Record<string, string>; mode: string; runs: {order_id: string; scenario: string; seed: number; created_at: string}[]}
export type Evaluation = {sample_size: number; approaches: Record<string, {accuracy?: number; status?: string}>; recovery: {verified: number; unauthorized_effects: number; duplicate_effects: number}}

export const labels: Record<string, string> = {
  recebido_sem_processamento: 'Recebido sem processamento', acesso_sem_pagamento: 'Acesso sem pagamento',
  erro_http: 'Falha na entrega HTTP', dados_incompletos: 'Dados incompletos', janela_assincrona: 'Janela assíncrona',
  evento_nao_enviado: 'Evento sem envio', acesso_nao_concedido: 'Acesso não concedido', entregue: 'Entrega concluída',
  evento_duplicado: 'Evento duplicado', fora_de_ordem: 'Evento fora de ordem', estado_conflitante: 'Estado conflitante',
  aguardando_pagamento: 'Aguardando pagamento', aberto: 'Aberto', aguardando_verificacao: 'A verificar',
  resolvido: 'Resolvido', alta: 'Alta', media: 'Média', baixa: 'Baixa', consistente: 'Consistente',
  inconsistente: 'Inconsistente', indeterminado: 'Indeterminado', pendente: 'Pendente',
  approved: 'Aprovado', denied: 'Negado', created: 'Criado',
  processed: 'Processado', pending: 'Pendente', failed: 'Falhou', attempted: 'Tentativa registrada',
}
export const label = (value: string) => labels[value] ?? value
export const currency = (cents: number) => new Intl.NumberFormat('pt-BR', {style: 'currency', currency: 'BRL'}).format(cents / 100)
export const timestamp = (value: string) => new Intl.DateTimeFormat('pt-BR', {dateStyle: 'short', timeStyle: 'medium'}).format(new Date(value))
export const duration = (seconds: number) => seconds < 60 ? `${seconds} s` : seconds < 3600 ? `${Math.floor(seconds / 60)} min` : `${Math.floor(seconds / 3600)} h ${Math.floor(seconds / 60) % 60} min`

export async function api<T>(path: string, options?: {key: string; body?: unknown}): Promise<T> {
  const response = await fetch(`/api${path}`, options && {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-Operator-Key': options.key},
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
  })
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(typeof error.detail === 'string' ? error.detail : `Falha na solicitação (HTTP ${response.status}).`)
  }
  return response.json() as Promise<T>
}
