import React, { useEffect, useRef } from 'react'
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  Check,
  ChevronLeft,
  ChevronRight,
  CircleHelp,
  LoaderCircle,
  PackageOpen,
  X,
} from 'lucide-react'
import { date, labels, statuses } from './api'

export const Badge = ({ value }) => (
  <span className={'badge badge-' + String(value).toLowerCase()}>
    <i />
    {labels[value] || value || '—'}
  </span>
)
export const Button = ({
  children,
  kind = 'primary',
  className = '',
  ...props
}) => (
  <button className={'btn ' + kind + ' ' + className} {...props}>
    {children}
  </button>
)
export const Alert = ({ message }) =>
  message ? (
    <div className="alert" role="alert">
      <AlertCircle size={18} />
      <span>{message}</span>
    </div>
  ) : null
export const Loading = () => (
  <div className="empty" role="status" aria-live="polite">
    <LoaderCircle className="spin" />
    Chargement des données…
  </div>
)
export const Empty = ({
  title = 'Aucun résultat',
  text = 'Les données apparaîtront ici.',
}) => (
  <div className="empty" role="status">
    <div className="empty-icon">
      <PackageOpen size={27} />
    </div>
    <strong>{title}</strong>
    <span>{text}</span>
  </div>
)
export function Field({ label, children, ...props }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children || <input {...props} />}
    </label>
  )
}
export function Modal({ title, desc, children, close }) {
  const dialog = useRef(null)
  const onClose = useRef(close)
  onClose.current = close
  // Le focus reste dans le dialogue jusqu'à sa fermeture.
  useEffect(() => {
    const previous = document.activeElement
    const focusable = () => [...(dialog.current?.querySelectorAll('button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), a[href], [tabindex="0"]') || [])].filter(node => node.getClientRects().length)
    const handler = (event) => {
      if (event.key === 'Escape') onClose.current()
      if (event.key !== 'Tab') return
      const items = focusable()
      if (!items.length) return
      if (event.shiftKey && document.activeElement === items[0]) {
        event.preventDefault()
        items.at(-1).focus()
      } else if (!event.shiftKey && document.activeElement === items.at(-1)) {
        event.preventDefault()
        items[0].focus()
      }
    }
    focusable()[0]?.focus()
    window.addEventListener('keydown', handler)
    const old = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      window.removeEventListener('keydown', handler)
      document.body.style.overflow = old
      previous?.focus()
    }
  }, [])
  return (
    <div
      className="modal-backdrop"
      onMouseDown={(e) => e.target === e.currentTarget && close()}
    >
      <section
        ref={dialog}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className="modal"
      >
        <header>
          <div>
            <h2>{title}</h2>
            {desc && <p>{desc}</p>}
          </div>
          <button className="icon-btn" aria-label="Fermer" onClick={close}>
            <X />
          </button>
        </header>
        {children}
      </section>
    </div>
  )
}
export function Pagination({ data, page, setPage }) {
  return (
    <div className="pagination">
      <span>
        {data.total} résultat{data.total !== 1 ? 's' : ''} · Page {page} /{' '}
        {Math.max(data.pages, 1)}
      </span>
      <div>
        <button
          className="icon-btn"
          disabled={page <= 1}
          onClick={() => setPage(page - 1)}
          aria-label="Page précédente"
        >
          <ChevronLeft />
        </button>
        <button
          className="icon-btn"
          disabled={page >= data.pages}
          onClick={() => setPage(page + 1)}
          aria-label="Page suivante"
        >
          <ChevronRight />
        </button>
      </div>
    </div>
  )
}
export function Timeline({ tracking }) {
  return (
    <div className="timeline">
      {statuses.map((s, i) => {
        const current = statuses.indexOf(tracking.statut)
        const stage = tracking.etapes?.findLast((e) => e.statut === s)
        return (
          <div
            className={'timeline-step ' + (i <= current ? 'done' : '')}
            key={s}
            aria-current={i === current ? 'step' : undefined}
          >
            <div className="step-icon">
              {i <= current ? <Check size={17} /> : <span>{i + 1}</span>}
            </div>
            <div>
              <strong>{labels[s]}</strong>
              <small>
                {stage
                  ? date(stage.date || stage.datechangement)
                  : i === current
                    ? 'Statut actuel'
                    : 'À venir'}
              </small>
            </div>
          </div>
        )
      })}
    </div>
  )
}
export const Header = ({ kicker, title, description, action }) => (
  <div className="page-head">
    <div>
      <span className="eyebrow">{kicker}</span>
      <h1>{title}</h1>
      <p>{description}</p>
    </div>
    {action}
  </div>
)
