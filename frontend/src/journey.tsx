import { Box, CreditCard, Radio, Cpu, KeyRound } from 'lucide-react'
import { label } from './types'
import type { Snapshot } from './types'

export function Journey({snapshot}: {snapshot: Snapshot}) {
  const attempt = snapshot.attempts.at(-1)
  const destination = snapshot.destination
  const steps = [
    {icon: Box, name: 'Origem', value: snapshot.order.id},
    {icon: CreditCard, name: 'Pagamento', value: snapshot.payment ? label(snapshot.payment.state) : 'Sem registro'},
    {icon: Radio, name: 'Transporte', value: attempt ? 'HTTP ' + attempt.http_status : 'Sem tentativa'},
    {icon: Cpu, name: 'Processamento', value: destination ? label(destination.processing) : 'Sem leitura'},
    {icon: KeyRound, name: 'Acesso', value: destination ? destination.access ? 'Concedido' : 'Ausente' : 'Sem leitura'},
  ]
  return <ol className="journey" aria-label="Cinco dimensões do pedido">{steps.map(({icon: Icon, name, value}) =>
    <li key={name}><Icon size={16} aria-hidden="true"/><span>{name}</span><strong>{value}</strong></li>)}</ol>
}
