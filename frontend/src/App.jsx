import React, { useCallback, useEffect, useState } from 'react'
import {
  ArrowDownRight,
  ArrowRight,
  BarChart3,
  Bell,
  Box,
  ChevronRight,
  CircleHelp,
  ClipboardList,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  Package,
  PackageCheck,
  Plus,
  Settings2,
  ShieldCheck,
  Sparkles,
  Truck,
  UserRound,
  Users,
  Warehouse,
  X,
} from 'lucide-react'
import { request, parcelPath, query, labels, statuses } from './api'
import { Alert, Button, Header, Loading } from './components'
import { Brand, Chat, Login, PublicHome, Tracking } from './Public'
import { Parcels } from './Parcels'
import Directory from './Directory'

const NAV = [
  ['dashboard', 'Vue d’ensemble', LayoutDashboard],
  ['colis', 'Colis', Package],
  ['zones', 'Zones', MapPin],
  ['clients', 'Clients', Users],
  ['destinataires', 'Destinataires', UserRound],
  ['livreurs', 'Livreurs', Truck],
  ['utilisateurs', 'Utilisateurs', ShieldCheck],
  ['suivi', 'Suivi public', ClipboardList],
  ['chat', 'Assistant IA', Sparkles],
]
const allowed = {
  GESTIONNAIRE: NAV.map((x) => x[0]),
  CLIENT: ['dashboard', 'colis', 'zones', 'destinataires', 'suivi', 'chat'],
  LIVREUR: ['dashboard', 'colis', 'suivi', 'chat'],
}
function Dashboard({ api, user, go }) {
  const [counts, setCounts] = useState(null),
    [error, setError] = useState(''),
    [version, setVersion] = useState(0)
  useEffect(() => {
    let live = true
    const path = parcelPath(user)
    Promise.all([
      api(path + query({ size: 1 })),
      ...statuses.map((s) => api(path + query({ size: 1, statut: s }))),
    ])
      .then((r) => {
        if (live) setCounts([r[0].total, ...r.slice(1).map((x) => x.total)])
      })
      .catch((e) => live && setError(e.message))
    return () => {
      live = false
    }
  }, [api, user, version])
  const metrics = counts
    ? [
        [
          Package,
          'Total des colis',
          counts[0],
          'Toutes les expéditions',
          'teal',
        ],
        [
          Warehouse,
          'En attente',
          counts[1] + counts[2] + counts[3],
          'Créés, collectés, en stock',
          'amber',
        ],
        [Truck, 'En transit', counts[4], 'En cours de livraison', 'blue'],
        [PackageCheck, 'Livrés', counts[5], 'Livraisons terminées', 'green'],
      ]
    : []
  return (
    <>
      <Header
        kicker="VOTRE ESPACE SMARTLOGI"
        title="Vue d’ensemble"
        description={
          'Bienvenue dans votre espace ' +
          labels[user.role].toLowerCase() +
          '. Suivez votre activité en temps réel.'
        }
        action={
          <Button kind="secondary" onClick={() => go('colis')}>
            Voir les colis <ArrowRight size={17} />
          </Button>
        }
      />
      <div className="dashboard-banner">
        <div>
          <span className="banner-tag">
            <i className="online-dot" /> ESPACE CONNECTÉ
          </span>
          <h2>Gardez une longueur d’avance.</h2>
          <p>
            Chaque livraison compte. Pilotez vos expéditions depuis un seul
            endroit.
          </p>
        </div>
        <div className="banner-graphic">
          <Package size={48} strokeWidth={1.4} />
          <div />
          <Truck size={50} strokeWidth={1.4} />
        </div>
      </div>
      <Alert message={error} />
      {!counts && !error ? (
        <Loading />
      ) : (
        <div className="metric-grid">
          {metrics.map(([Icon, title, n, sub, color]) => (
            <div className="metric-card" key={title}>
              <div className={'metric-icon ' + color}>
                <Icon size={22} />
              </div>
              <span>{title}</span>
              <strong>{n}</strong>
              <small>{sub}</small>
            </div>
          ))}
        </div>
      )}
      {counts && (
        <div className="overview-grid">
          <section className="panel flow-panel">
            <div className="panel-head">
              <div>
                <h2>Flux de livraison</h2>
                <p>Répartition par statut</p>
              </div>
              <BarChart3 size={20} />
            </div>
            <div className="bar-list">
              {statuses.map((s, i) => (
                <div className="bar-row" key={s}>
                  <span>{labels[s]}</span>
                  <div className="bar-track">
                    <div
                      className={'bar-fill status-' + i}
                      style={{
                        width:
                          (counts[0] ? (counts[i + 1] / counts[0]) * 100 : 0) +
                          '%',
                      }}
                    />
                  </div>
                  <strong>{counts[i + 1]}</strong>
                </div>
              ))}
            </div>
          </section>
          <section className="panel support-card">
            <div className="support-icon">
              <Sparkles size={26} />
            </div>
            <h2>Un besoin d’assistance ?</h2>
            <p>
              L'assistant SmartLogi vous explique les statuts et répond à vos
              questions de suivi.
            </p>
            <Button kind="secondary" onClick={() => go('chat')}>
              Ouvrir l’assistant <ArrowRight size={17} />
            </Button>
          </section>
        </div>
      )}
      <Parcels
        api={api}
        user={user}
        compact
        version={version}
        refresh={() => setVersion((x) => x + 1)}
      />
    </>
  )
}
export default function App() {
  const [token, setToken] = useState(
      () => sessionStorage.getItem('smartlogi_token') || '',
    ),
    [user, setUser] = useState(null),
    [screen, setScreen] = useState('public'),
    [page, setPage] = useState('dashboard'),
    [mobile, setMobile] = useState(false),
    [booting, setBooting] = useState(!!token),
    [notice, setNotice] = useState('')
  const logout = useCallback(() => {
    sessionStorage.removeItem('smartlogi_token')
    setToken('')
    setUser(null)
    setScreen('public')
    setPage('dashboard')
    setMobile(false)
  }, [])
  const api = useCallback(
    async (path, opts = {}) => {
      try {
        return await request(path, { ...opts, token })
      } catch (e) {
        if (e.status === 401) {
          logout()
          setNotice('Votre session a expiré. Reconnectez-vous.')
          setScreen('login')
        }
        throw e
      }
    },
    [token, logout],
  )
  useEffect(() => {
    if (!token) return
    let active = true
    request('/auth/me', { token })
      .then((u) => {
        if (active) {
          setUser(u)
          setScreen('private')
        }
      })
      .catch(() => {
        if (active) {
          logout()
          setNotice('Reconnectez-vous pour accéder à votre espace.')
        }
      })
      .finally(() => {
        if (active) setBooting(false)
      })
    return () => {
      active = false
    }
  }, [token, logout])
  function onLogin(t, u) {
    sessionStorage.setItem('smartlogi_token', t)
    setToken(t)
    setUser(u)
    setPage('dashboard')
    setNotice('')
    setScreen('private')
  }
  function go(p) {
    setPage(p)
    setMobile(false)
    window.scrollTo(0, 0)
  }
  if (booting) return <Loading />
  if (!user || screen !== 'private')
    return screen === 'login' ? (
      <>
        <Alert message={notice} />
        <Login onLogin={onLogin} back={() => setScreen('public')} />
      </>
    ) : (
      <PublicHome onLogin={() => setScreen('login')} />
    )
  const entries = NAV.filter(([key]) => allowed[user.role]?.includes(key))
  const current = entries.find(([key]) => key === page) || entries[0]
  return (
    <div className="app-shell">
      <aside className={'sidebar ' + (mobile ? 'sidebar-open' : '')}>
        <div className="side-top">
          <Brand light />
          <button
            className="mobile-close icon-btn"
            onClick={() => setMobile(false)}
            aria-label="Fermer le menu"
          >
            <X />
          </button>
        </div>
        <div className="side-section">ESPACE DE TRAVAIL</div>
        <nav className="side-nav">
          {entries.map(([key, label, Icon]) => (
            <button
              className={page === key ? 'active' : ''}
              key={key}
              onClick={() => go(key)}
            >
              <Icon size={19} />
              <span>{label}</span>
              {page === key && <ChevronRight size={16} />}
            </button>
          ))}
        </nav>
        <div className="side-bottom">
          <div className="side-note">
            <ShieldCheck size={20} />
            <div>
              <strong>Accès sécurisé</strong>
              <small>Session authentifiée</small>
            </div>
          </div>
          <button onClick={logout} className="logout">
            <LogOut size={19} /> Déconnexion
          </button>
        </div>
      </aside>
      {mobile && (
        <div className="nav-overlay" onClick={() => setMobile(false)} />
      )}
      <div className="main-shell">
        <header className="topbar">
          <div className="breadcrumb">
            <button
              className="menu-btn icon-btn"
              onClick={() => setMobile(true)}
              aria-label="Ouvrir le menu"
            >
              <Menu />
            </button>
            <span>SmartLogi</span>
            <ChevronRight size={15} />
            <strong>{current?.[1]}</strong>
          </div>
          <div className="profile">
            <span className="profile-avatar">
              {user.email.slice(0, 2).toUpperCase()}
            </span>
            <div>
              <strong>{user.email}</strong>
              <small>{labels[user.role]}</small>
            </div>
          </div>
        </header>
        <main className="workspace" key={page}>
          {page === 'dashboard' ? (
            <Dashboard api={api} user={user} go={go} />
          ) : page === 'colis' ? (
            <Parcels api={api} user={user} />
          ) : page === 'suivi' ? (
            <>
              <Header
                kicker="SUIVI"
                title="Suivi public"
                description="Retrouvez les informations publiques de n’importe quel colis par son numéro."
              />
              <Tracking />
            </>
          ) : page === 'chat' ? (
            <>
              <Header
                kicker="ASSISTANCE"
                title="Assistant intelligent"
                description="Posez vos questions à l’assistant SmartLogi."
              />
              <div className="chat-standalone">
                <Chat />
              </div>
            </>
          ) : (
            <Directory api={api} user={user} kind={page} />
          )}
        </main>
        <footer className="app-footer">
          SmartLogi SDMS <span>Gestion des livraisons · 2026</span>
        </footer>
      </div>
    </div>
  )
}
