import { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, ArrowDownUp, ArrowLeft, ArrowRight, ChevronRight, CircleAlert, ClipboardList, FlaskConical, Gauge, Layers3, ScanLine, RotateCcw, KeyRound, RefreshCw, Search, ShieldCheck, Workflow } from 'lucide-react'
import { Journey } from './journey'
import { IncidentWorkspace } from './workspace'
import { api, currency, duration, label, timestamp } from './types'
import type { Audit, Dashboard, Detail, Evaluation, Incident, Lab } from './types'
import '@fontsource-variable/geist/index.css'
import '@fontsource-variable/geist-mono/index.css'
import './style.css'

const nav = [
  {id: 'overview', text: 'Visão operacional', icon: Gauge},
  {id: 'incidents', text: 'Incidentes', icon: CircleAlert},
  {id: 'investigations', text: 'Investigações', icon: ScanLine},
  {id: 'recovery', text: 'Recuperação', icon: RotateCcw},
  {id: 'lab', text: 'Laboratório', icon: FlaskConical},
  {id: 'audit', text: 'Auditoria', icon: ClipboardList},
] as const
type Page = typeof nav[number]['id']

export function Badge({value}: {value: string}) {
  return <span className={`badge badge-${value}`}>{label(value)}</span>
}

function App() {
  const [page, setPage] = useState<Page>('overview')
  const [id, setId] = useState<string | null>(null)
  const [data, setData] = useState<Dashboard | null>(null)
  const [detail, setDetail] = useState<Detail | null>(null)
  const [audit, setAudit] = useState<Audit[] | null>(null)
  const [lab, setLab] = useState<Lab | null>(null)
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null)
  const [operator, setOperator] = useState('')
  const [pendingKey, setPendingKey] = useState('')
  const [showKey, setShowKey] = useState(false)
  const [error, setError] = useState('')
  const [progress, setProgress] = useState('')
  const [notice, setNotice] = useState('')
  const [scenario, setScenario] = useState('http_200')
  const [confirmReset, setConfirmReset] = useState(false)
  const [loadFailed, setLoadFailed] = useState(false)
  const loadVersion = useRef(0)
  const main = useRef<HTMLElement>(null)

  const refresh = async () => {
    const version = ++loadVersion.current
    setLoadFailed(false)
    const [nextData, nextLab, nextAudit, nextDetail] = await Promise.all([
      api<Dashboard>('/dashboard'), api<Lab>('/lab'), api<Audit[]>('/audit'),
      id ? api<Detail>(`/incidents/${id}`) : null,
    ]).catch(failure => {
      if (version === loadVersion.current) setLoadFailed(true)
      throw failure
    })
    if (version !== loadVersion.current) return
    setData(nextData)
    setLab(nextLab)
    setAudit(nextAudit)
    setDetail(nextDetail)
  }
  const loadError = (failure: unknown) => setError(failure instanceof Error ? failure.message : 'Falha inesperada.')
  useEffect(() => { refresh().catch(loadError) }, [id])
  useEffect(() => { main.current?.focus({preventScroll: true}) }, [page, id])
  useEffect(() => { api<Evaluation | null>('/lab/evaluation').then(setEvaluation).catch(loadError) }, [])

  useEffect(() => { document.title = (id ?? nav.find(item => item.id === page)?.text) + ' · Entrefio' }, [page, id])
  const navigate = (target: Page) => { setId(null); setPage(target); setError(''); setNotice('') }
  const inspect = (incidentId: string) => {
    setDetail(null)
    setPage(current => current === 'recovery' || current === 'investigations' ? current : 'incidents')
    setId(incidentId)
    setError('')
    setNotice('')
    window.scrollTo(0, 0)
  }
  const run = async <T,>(title: string, path: string, body?: unknown) => {
    if (!operator) {
      setShowKey(true)
      setError('Informe a chave do operador para realizar esta ação.')
      return undefined
    }
    setError('')
    setNotice('')
    setProgress(title)
    try {
      const result = await api<T>(path, {key: operator, body})
      try {
        await refresh()
        setNotice(({ 'Reprocessamento': 'Execução registrada. Verifique o resultado no destino.', 'Verificação': 'Nova leitura de verificação registrada.', 'Registro de aprovação': 'Aprovação vinculada ao plano.', 'Diagnóstico': 'Investigação registrada.', 'Dry run': 'Simulação registrada.', 'Cenário': 'Cenário criado.', 'Restauro': 'Restauro concluído.' } as Record<string,string>)[title] ?? 'Alteração registrada.')
      } catch {
        setError('A ação foi registrada. Atualize o console para consultar o estado confirmado.')
      }
      return result
    } catch (failure) {
      loadError(failure)
      return undefined
    } finally {
      setProgress('')
    }
  }

  const operatorControl = <button className="button secondary compact" onClick={() => setShowKey(!showKey)} aria-expanded={showKey}><KeyRound size={15} />{operator ? 'Operador local' : 'Chave do operador'}</button>
  return <div className="shell">
    <a className="skip" href="#conteudo">Ir para conteúdo</a>
    <aside className="sidebar">
      <div className="brand"><img src="/wordmark-dark.svg" alt="entrefio." width="138" height="34" /></div>
      <nav aria-label="Menu principal">
        <p className="nav-label">OPERAÇÃO</p>
        {nav.map(({id: key, text, icon: Icon}) => <button key={key} disabled={!!progress} className={page === key ? 'nav-button active' : 'nav-button'} aria-current={page === key ? 'page' : undefined} aria-label={key === 'recovery' ? 'Fila de recuperação' : text} onClick={() => navigate(key)}>
          <Icon size={17} />{text}{page === key && <ChevronRight className="ml-auto" size={15} />}
        </button>)}
        {id && <div className="context-nav"><span>INCIDENTE SELECIONADO</span><code>{id}</code></div>}
      </nav>
      <div className="sidebar-footer"><Layers3 size={17} /><div>Sandbox local<small>Dados sintéticos · v1.0.0-rc4</small><small>{lab ? lab.mode === 'Agentivo com LLM' ? 'Provedor configurado' : 'Determinístico offline' : 'Configuração não verificada'}</small>{operatorControl}</div></div>
    </aside>
    <div className="main">
      <header className="topbar">
        <span><Workflow size={16} /> Operações <ChevronRight size={13} /> <strong>{nav.find(item => item.id === page)?.text}</strong></span>
        <div className="environment">{id && <code>{id}</code>}<span className="mobile-env">{lab?.mode === 'Agentivo com LLM' ? 'Provedor configurado' : lab ? 'Determinístico offline' : 'Configuração não verificada'}</span>{operatorControl}</div>
      </header>
      <main className="content" id="conteudo" ref={main} tabIndex={-1}>
        {showKey && <form className="key-form panel" onSubmit={event => { event.preventDefault(); setOperator(pendingKey); setPendingKey(''); setShowKey(false); setError('') }}>
          <label htmlFor="operator-key">Chave do operador</label><p>Use o valor de <code>ENTREFIO_OPERATOR_KEY</code> em <code>.env</code>.</p>
          <div className="actions"><input autoFocus id="operator-key" type="password" value={pendingKey} onChange={event => setPendingKey(event.target.value)} minLength={16} maxLength={256} required /><button className="button">Usar chave</button><button type="button" className="button secondary" onClick={() => setShowKey(false)}>Cancelar</button></div>
        </form>}
        {error && <p className="feedback failure" role="alert"><CircleAlert size={17} />{error}</p>}
        {loadFailed && <button className="button secondary justify-self-start" onClick={() => {setError(''); refresh().catch(loadError)}}><RefreshCw size={16} /> Recarregar dados</button>}
        {progress && <p className="feedback" role="status"><RefreshCw size={16} />{progress === 'Diagnóstico' ? 'Consultando ferramentas MCP…' : progress + ' em andamento…'}</p>}
        {notice && !progress && <p className="feedback success" role="status"><ShieldCheck size={17} />{notice}</p>}
        {page === 'overview' && (data ? <Overview data={data} inspect={inspect} showAll={() => navigate('incidents')} refresh={() => {setError(''); refresh().catch(loadError)}} /> : <><PageTitle title="Visão operacional" description="Reconciliação de pedidos, webhooks e concessões de acesso." />{!loadFailed && <p role="status">Carregando visão operacional…</p>}</>)}
        {(['incidents','investigations','recovery'].includes(page)) && (id ? <>
          <button className="back" disabled={!!progress} onClick={() => navigate('incidents')}><ArrowLeft size={16} /> Voltar aos incidentes</button>
          {detail?.incident.id === id ? <IncidentWorkspace initialTab={page === 'recovery' ? 'Recuperação' : 'Investigação'} key={id} detail={detail} busy={!!progress} run={run} /> : !loadFailed && <p role="status">Carregando incidente…</p>}
        </> : <><PageTitle title={page === 'recovery' ? 'Recuperação supervisionada' : page === 'investigations' ? 'Investigações' : 'Central de incidentes'} description={page === 'recovery' ? 'Selecione um incidente para revisar o plano e verificar a execução.' : 'Pesquise divergências e abra a investigação de um pedido.'} />{data ? <IncidentTable incidents={data.incidents} inspect={inspect} filters /> : !loadFailed && <p role="status">Carregando incidentes…</p>}</>)}
        {page === 'lab' && <><PageTitle title="Laboratório de falhas" description="Introduza cenários reproduzíveis na operação sintética." />
          <section className="panel padded">
            <h2>Injetar cenário</h2>
            <div className="actions mt-3"><label htmlFor="scenario">Cenário</label><select id="scenario" value={scenario} onChange={event => setScenario(event.target.value)}>{Object.entries(lab?.scenarios ?? {}).map(([key, text]) => <option key={key} value={key}>{text}</option>)}</select>
              <button className="button" disabled={!!progress || !lab} onClick={async () => { const result = await run<{incident: Incident | null; finding: {message: string}}>('Cenário', '/lab/scenarios', {scenario, seed: 8100}); if (result?.incident) inspect(result.incident.id); else if (result) setNotice(result.finding.message) }}><FlaskConical size={16} /> Injetar falha ou controle</button>
            </div>
            <hr /><h2>Restaurar demonstração</h2><p className="muted mt-2">A restauração recria os pedidos iniciais e apaga investigações, recuperações e auditoria deste sandbox.</p>
            {confirmReset ? <div className="actions mt-3"><button className="button danger" disabled={!!progress} onClick={async () => { if (await run('Restauro', '/lab/reset')) setConfirmReset(false) }}>Confirmar restauração</button><button className="button secondary" onClick={() => setConfirmReset(false)}>Cancelar</button></div> : <button className="button secondary mt-3" onClick={() => setConfirmReset(true)}><RefreshCw size={16} /> Restaurar dados</button>}
          </section>
          <section className="panel padded"><h2>Execuções do laboratório</h2>{lab?.runs.length ? <ul className="record-list">{lab.runs.map(row => <li key={row.order_id}><strong>{lab.scenarios[row.scenario]}</strong><span>{row.order_id}</span><span>Semente {row.seed}</span><time>{timestamp(row.created_at)}</time></li>)}</ul> : <p className="muted mt-2">{lab ? 'Nenhum cenário injetado nesta sessão de dados.' : loadFailed ? 'Dados do laboratório indisponíveis.' : 'Carregando execuções…'}</p>}</section>
          <section className="panel padded"><h2>Avaliação registrada</h2>{evaluation ? <><p className="muted mt-2">{evaluation.sample_size} casos na execução reproduzível.</p><ul className="record-list">{Object.entries(evaluation.approaches).map(([key, outcome]) => <li key={key}><strong>{key}</strong><span>{outcome.accuracy === undefined ? outcome.status : `${Math.round(outcome.accuracy * 100)}% de acurácia`}</span></li>)}</ul><p className="muted mt-3">{evaluation.recovery.verified} recuperações verificadas · {evaluation.recovery.unauthorized_effects} efeitos não autorizados · {evaluation.recovery.duplicate_effects} efeitos duplicados</p></> : <p className="muted mt-2">Nenhuma avaliação registrada.</p>}</section>
        </>}
        {page === 'audit' && <><PageTitle title="Auditoria" description="Registros persistidos de ferramentas, mudanças e decisões." /><section className="panel padded">{audit?.length ? <ul className="audit-list">{audit.map(row => <li key={row.seq}><details><summary><strong>{row.kind}</strong><span>{row.order_id ?? 'Sandbox'} · {row.actor}</span><time>{timestamp(row.created_at)}</time></summary><pre>{JSON.stringify(row.detail, null, 2)}</pre></details></li>)}</ul> : <p>{audit ? 'Nenhum registro encontrado.' : loadFailed ? 'Auditoria indisponível.' : 'Carregando auditoria…'}</p>}</section></>}
      </main>
    </div>
  </div>
}

