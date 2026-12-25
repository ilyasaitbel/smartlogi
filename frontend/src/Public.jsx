import React, { useState } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  Box,
  CheckCircle2,
  ChevronRight,
  CircleHelp,
  Clock3,
  LocateFixed,
  LockKeyhole,
  MapPin,
  MessageCircle,
  Package,
  PackageCheck,
  Route,
  Send,
  ShieldCheck,
  Sparkles,
  Truck,
} from 'lucide-react'
import { request, date } from './api'
import { Alert, Badge, Button, Empty, Field, Timeline } from './components'

export function Brand({ light = false }) {
  return (
    <div className={'brand ' + (light ? 'brand-light' : '')}>
      <div className="brand-mark">
        <Box size={24} strokeWidth={2.4} />
      </div>
      <div>
        Smart<span>Logi</span>
        <small>DELIVERY MANAGEMENT</small>
      </div>
    </div>
  )
}
export function Login({ onLogin, back }) {
  const [email, setEmail] = useState(''),
    [password, setPassword] = useState(''),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      const token = await request('/auth/login', {
        method: 'POST',
        body: new URLSearchParams({ username: email, password }),
      })
      const user = await request('/auth/me', { token: token.access_token })
      onLogin(token.access_token, user)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="login-shell">
      <div className="login-visual">
        <Brand light />
        <div className="login-art">
          <div className="orbit-ring ring-one" />
          <div className="orbit-ring ring-two" />
          <div className="parcel-art">
            <Package size={82} strokeWidth={1.2} />
          </div>
          <div className="float-icon fi1">
            <Truck />
          </div>
          <div className="float-icon fi2">
            <MapPin />
          </div>
          <div className="float-icon fi3">
            <CheckCircle2 />
          </div>
        </div>
        <div className="login-copy">
          <span className="eyebrow">UNE LOGISTIQUE PLUS SIMPLE</span>
          <h1>
            Chaque colis.
            <br />
            Chaque étape.
          </h1>
          <p>
            Pilotez vos livraisons avec une vision claire, du départ jusqu'à
            destination.
          </p>
        </div>
        <small>SmartLogi · Système de gestion des livraisons</small>
      </div>
      <div className="login-main">
        <button className="text-btn" onClick={back}>
          <ArrowLeft size={18} /> Retour au suivi public
        </button>
        <form className="login-form" onSubmit={submit}>
          <span className="pill">
            <LockKeyhole size={14} /> Accès sécurisé
          </span>
          <h1>Bon retour !</h1>
          <p>Connectez-vous à votre espace SmartLogi.</p>
          <Alert message={error} />
          <Field
            label="Adresse e-mail"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="vous@smartlogi.ma"
            required
            autoComplete="username"
          />
          <Field
            label="Mot de passe"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Votre mot de passe"
            required
            autoComplete="current-password"
          />
          <Button disabled={busy} className="full" type="submit">
            {busy ? 'Connexion…' : 'Se connecter'}
            <ArrowRight size={18} />
          </Button>
          <div className="login-note">
            <ShieldCheck size={18} />
            <span>
              Votre compte est créé par un gestionnaire. Aucune inscription
              publique.
            </span>
          </div>
        </form>
      </div>
    </div>
  )
}
export function Tracking({ initial = '' }) {
  const [number, setNumber] = useState(initial),
    [result, setResult] = useState(null),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  async function search(e) {
    e.preventDefault()
    setError('')
    setResult(null)
    setBusy(true)
    try {
      setResult(await request('/suivi/' + encodeURIComponent(number.trim())))
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="tracking-panel" id="suivi">
      <div className="section-tag">
        <LocateFixed size={16} /> SUIVI EN TEMPS RÉEL
      </div>
      <h2>Où est votre colis ?</h2>
      <p>Saisissez le numéro de suivi fourni par votre expéditeur.</p>
      <form className="track-form" onSubmit={search}>
        <label className="track-input">
          <Package size={21} />
          <input
            aria-label="Numéro de suivi"
            placeholder="Ex. SL-2026-…"
            value={number}
            onChange={(e) => setNumber(e.target.value)}
            required
            maxLength={100}
          />
        </label>
        <Button disabled={busy} type="submit">
          {busy ? 'Recherche…' : 'Suivre mon colis'}
          <ArrowRight size={18} />
        </Button>
      </form>
      <Alert message={error} />
      {result && (
        <div className="tracking-result">
          <div className="result-heading">
            <div>
              <span className="eyebrow">COLIS LOCALISÉ</span>
              <h3>{result.villedestination}</h3>
              <small className="wrap">{result.numerosuivi}</small>
            </div>
            <Badge value={result.statut} />
          </div>
          <div className="tracking-meta">
            <span>
              <MapPin size={16} /> {result.villedestination}
            </span>
            <span>
              <Clock3 size={16} /> {date(result.datecreation)}
            </span>
            <span>
              Priorité : <Badge value={result.priorite} />
            </span>
          </div>
          <Timeline tracking={result} />
        </div>
      )}
    </section>
  )
}
export function Chat() {
  const [question, setQuestion] = useState(''),
    [tracking, setTracking] = useState(''),
    [messages, setMessages] = useState([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState('')
  async function ask(e, preset) {
    e?.preventDefault()
    const q = (preset || question).trim()
    if (q.length < 2 || busy) return
    setError('')
    setQuestion('')
    setBusy(true)
    setMessages((m) => [...m, { role: 'user', text: q }])
    try {
      const r = await request('/chatbot/messages', {
        method: 'POST',
        body: { question: q, numero_suivi: tracking.trim() || null },
      })
      setMessages((m) => [...m, { role: 'bot', text: r.reponse }])
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="chat-panel">
      <div className="chat-title">
        <div className="chat-avatar">
          <Sparkles />
        </div>
        <div>
          <h2>Assistant SmartLogi</h2>
          <span>
            <i className="online-dot" /> Support intelligent
          </span>
        </div>
      </div>
      <div className="chat-messages" aria-live="polite">
        <div className="bubble bot">
          Bonjour ! Je peux vous aider à comprendre les statuts ou suivre votre
          colis. Comment puis-je vous aider ?
        </div>
        {messages.map((m, i) => (
          <div key={i} className={'bubble ' + m.role}>
            {m.text.replace(/\*\*/g, '')}
          </div>
        ))}
        {busy && (
          <div className="bubble bot typing">L'assistant réfléchit…</div>
        )}
      </div>
      {!messages.length && (
        <div className="suggestions">
          {['Que veut dire EN_STOCK ?', 'Comment suivre mon colis ?'].map(
            (q) => (
              <button disabled={busy} onClick={(e) => ask(e, q)} key={q}>
                {q}
                <ChevronRight size={14} />
              </button>
            ),
          )}
        </div>
      )}
      <Alert message={error} />
      <form onSubmit={ask} className="chat-form">
        <Field
          label="Numéro de suivi (facultatif)"
          value={tracking}
          onChange={(e) => setTracking(e.target.value)}
          placeholder="SL-2026-…"
          maxLength={100}
        />
        <label className="chat-input">
          <textarea
            aria-label="Votre question"
            placeholder="Écrivez votre question…"
            rows={2}
            value={question}
            maxLength={500}
            onChange={(e) => setQuestion(e.target.value)}
            required
            minLength={2}
          />
          <Button
            type="submit"
            disabled={busy || question.trim().length < 2}
            aria-label="Envoyer"
          >
            <Send size={19} />
          </Button>
        </label>
        <small>
          Ne saisissez aucune donnée personnelle. L'assistant peut se tromper.
        </small>
      </form>
    </section>
  )
}
export function PublicHome({ onLogin }) {
  return (
    <div className="public-shell">
      <nav className="public-nav">
        <Brand />
        <div>
          <a href="#suivi">Suivre un colis</a>
          <a href="#assistance">Assistance</a>
          <Button onClick={onLogin}>
            Espace professionnel <ArrowRight size={17} />
          </Button>
        </div>
      </nav>
      <main className="public-main">
        <section className="hero">
          <div className="hero-copy">
            <span className="hero-tag">
              <span className="online-dot" /> LOGISTIQUE. SIMPLE. CONNECTÉE.
            </span>
            <h1>
              Vos livraisons,
              <br />
              <em>en toute confiance.</em>
            </h1>
            <p>
              Suivez votre colis, consultez ses étapes et obtenez de l'aide à
              tout moment. SmartLogi vous rapproche de votre destination.
            </p>
            <a className="hero-link" href="#suivi">
              Suivre une livraison <ArrowRight size={17} />
            </a>
          </div>
          <div className="hero-graphic">
            <div className="map-grid" />
            <svg
              viewBox="0 0 400 240"
              className="route-line"
              aria-hidden="true"
            >
              <path
                d="M25 174 C92 174 77 64 144 76 S221 192 268 146 S302 48 374 48"
                fill="none"
                stroke="#c4f2d1"
                strokeDasharray="7 8"
                strokeWidth="3"
                strokeLinecap="round"
              />
            </svg>
            <div className="hero-box">
              <Package size={68} strokeWidth={1.4} />
              <span>SL</span>
            </div>
            <div className="graphic-card gc-a">
              <div className="graphic-icon">
                <Truck size={22} />
              </div>
              <div>
                <strong>En mouvement</strong>
                <small>Livraison connectée</small>
              </div>
            </div>
            <div className="graphic-card gc-b">
              <div className="graphic-icon">
                <PackageCheck size={22} />
              </div>
              <div>
                <strong>Suivi sécurisé</strong>
                <small>Une vision claire</small>
              </div>
            </div>
            <div className="map-pin">
              <MapPin size={25} />
            </div>
          </div>
        </section>
        <div className="public-content">
          <Tracking />
          <section id="assistance">
            <Chat />
          </section>
        </div>
        <div className="features">
          {[
            [
              ShieldCheck,
              'Données protégées',
              'Suivi sans données personnelles',
            ],
            [Route, '5 étapes de livraison', 'De la création à la livraison'],
            [
              CircleHelp,
              'Assistance intelligente',
              'Vos questions, à tout moment',
            ],
          ].map(([Icon, name, sub]) => (
            <div key={name}>
              <Icon size={23} />
              <div>
                <strong>{name}</strong>
                <small>{sub}</small>
              </div>
            </div>
          ))}
        </div>
      </main>
      <footer>
        © 2026 SmartLogi · Système de gestion des livraisons{' '}
        <span>Conçu pour simplifier la logistique.</span>
      </footer>
    </div>
  )
}
