import React, { useEffect, useRef, useState } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  Box,
  CheckCircle2,
  ChevronRight,
  CircleHelp,
  Clock3,
  Eye,
  EyeOff,
  LoaderCircle,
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
  Users,
} from 'lucide-react'
import { request, date } from './api'
import { Alert, Badge, Button, Empty, Field, Timeline } from './components'

const demoMode = import.meta.env.VITE_DEMO_MODE === 'true'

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
    [showPassword, setShowPassword] = useState(false),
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
  // Aucun mot de passe de démonstration n'est fourni au navigateur.
  async function demoLogin(role) {
    setBusy(true)
    setError('')
    try {
      const token = await request('/auth/demo/' + role, { method: 'POST' })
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
          <span className="eyebrow">SMARTLOGI / ESPACE PROFESSIONNEL</span>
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
          <h1>{demoMode ? "Découvrez SmartLogi." : "Heureux de vous revoir."}</h1>
          <p>{demoMode ? "Visitez nos trois espaces de travail avec des données fictives." : "Connectez-vous à votre espace SmartLogi."}</p>
          <Alert message={error} />
          {!demoMode && <>
          <Field
            label="Adresse e-mail"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="vous@smartlogi.ma"
            required
            autoComplete="username"
          />
          <Field label="Mot de passe">
            <div className="password-field">
              <input type={showPassword ? 'text' : 'password'} value={password} onChange={(e) => setPassword(e.target.value)}
                placeholder="Votre mot de passe" required autoComplete="current-password" />
              <button type="button" className="password-toggle" aria-label={showPassword ? 'Masquer le mot de passe' : 'Afficher le mot de passe'} aria-pressed={showPassword} onClick={() => setShowPassword(v => !v)}>
                {showPassword ? <EyeOff size={18}/> : <Eye size={18}/>}
              </button>
            </div>
          </Field>
          <Button disabled={busy} className="full" type="submit">
            {busy ? 'Connexion…' : 'Se connecter'}
            <ArrowRight size={18} />
          </Button>
          </>}
          {demoMode && (
            <div className="demo-login">
              <div className="demo-heading"><Sparkles size={17}/><strong>Explorer la démonstration</strong></div>
              <p>Explorez le tableau de bord et les données de chaque rôle, sans inscription ni mot de passe.</p>
              <div className="demo-options">
                {[
                  [ShieldCheck, 'Gestionnaire', 'GESTIONNAIRE', 'Pilotage, colis et équipes'],
                  [Users, 'Client', 'CLIENT', 'Expéditions et suivi'],
                  [Truck, 'Livreur', 'LIVREUR', 'Tournées et progression'],
                ].map(([Icon, label, role, detail]) => (
                  <button key={role} type="button" disabled={busy} onClick={() => demoLogin(role)}>
                    <span className="demo-role-icon"><Icon size={22}/></span>
                    <span className="demo-role-text"><strong>{label}</strong><small>{detail}</small></span>
                    {busy ? <LoaderCircle className="spin" size={16}/> : <ChevronRight size={18}/>}
                  </button>
                ))}
              </div>
            </div>
          )}
          <div className="login-note">
            <ShieldCheck size={18} />
            <span>{demoMode ? "Démonstration publique en lecture seule, sans données personnelles réelles." : "Votre compte est créé par un gestionnaire. Aucune inscription publique."}</span>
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
  async function search(e, preset) {
    e?.preventDefault()
    const code = (preset || number).trim()
    if (!code || busy) return
    setNumber(code)
    setError('')
    setResult(null)
    setBusy(true)
    try {
      setResult(await request('/suivi/' + encodeURIComponent(code)))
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
      {demoMode && <button type="button" className="sample-tracking" disabled={busy} onClick={() => search(null, 'SL-DEMO-0009')}><PackageCheck size={16}/><span>Essayer un colis de démonstration</span><ArrowRight size={15}/></button>}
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
  const messagesView = useRef(null)
  useEffect(() => {
    const node = messagesView.current
    if (node) node.scrollTop = node.scrollHeight
  }, [messages, busy])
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
            <i className="online-dot" /> {demoMode ? "Mode démonstration" : "Support intelligent"}
          </span>
        </div>
      </div>
      <div ref={messagesView} className="chat-messages" role="log" aria-live="polite" aria-busy={busy}>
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
          <div className="bubble bot typing"><span className="typing-dots"><i/><i/><i/></span>L'assistant réfléchit…</div>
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
            {demoMode ? 'Explorer la démo' : 'Espace professionnel'} <ArrowRight size={17} />
          </Button>
        </div>
      </nav>
      <main className="public-main">
        <section className="hero">
          <div className="hero-copy">
            <span className="hero-tag">
              <Route size={14} /> SMARTLOGI / SOLUTION LOGISTIQUE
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
            <div className="hero-actions">
              <a className="hero-link" href="#suivi">Suivre une livraison <ArrowRight size={17}/></a>
              <button className="hero-secondary" onClick={onLogin}>{demoMode ? 'Explorer la démo' : 'Espace professionnel'} <ChevronRight size={16}/></button>
            </div>
            <div className="hero-proof"><ShieldCheck size={16}/> Un suivi simple, des données protégées.</div>
          </div>
          <div className="hero-graphic" aria-hidden="true">
            <div className="map-grid" />
            <span className="map-label origin-label"><i/> POINT DE DÉPART</span>
            <span className="map-label destination-label"><i/> DESTINATION</span>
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
        <section className="public-section-heading">
          <span className="eyebrow">VOTRE COLIS, NOTRE PRIORITÉ</span>
          <h2>Comment pouvons-nous vous aider ?</h2>
          <p>Le suivi de vos livraisons et l’assistance sont accessibles sans compte.</p>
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