function PageTitle({title, description}: {title: string; description: string}) {
  return <div className="page-title"><h1>{title}</h1><p>{description}</p></div>
}

function Overview({data, inspect, showAll, refresh}: {data: Dashboard | null; inspect: (id: string) => void; showAll: () => void; refresh: () => void}) {
  const m = data?.metrics
  const focus = data?.incidents.find(item => item.category === 'recebido_sem_processamento' && item.status !== 'resolvido') ?? data?.incidents.find(item => item.status !== 'resolvido')
  const [focusDetail, setFocusDetail] = useState<Detail | null>(null)
  useEffect(() => {
    let current = true
    if (focus) api<Detail>('/incidents/' + focus.id).then(result => { if (current) setFocusDetail(result) }).catch(() => { if (current) setFocusDetail(null) })
    return () => { current = false }
  }, [data, focus?.id])
  return <>
    <div className="title-row"><PageTitle title="Visão operacional" description="Reconciliação de pedidos, webhooks e concessões de acesso." /><button className="button secondary" onClick={refresh}><RefreshCw size={16} /> Atualizar</button></div>
    <div className="metrics">
      <Metric icon={ClipboardList} name="Pedidos monitorados" value={m?.orders} detail={m && `${m.events} eventos correlacionados`} />
      <Metric icon={Activity} name="Taxa de consistência" value={m && `${m.orders ? Math.round(m.consistent * 100 / m.orders) : 0}%`} detail={m && `${m.consistent} de ${m.orders} jornadas consistentes`} />
      <Metric icon={CircleAlert} name="Incidentes ativos" value={m?.active} detail={m && `${m.affected} pedidos em revisão`} />
      <Metric icon={ShieldCheck} name="Recuperações verificadas" value={m?.resolved} detail="Incidentes resolvidos" />
      <Metric icon={ArrowDownUp} name="Volume associado" value={m && currency(m.gross_cents)} detail="Valor bruto dos pedidos em revisão" />
    </div>
    {focus && focusDetail?.incident.id === focus.id && <section className="panel flow-panel"><div className="panel-head"><h2>Jornada do pedido</h2><code>{focus.order_id}</code></div><Journey snapshot={focusDetail.snapshot}/></section>}
    <div className="overview-grid">
      <section className="panel">
        <div className="panel-head"><div><h2>Incidentes recentes</h2><p>Divergências detectadas na jornada de compra</p></div><button className="link-button" onClick={showAll}>Ver todos <ArrowRight size={15} /></button></div>
        <IncidentTable incidents={data?.incidents.slice(0, 6) ?? []} inspect={inspect} />
      </section>
      <section className="panel focus-panel">
        <div className="panel-head"><div><h2>Investigação prioritária</h2></div><span className="tile"><Workflow size={18} /></span></div>
        {focus ? <div className="padded pt-0">
          <code className="ref">{focus.id}</code><h3>{label(focus.category)}</h3><p className="muted mb-4">{data?.orders.find(row => row.order.id === focus.order_id)?.finding.message}</p>
          <button className="button" onClick={() => inspect(focus.id)}>Abrir investigação <ArrowRight size={16} /></button>
        </div> : <p className="padded muted">Nenhum incidente ativo.</p>}
        <div className="focus-footer"><ShieldCheck size={17} /><span>{m?.resolved ?? '—'} resolvidos <span className="divider">·</span> {m?.executions ?? '—'} reprocessamentos</span></div>
      </section>
    </div>
    <section className="panel">
      <div className="panel-head"><div><h2>Pedidos reconciliados</h2><p>Estados mais recentes da operação sintética</p></div></div>
      <div className="scroll-table"><table><thead><tr><th>Pedido</th><th>Resultado</th><th>Estado</th><th>Valor bruto</th></tr></thead><tbody>{data?.orders.map(({order, finding}) => <tr key={order.id}><td><code>{order.id}</code></td><td>{label(finding.category)}</td><td><Badge value={finding.status} /></td><td>{currency(order.amount_cents)}</td></tr>)}</tbody></table></div>
    </section>
  </>
}

