import { useEffect, useRef, useState } from 'react'
import { ArrowRight, Check, Clock3, FlaskConical, GitBranch, Play, ScanLine, ShieldCheck } from 'lucide-react'
import { Journey } from './journey'
import { currency, duration, label, timestamp } from './types'
import type { Detail } from './types'

type Runner = <T>(title: string, path: string, body?: unknown) => Promise<T | undefined>
type Tab = 'Investigação' | 'Recuperação' | 'Evidências'

export function IncidentWorkspace({detail, busy, run, initialTab}: {initialTab: Tab; detail: Detail; busy: boolean; run: Runner}) {
  const {incident, snapshot, investigation: report, plan, execution, verification} = detail
  const [tab, setTab] = useState<Tab>(initialTab)
  const [question, setQuestion] = useState('Por que o acesso não foi entregue?')
  const [approval, setApproval] = useState<{id: string; plan_id: string} | null>(null)
  const [intent, setIntent] = useState(false)
  const [focusEvidence, setFocusEvidence] = useState('')
  const evidenceTarget = useRef<HTMLElement>(null)
  const base = `/incidents/${incident.id}`
  const approvalId = approval?.plan_id === plan?.plan_id ? approval?.id : undefined
  const openEvidence = (id: string) => { setFocusEvidence(id); setTab('Evidências') }
  const evidenceLinks = (ids: string[]) => <div className="evidence-links">{ids.map(id => <button key={id} className="ref" title={id} onClick={() => openEvidence(id)}>{id.slice(0, 12)}</button>)}</div>
  useEffect(() => { if (tab === 'Evidências' && focusEvidence) evidenceTarget.current?.focus() }, [tab, focusEvidence])
  return <>
    <div className="title-row">
      <div className="page-title"><div className="actions"><code className="ref">{incident.id}</code><span className={`badge badge-${incident.status}`}>{label(incident.status)}</span></div><h1>{label(incident.category)}</h1><p>{incident.order_id} <span className="divider">·</span> {snapshot.order.correlation_id} <span className="divider">·</span> {currency(snapshot.order.amount_cents)}</p></div>
    </div>
    <Journey snapshot={snapshot}/>
    <nav className="tabs" aria-label="Seções do incidente">{(['Investigação', 'Recuperação', 'Evidências'] as Tab[]).map(item => <button key={item} aria-current={tab === item ? 'page' : undefined} className={tab === item ? 'selected' : ''} onClick={() => setTab(item)}>{item}{item === 'Evidências' && <span>{detail.evidence.length}</span>}</button>)}</nav>
    {tab === 'Investigação' && <div className="workspace-grid">
      <div className="stack">
        <section className="panel padded">
          <h2>Investigar com MCP</h2>
          <form className="investigate" onSubmit={event => {event.preventDefault(); void run('Diagnóstico', `${base}/investigate`, {question})}}>
            <label htmlFor="question">Solicitação de investigação</label><textarea id="question" minLength={3} maxLength={500} rows={2} value={question} onChange={event => setQuestion(event.target.value)} required />
            <button className="button" disabled={busy}><ScanLine size={16} /> Executar investigação</button>
          </form>
        </section>
        {report && <section className="panel padded report">
          <div className="actions justify-between"><h2>Diagnóstico</h2><span className="mode">{report.mode}</span></div>
          <p className="muted mt-2">Pergunta investigada</p><p>{report.question}</p>
          <small className="muted">Consulta de {timestamp(report.created_at)}</small>
          {report.snapshot_current === false && <p className="note">O pedido mudou após esta investigação. Execute uma nova consulta para avaliar o estado atual.</p>}
          {report.snapshot_current == null && <p className="muted">Registro histórico. A atualidade do estado não foi confirmada.</p>}
          {report.model && <p className="muted">Modelo · <code>{report.model}</code></p>}
          <a className="link-button mt-2" download={incident.id + '-investigacao.json'} href={'data:application/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(report, null, 2))}>Exportar investigação em JSON</a>
          <p className="lead">{report.summary}</p>
          {!!report.answer?.length && <><h3>Resposta à solicitação</h3><ul className="claim-list">{report.answer.map(claim => <li key={claim.key ?? claim.text}>{claim.text}{evidenceLinks(claim.evidence_ids)}</li>)}</ul></>}
          {report.insufficient && <p className="note" role="status">As observações disponíveis são insuficientes para confirmar parte da solicitação.</p>}
          <h3>Fatos confirmados</h3>
          <ul className="claim-list">{report.facts.map(claim => <li key={claim.text}>{claim.text}{evidenceLinks(claim.evidence_ids)}</li>)}</ul>
          <h3 className="hypothesis">Hipóteses</h3>
          {report.hypotheses.length ? <ul className="claim-list">{report.hypotheses.map(claim => <li key={claim.text}>{claim.text}{evidenceLinks(claim.evidence_ids)}</li>)}</ul> : <p className="muted">Nenhuma hipótese registrada.</p>}
          {report.missing.length > 0 && <><h3 className="missing">Informações ausentes</h3><ul className="bullets">{report.missing.map(value => <li key={value}>{value}</li>)}</ul></>}
          {!!report.not_consulted?.length && <><h3>Leituras fora desta investigação</h3><p>{report.not_consulted.join(' · ')}</p></>}
          {report.impact && <><h3>Impacto operacional</h3><p>{report.impact.operations} operação em aberto · {currency(report.impact.gross_cents)} de valor bruto · {duration(report.impact.duration_seconds)}</p></>}
          {report.model_synthesis && <div className="note"><strong>Síntese do modelo {report.model}</strong><p>{report.model_synthesis.summary}</p>{report.model_synthesis.hypothesis && <p>Hipótese do modelo: {report.model_synthesis.hypothesis}</p>}{evidenceLinks(report.model_synthesis.evidence_ids)}</div>}
          {report.provider_note && <p className="note">{report.provider_note} Foi utilizado o roteiro determinístico.</p>}
          <h3>Próxima ação</h3><p>{report.recommendation}</p><h3>Restrições operacionais</h3><ul className="bullets">{report.restrictions.map(text => <li key={text}>{text}</li>)}</ul>
          <button className="button secondary mt-4" onClick={() => setTab('Recuperação')}>Abrir recuperação <ArrowRight size={16} /></button>
        </section>}
      </div>
      <div className="stack">
        <Timeline detail={detail} />
        <section className="panel padded"><h2>Chamadas MCP</h2>{report ? <ul className="call-list">{report.calls.map((call, index) => <li key={call.tool}><small>Etapa {index + 1}</small><code>{call.tool}</code><span className={call.ok ? 'call-ok' : 'call-error'}>{call.ok ? 'Concluída' : 'Falhou'}</span>{call.arguments && <small className="call-meta">{Object.entries(call.arguments).map(([key,value]) => key + '=' + value).join(' · ')}{call.duration_ms != null && ' · ' + call.duration_ms + ' ms'}</small>}{call.observations?.length ? <small className="call-meta">{report.facts.filter(fact => fact.key && call.observations?.includes(fact.key)).map(fact => fact.text).join(" ")}</small> : null}{call.evidence_id && evidenceLinks([call.evidence_id])}</li>)}</ul> : <p className="muted mt-2">Execute uma investigação para consultar as ferramentas.</p>}</section>
      </div>
    </div>}
    {tab === 'Recuperação' && <div className="workspace-grid">
      <section className="panel padded report"><h2>Plano de recuperação</h2><ol className="steps" aria-label="Etapas da recuperação">{['Simular', 'Revisar', 'Autorizar', 'Executar', 'Verificar'].map((step, index) => <li key={step} aria-current={index === (execution ? 4 : detail.approved ? 3 : plan?.eligible ? 2 : plan ? 1 : 0) ? 'step' : undefined}>{step}</li>)}</ol><p className="muted mt-2">A simulação registra os efeitos previstos. A execução aplica o reprocessamento no destino sintético. Pedido e pagamento são preservados.</p>
        <button className="button secondary mt-4" disabled={busy || incident.status !== 'aberto'} onClick={async () => { if (await run('Dry run', `${base}/simulate`)) {setApproval(null); setIntent(false)} }}><FlaskConical size={16} /> {plan ? 'Refazer dry run' : 'Simular recuperação'}</button>
        {plan && <>
          <div className="actions mt-4"><code className="ref" title={plan.plan_id}>{plan.plan_id.slice(0, 16)}</code><span className={`badge ${plan.eligible ? 'badge-consistente' : 'badge-inconsistente'}`}>{plan.eligible ? 'Elegível' : 'Bloqueado'}</span></div>
          <div className="diff"><div><h3>Estado atual do plano</h3><pre>{JSON.stringify(plan.current, null, 2)}</pre></div><div><h3>Estado esperado</h3><pre>{JSON.stringify(plan.expected, null, 2)}</pre></div></div>
          {plan.eligible_orders.length > 0 && <><h3>Pedidos elegíveis</h3><p>{plan.eligible_orders.join(', ')}</p></>}
          {plan.effects.length > 0 && <><h3>Efeitos esperados</h3><ul className="bullets">{plan.effects.map(value => <li key={value}>{value}</li>)}</ul></>}
          {plan.blocked_orders.length > 0 && <><h3>Pedidos bloqueados</h3><ul className="bullets">{plan.blocked_orders.map(value => <li key={value.order_id}>{value.order_id} · {value.reason}</li>)}</ul></>}
          <h3>Risco de duplicidade</h3><p>{plan.duplication_risk}</p><h3>Condições</h3><ul className="bullets">{plan.conditions.map(value => <li key={value}>{value}</li>)}</ul>
        </>}
      </section>
      <section className="panel padded report"><h2>Autorização e execução</h2>
        <p className="muted mt-2">{detail.approved ? 'Aprovação persistida para este plano.' : 'O operador confirma a execução de um plano elegível.'}</p>
        {plan?.eligible && incident.status === 'aberto' && !approvalId && <>
          <label className="check"><input type="checkbox" checked={intent} onChange={event => setIntent(event.target.checked)} /> Autorizo o reprocessamento deste pedido no sandbox.</label>
          <button className="button secondary" disabled={busy || !intent} onClick={async () => {const result = await run<{id: string; plan_id: string}>('Registro de aprovação', `/plans/${plan.plan_id}/approve`); if (result) setApproval(result)}}><ShieldCheck size={16} /> {detail.approved ? 'Confirmar aprovação registrada' : 'Aprovar recuperação'}</button>
        </>}
        {plan && approvalId && incident.status === 'aberto' && <div className="actions mt-4">
          {snapshot.order.scenario === 'stale' && <button className="button secondary" disabled={busy} onClick={() => { void run('Alteração controlada de estado', `${base}/change-state`) }}>Alterar pagamento no laboratório</button>}
          <button className="button" disabled={busy} onClick={() => { void run('Reprocessamento', `/plans/${plan.plan_id}/execute`, {approval_id: approvalId}) }}><Play size={15} /> Executar recuperação</button>
        </div>}
        {execution && <p className="note mt-4"><strong>{incident.status === 'aguardando_verificacao' ? 'Reprocessamento registrado · aguardando verificação' : 'Execução registrada'}</strong><br /><code>{execution.id}</code></p>}
        {execution && <button className="button secondary mt-4" disabled={busy} onClick={() => { void run('Verificação', `${base}/verify`) }}><Check size={16} /> Verificar resultado</button>}
        {verification && <p className="note mt-4"><strong>{verification.confirmed ? 'Consistência confirmada' : 'Divergência ainda presente'}</strong><br />{verification.finding?.message}</p>}
      </section>
    </div>}
    {tab === 'Evidências' && <section className="panel padded"><h2>Registros correlacionados</h2>
      {!detail.evidence.length && <p className="muted mt-2">Os registros aparecem após a primeira chamada MCP.</p>}
      <ul className="audit-list">{detail.evidence.map(item => <li key={item.id} id={item.id}><details key={`${item.id}-${focusEvidence === item.id}`} open={focusEvidence === item.id || undefined}><summary ref={focusEvidence === item.id ? evidenceTarget : undefined}><strong>{item.tool}</strong><code title={item.id}>{item.id.slice(0, 15)}</code><time>{timestamp(item.created_at)}</time></summary><pre>{JSON.stringify(item.payload, null, 2)}</pre></details></li>)}</ul>
    </section>}
  </>
}

function Timeline({detail}: {detail: Detail}) {
  const {snapshot, incident, plan, execution} = detail
  const {category} = incident
  const {order, payment, events, attempts, destination} = snapshot
  const marks = [
    {key: order.id, at: order.created_at, title: 'Pedido registrado', stage: 'origem', linked: order.id},
    ...(payment ? [{key: 'payment', at: payment.updated_at, title: payment.state === 'approved' ? 'Pagamento aprovado' : 'Pagamento pendente', stage: 'pagamento', linked: order.id}] : []),
    ...events.map(event => ({key: event.id, at: event.created_at, title: 'Evento registrado', stage: 'evento', linked: event.id})),
    ...attempts.map(attempt => ({key: attempt.id, at: attempt.received_at, title: `Recebimento HTTP ${attempt.http_status}`, stage: 'transporte', linked: attempt.event_id})),
    ...(destination ? [{key: 'dest', at: destination.updated_at, title: `${label(destination.processing)} · ${destination.access ? 'Acesso concedido' : 'Acesso ausente'}`, stage: 'destino', linked: order.id}] : []),
    {key: incident.id, at: incident.opened_at, title: 'Incidente registrado', stage: 'incidente', linked: incident.id},
    ...(plan?.created_at ? [{key: plan.plan_id, at: plan.created_at, title: 'Plano simulado', stage: 'plano', linked: plan.plan_id}] : []),
    ...(execution ? [{key: execution.id, at: execution.created_at, title: 'Recuperação executada', stage: 'execucao', linked: execution.id}] : []),
    ...(incident.resolved_at ? [{key: 'resolved', at: incident.resolved_at, title: 'Incidente verificado', stage: 'verificacao', linked: incident.id}] : []),
  ].sort((a, b) => a.at.localeCompare(b.at))
  const transportIssue = ['erro_http', 'evento_nao_enviado'].includes(category)
  return <section className="panel padded"><div className="actions justify-between"><h2>Linha do tempo</h2><GitBranch size={17} className="muted" /></div>
    <ol className="timeline">{marks.map(mark => <li key={mark.key} className={(transportIssue ? mark.stage === 'transporte' : mark.stage === 'destino') && (!destination?.access || category === 'acesso_sem_pagamento') ? 'breakpoint' : ''}>
      <i /><div><strong>{mark.title}</strong><time><Clock3 size={12} />{timestamp(mark.at)}</time><code className="sub-id" title={mark.linked}>{mark.linked.length > 24 ? mark.linked.slice(0, 16) + '…' : mark.linked}</code></div></li>)}</ol>
    {category === 'evento_nao_enviado' && <p className="note">Ponto da divergência · entrega do evento sem tentativa registrada.</p>}
    {category === 'dados_incompletos' && <p className="note">A sequência disponível não permite confirmar o estado do destino.</p>}
  </section>
}
