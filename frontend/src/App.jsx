import React, { useCallback, useEffect, useState } from 'react'
import {
  ArrowRight,
  BarChart3,
  ChevronRight,
  ClipboardList,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  Package,
  PackageCheck,
  RefreshCw,
  CalendarDays,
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
const STATUS_COLORS = ['#a0a6cb', '#e6a454', '#d5be55', '#508be0', '#179d79']
const formatNumber = new Intl.NumberFormat('fr-FR')
const demoMode = import.meta.env.VITE_DEMO_MODE === 'true'

function Distribution({ counts }) {
  const total = counts[0]
  let offset = 0
  // Les graphiques représentent les données réelles de l'API, pas des chiffres statiques.
  const stops = statuses.map((_, index) => {
    const start = offset
    offset += total ? counts[index + 1] / total * 100 : 0
    return STATUS_COLORS[index] + ' ' + start + '% ' + offset + '%'
  })
  return (
    <section className="panel flow-panel">
      <div className="panel-head">
        <div>
          <span className="eyebrow">INDICATEURS DE PERFORMANCE</span>
          <h2>Flux de livraison</h2>
          <p>Répartition actuelle de vos expéditions</p>
        </div>
        <span className="chart-icon"><BarChart3 size={20} /></span>
      </div>
      <div className="distribution">
        <div className="donut" style={{ background: total ? 'conic-gradient(' + stops.join(',') + ')' : '#e6ebe9' }}
          role="img" aria-label={statuses.map((s, i) => labels[s] + ' : ' + counts[i + 1]).join(', ')}>
          <div className="donut-center">
            <strong>{formatNumber.format(total)}</strong>
            <span>Total colis</span>
          </div>
        </div>
        <div className="bar-list">
          {statuses.map((s, i) => (
            <div className="bar-row" key={s}>
              <span className="status-legend"><i style={{ background: STATUS_COLORS[i] }} />{labels[s]}</span>
              <div className="bar-track">
                <div className="bar-fill" style={{ background: STATUS_COLORS[i], width: (total ? counts[i + 1] / total * 100 : 0) + '%' }} />
              </div>
              <strong>{formatNumber.format(counts[i + 1])}</strong>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

function Dashboard({ api, user, go }) {
  const [counts, setCounts] = useState(null),
    [error, setError] = useState(''),
    [version, setVersion] = useState(0),
    [busy, setBusy] = useState(true),
    [updated, setUpdated] = useState(null)
  useEffect(() => {
    let live = true
    setBusy(true)
    setError('')
    const path = parcelPath(user)
    Promise.all([
      api(path + query({ size: 1 })),
      ...statuses.map((s) => api(path + query({ size: 1, statut: s }))),
    ])
      .then((r) => {
        if (live) {
          setCounts([r[0].total, ...r.slice(1).map((x) => x.total)])
          setUpdated(new Date())
        }
      })
      .catch((e) => live && setError(e.message))
      .finally(() => live && setBusy(false))
    return () => { live = false }
  }, [api, user, version])
  const metrics = counts
    ? [
        [Package, 'Total des colis', counts[0], 'Toutes les expéditions', 'teal'],
        [Warehouse, 'En attente', counts[1] + counts[2] + counts[3], 'Créés, collectés, en stock', 'amber'],
        [Truck, 'En transit', counts[4], 'En cours de livraison', 'blue'],
        [PackageCheck, 'Livrés', counts[5], 'Livraisons terminées', 'green'],
      ]
    : []
  const deliveryRate = counts?.[0] ? Math.round(counts[5] / counts[0] * 100) : 0
  const today = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }).format(new Date())
  const roleCopy = {
    GESTIONNAIRE: ['Votre centre de pilotage.', 'Supervisez les colis, les équipes et les zones de livraison.', 'Gérer les colis'],
    CLIENT: ['Vos expéditions, en un coup d’œil.', 'Retrouvez vos expéditions et suivez leur progression.', 'Mes expéditions'],
    LIVREUR: ['Votre tournée commence ici.', 'Retrouvez les colis qui vous sont confiés et leur progression.', 'Mes livraisons'],
  }[user.role]
  return (
    <>
      <Header
        kicker="TABLEAU DE BORD"
        title="Vue d’ensemble"
        description={'Bienvenue dans votre espace ' + labels[user.role].toLowerCase() + '.'}
        action={
          <div className="header-actions">
            <span className="date-chip"><CalendarDays size={16} />{today}</span>
            <Button kind="secondary" disabled={busy} onClick={() => setVersion((x) => x + 1)}>
              <RefreshCw size={16} className={busy ? 'spin' : ''} /> Actualiser
            </Button>
          </div>
        }
      />
      <div className="dashboard-banner">
        <div className="dashboard-banner-copy">
          <span className="banner-tag"><ShieldCheck size={13} /> ESPACE SÉCURISÉ</span>
          <h2>{roleCopy[0]}</h2>
          <p>{roleCopy[1]}</p>
          <Button className="banner-action" onClick={() => go('colis')}>
            {roleCopy[2]} <ArrowRight size={17} />
          </Button>
        </div>
        <div className="banner-graphic" aria-hidden="true">
          <svg viewBox="0 0 300 130" className="banner-route">
            <path d="M18 101H100Q120 101 120 80V50Q120 28 143 28H281" fill="none" stroke="#91d9bf" strokeWidth="2" strokeDasharray="5 7" strokeLinecap="round"/>
            <circle cx="18" cy="101" r="5" fill="#9be2c0"/>
            <circle cx="281" cy="28" r="5" fill="#9be2c0"/>
          </svg>
          <span className="route-icon route-package"><Package size={38} strokeWidth={1.6} /></span>
          <span className="route-icon route-truck"><Truck size={42} strokeWidth={1.6}/></span>
          <span className="route-icon route-check"><PackageCheck size={25}/></span>
        </div>
      </div>
      <div className="metrics-heading">
        <h2>Votre activité</h2>
        {updated && <span><i className="online-dot" /> Actualisé à {updated.toLocaleTimeString('fr-FR', {hour: '2-digit', minute: '2-digit'})}</span>}
      </div>
      <Alert message={error} />
      {!counts && busy ? (
        <div className="metric-grid" aria-busy="true" aria-label="Chargement des indicateurs">
          {statuses.slice(0, 4).map((s) => <div key={s} className="metric-card metric-skeleton"><i/><i/><i/></div>)}
        </div>
      ) : counts ? (
        <div className="metric-grid">
          {metrics.map(([Icon, title, n, sub, color]) => (
            <div className="metric-card" key={title}>
              <div className="metric-top">
                <div className={'metric-icon ' + color}><Icon size={21} /></div>
                <span className="metric-ratio">{counts[0] ? Math.round(n / counts[0] * 100) : 0} %</span>
              </div>
              <span>{title}</span>
              <strong>{formatNumber.format(n)}</strong>
              <small>{sub}</small>
              <div className={'metric-progress ' + color}><i style={{width: (counts[0] ? n / counts[0] * 100 : 0) + '%'}}/></div>
            </div>
          ))}
        </div>
      ) : null}
      {counts && (
        <div className="overview-grid">
          <Distribution counts={counts}/>
          <section className="panel support-card">
            <span className="eyebrow">OBJECTIF LIVRAISON</span>
            <div className="delivery-rate">
              <div><span>Taux de livraison</span><strong>{deliveryRate}<small>%</small></strong></div>
              <div className="support-icon"><PackageCheck size={26} /></div>
            </div>
            <div className="delivery-meter" aria-hidden="true"><i style={{width: deliveryRate + '%'}}/></div>
            <p>{counts[5]} colis livrés sur {counts[0]} au total.</p>
            <div className="assistant-callout">
              <Sparkles size={22}/>
              <div><strong>Assistant SmartLogi</strong><p>Une question sur vos colis ou leur suivi ?</p></div>
              <Button kind="secondary" onClick={() => go('chat')} aria-label="Ouvrir l’assistant"><ArrowRight size={17}/></Button>
            </div>
          </section>
        </div>
      )}
      <Parcels api={api} user={user} compact version={version} refresh={() => setVersion((x) => x + 1)} />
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
    <div className="app-shell"><a className="skip-link" href="#main-content">Aller au contenu</a>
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
        <div className="workspace-switch"><div className="workspace-letter">S</div><div><strong>SmartLogi SDMS</strong><small>{labels[user.role]}</small></div><ShieldCheck size={15}/></div><div className="side-section">ESPACE DE TRAVAIL</div>
        <nav className="side-nav" aria-label="Navigation principale">
          {entries.map(([key, label, Icon]) => (
            <button
              className={page === key ? 'active' : ''}
              aria-current={page === key ? 'page' : undefined}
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
              aria-label="Ouvrir le menu" aria-expanded={mobile}
            >
              <Menu />
            </button>
            <span>SmartLogi</span>
            <ChevronRight size={15} />
            <strong>{current?.[1]}</strong>
          </div>
          <div className="topbar-right"><span className="connection-status"><i className="online-dot"/> Session active</span><div className="profile">
            <span className="profile-avatar">
              {user.email.slice(0, 2).toUpperCase()}
            </span>
            <div>
              <strong>{user.email}</strong>
              <small>{labels[user.role]}</small>
            </div>
          </div></div>
        </header>
        <main id="main-content" className="workspace" key={page}>
          {demoMode && <div className="demo-notice" role="status"><ShieldCheck size={17}/><span><strong>Mode démonstration</strong> · Données fictives. Les modifications sont désactivées.</span></div>}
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