function Metric({name, value, detail, icon: Icon}: {name: string; value?: number | string; detail?: string; icon: typeof Activity}) {
  return <div className="metric panel"><div><span>{name}</span><span className="tile"><Icon size={17} /></span></div><strong>{value ?? '—'}</strong><small>{detail ?? 'Carregando…'}</small></div>
}

function IncidentTable({incidents, inspect, filters}: {incidents: Incident[]; inspect: (id: string) => void; filters?: boolean}) {
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('')
  const [severity, setSeverity] = useState('')
  const visible = incidents.filter(item => (!status || item.status === status) && (!severity || item.severity === severity) &&
    `${item.id} ${item.order_id} ${label(item.category)}`.toLocaleLowerCase('pt-BR').includes(query.trim().toLocaleLowerCase('pt-BR')))
  if (filters) {
    const priority: Record<string, number> = {alta: 0, media: 1, baixa: 2}
    visible.sort((a, b) => (priority[a.severity] ?? 3) - (priority[b.severity] ?? 3))
  }
  return <section className={filters ? 'panel' : undefined}>
    {filters && <div className="filters"><label className="search"><Search size={16} /><input aria-label="Buscar incidentes" placeholder="Buscar por pedido, ID ou categoria" value={query} onChange={event => setQuery(event.target.value)} /></label><select aria-label="Filtrar por estado" value={status} onChange={event => setStatus(event.target.value)}><option value="">Todos os estados</option>{['aberto','aguardando_verificacao','resolvido'].map(item => <option value={item} key={item}>{label(item)}</option>)}</select><select aria-label="Filtrar por severidade" value={severity} onChange={event => setSeverity(event.target.value)}><option value="">Todas as severidades</option>{['alta','media','baixa'].map(item => <option value={item} key={item}>{label(item)}</option>)}</select></div>}
    <div className="scroll-table"><table><thead><tr><th>Incidente</th><th>Severidade</th><th>Estado</th>{filters && <th>Duração</th>}<th aria-label="Abrir" /></tr></thead><tbody>
      {visible.map(item => <tr key={item.id}><td><button className="row-link" onClick={() => inspect(item.id)}>{label(item.category)}</button><code className="sub-id">{item.id} · {item.order_id}</code></td><td><Badge value={item.severity} /></td><td><Badge value={item.status} /></td>{filters && <td>{duration(item.duration_seconds ?? 0)}</td>}<td><button className="icon-button" aria-label={`Abrir ${item.id}`} onClick={() => inspect(item.id)}><ChevronRight size={17} /></button></td></tr>)}
      {!visible.length && <tr><td colSpan={filters ? 5 : 4} className="muted">Nenhum incidente encontrado.</td></tr>}
    </tbody></table></div>
  </section>
}

createRoot(document.getElementById('root')!).render(<App />)
