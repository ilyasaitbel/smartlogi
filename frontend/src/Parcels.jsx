import React, { useEffect, useState } from 'react'
import {
  ArrowDown,
  ArrowRight,
  CalendarDays,
  Check,
  ChevronRight,
  Clipboard,
  Eye,
  Filter,
  MapPin,
  Package,
  Plus,
  Search,
  Truck,
  Upload,
  X,
} from 'lucide-react'
import { date, labels, parcelPath, query, request, statuses } from './api'
import {
  Alert,
  Badge,
  Button,
  Empty,
  Field,
  Header,
  Loading,
  Modal,
  Pagination,
  Timeline,
} from './components'

const demoMode = import.meta.env.VITE_DEMO_MODE === 'true'
const priorities = ['BASSE', 'NORMALE', 'HAUTE']
const newParcel = {
  description: '',
  poids: '',
  priorite: 'NORMALE',
  villedestination: '',
  iddestinataire: '',
  idzone: '',
  idclientexpediteur: '',
}
const listAll = async (api, path) => {
  // Les listes de choix suivent aussi la pagination du backend.
  const first = await api(path + query({ page: 1, size: 100 }))
  let items = first.items
  for (let page = 2; page <= first.pages; page++) {
    const data = await api(path + query({ page, size: 100 }))
    items = [...items, ...data.items]
  }
  return items
}
function Choice({ label, value, onChange, items, display, required = true }) {
  return (
    <Field label={label}>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={required}
      >
        <option value="">Sélectionner…</option>
        {items.map((item) => (
          <option key={item.id} value={item.id}>
            {display(item)}
          </option>
        ))}
      </select>
    </Field>
  )
}
export function ParcelForm({ api, user, item, close, refresh }) {
  const manager = user.role === 'GESTIONNAIRE',
    editing = !!item,
    priorityOnly = editing && item.statut !== 'CREE'
  const [form, setForm] = useState(
      item ? { ...newParcel, ...item } : newParcel,
    ),
    [zones, setZones] = useState([]),
    [clients, setClients] = useState([]),
    [dest, setDest] = useState([]),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false),
    [ready, setReady] = useState(priorityOnly)
  const [recipient, setRecipient] = useState({
      nom: '',
      prenom: '',
      email: '',
      telephone: '',
      adresse: '',
    }),
    [addRecipient, setAddRecipient] = useState(false)
  useEffect(() => {
    if (priorityOnly) return
    let active = true
    Promise.all([
      listAll(api, '/zones/'),
      manager && !editing ? listAll(api, '/clients/') : [],
      manager ? listAll(api, '/destinataires/') : [],
    ])
      .then(([z, c, d]) => {
        if (active) {
          setZones(z)
          setClients(c)
          setDest(d)
          setReady(true)
        }
      })
      .catch((e) => active && setError(e.message))
    return () => {
      active = false
    }
  }, [api, manager, editing, priorityOnly])
  function change(key, value) {
    setForm((f) => ({ ...f, [key]: value }))
  }
  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      let id = form.iddestinataire
      if (addRecipient) {
        const r = await api('/destinataires/', {
          method: 'POST',
          body: recipient,
        })
        id = r.id
        change('iddestinataire', id)
        setAddRecipient(false)
      }
      if (!priorityOnly && !id) throw new Error('Indiquez un destinataire.')
      const body = priorityOnly
        ? { priorite: form.priorite }
        : {
            description: form.description,
            poids: form.poids,
            priorite: form.priorite,
            villedestination: form.villedestination,
            iddestinataire: Number(id),
            idzone: Number(form.idzone),
          }
      if (manager && !editing)
        body.idclientexpediteur = Number(form.idclientexpediteur)
      await api(editing ? '/colis/' + item.id : parcelPath(user), {
        method: editing ? 'PATCH' : 'POST',
        body,
      })
      refresh()
      close()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <Modal
      title={editing ? 'Modifier le colis' : 'Nouveau colis'}
      desc="Les informations seront enregistrées dans SmartLogi."
      close={close}
    >
      <form className="form-grid" onSubmit={submit}>
        <Alert message={error} />
        {!ready ? (
          <Loading />
        ) : (
          <>
            {!priorityOnly && (
              <>
                <Field label="Description">
                  <textarea
                    required
                    value={form.description}
                    onChange={(e) => change('description', e.target.value)}
                    maxLength={500}
                    rows={2}
                  />
                </Field>
                <div className="two-columns">
                  <Field
                    label="Poids (kg)"
                    type="number"
                    step=".01"
                    min=".01"
                    max="99999999.99"
                    value={form.poids}
                    onChange={(e) => change('poids', e.target.value)}
                    required
                  />
                  <Field
                    label="Ville de destination"
                    value={form.villedestination}
                    onChange={(e) => change('villedestination', e.target.value)}
                    required
                    maxLength={100}
                  />
                </div>
                <Choice
                  label="Zone de livraison"
                  value={form.idzone}
                  onChange={(v) => change('idzone', v)}
                  items={zones}
                  display={(z) => z.nom + ' · ' + z.code_postal}
                />
                {manager && !editing && (
                  <Choice
                    label="Client expéditeur"
                    value={form.idclientexpediteur}
                    onChange={(v) => change('idclientexpediteur', v)}
                    items={clients}
                    display={(c) => c.nom + ' ' + c.prenom}
                  />
                )}
                {!addRecipient &&
                  (manager ? (
                    <Choice
                      label="Destinataire"
                      value={form.iddestinataire}
                      onChange={(v) => change('iddestinataire', v)}
                      items={dest}
                      display={(d) => d.nom + ' ' + d.prenom}
                    />
                  ) : (
                    <Field
                      label="ID du destinataire existant"
                      type="number"
                      min="1"
                      value={form.iddestinataire}
                      onChange={(e) => change('iddestinataire', e.target.value)}
                      required
                    />
                  ))}
                <button
                  type="button"
                  className="text-btn"
                  onClick={() => setAddRecipient((v) => !v)}
                >
                  {addRecipient ? <X size={16} /> : <Plus size={16} />}{' '}
                  {addRecipient
                    ? 'Choisir un destinataire existant'
                    : 'Créer un destinataire'}
                </button>
                {addRecipient && (
                  <div className="nested-form">
                    {Object.keys(recipient).map((key) => (
                      <Field
                        key={key}
                        label={
                          {
                            nom: 'Nom',
                            prenom: 'Prénom',
                            telephone: 'Téléphone',
                            email: 'E-mail',
                            adresse: 'Adresse',
                          }[key]
                        }
                        type={
                          key === 'email'
                            ? 'email'
                            : key === 'telephone'
                              ? 'tel'
                              : 'text'
                        }
                        value={recipient[key]}
                        onChange={(e) =>
                          setRecipient((r) => ({ ...r, [key]: e.target.value }))
                        }
                        required
                      />
                    ))}
                  </div>
                )}
              </>
            )}
            <Field label="Priorité">
              <select
                value={form.priorite}
                onChange={(e) => change('priorite', e.target.value)}
              >
                {priorities.map((p) => (
                  <option key={p} value={p}>
                    {labels[p]}
                  </option>
                ))}
              </select>
            </Field>
            <div className="modal-actions">
              <Button kind="secondary" type="button" onClick={close}>
                Annuler
              </Button>
              <Button disabled={busy} type="submit">
                {busy ? 'Enregistrement…' : 'Enregistrer'}
              </Button>
            </div>
          </>
        )}
      </form>
    </Modal>
  )
}
export function ParcelDetail({ api, user, item, close, refresh }) {
  const [parcel, setParcel] = useState(item),
    [history, setHistory] = useState([]),
    [drivers, setDrivers] = useState([]),
    [driver, setDriver] = useState(item.idlivreur || ''),
    [comment, setComment] = useState(''),
    [file, setFile] = useState(null),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false),
    [copied, setCopied] = useState(false)
  const manager = user.role === 'GESTIONNAIRE',
    delivery = user.role === 'LIVREUR',
    next = statuses[statuses.indexOf(parcel.statut) + 1],
    assignable = ['CREE', 'COLLECTE', 'EN_STOCK'].includes(parcel.statut)
  const reload = async () => {
    const h = manager
      ? await api('/colis/' + parcel.id + '/historique')
      : await request('/suivi/' + encodeURIComponent(parcel.numerosuivi))
    setHistory(manager ? h : h.etapes)
  }
  useEffect(() => {
    reload().catch((e) => setError(e.message))
    if (manager && assignable && !demoMode)
      listAll(api, '/livreurs/')
        .then((x) => setDrivers(x.filter((d) => d.id_zone === parcel.idzone)))
        .catch((e) => setError(e.message))
  }, [parcel.statut, parcel.idzone, parcel.idlivreur, parcel.preuve_deposee])
  async function mutate(path, method, body) {
    setBusy(true)
    setError('')
    try {
      const data = await api(path, { method, body })
      if (data) setParcel(data)
      refresh()
      await reload()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  async function proof() {
    try {
      const blob = await api('/colis/' + parcel.id + '/preuve', { blob: true })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'preuve-' + parcel.id
      a.click()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (e) {
      setError(e.message)
    }
  }
  async function copy() {
    try {
      await navigator.clipboard.writeText(parcel.numerosuivi)
      setCopied(true)
    } catch {
      setError('Impossible de copier. Sélectionnez le numéro manuellement.')
    }
  }
  return (
    <Modal
      title={'Colis #' + parcel.id}
      desc={parcel.description}
      close={close}
    >
      <Alert message={error} />
      <div className="detail-number">
        <span>
          <small>NUMÉRO DE SUIVI</small>
          <strong className="wrap">{parcel.numerosuivi}</strong>
        </span>
        <button
          className="icon-btn"
          onClick={copy}
          aria-label="Copier le numéro"
        >
          {copied ? <Check /> : <Clipboard />}
        </button>
      </div>
      <div className="detail-meta">
        <div>
          <small>Statut</small>
          <Badge value={parcel.statut} />
        </div>
        <div>
          <small>Destination</small>
          <strong>{parcel.villedestination}</strong>
        </div>
        <div>
          <small>Poids</small>
          <strong>{parcel.poids} kg</strong>
        </div>
        <div>
          <small>Priorité</small>
          <Badge value={parcel.priorite} />
        </div>
      </div>
      <h3>Progression de livraison</h3>
      <Timeline tracking={{ statut: parcel.statut, etapes: history }} />
      {manager && (
        <section className="action-box">
          <h3>Gestion du colis</h3>
          {assignable && !demoMode && (
            <form
              onSubmit={(e) => {
                e.preventDefault()
                mutate('/colis/' + parcel.id + '/affectation', 'PUT', {
                  idlivreur: driver ? Number(driver) : null,
                })
              }}
            >
              <Choice
                label="Livreur de la zone"
                value={driver}
                onChange={setDriver}
                items={drivers}
                display={(d) => d.nom + ' ' + d.prenom}
                required={false}
              />
              <Button disabled={busy} type="submit">
                Enregistrer l'affectation
              </Button>
            </form>
          )}
          {parcel.preuve_deposee && (
            <Button kind="secondary" onClick={proof}>
              Télécharger la preuve
            </Button>
          )}
          <div className="history-list">
            <h4>Historique interne</h4>
            {history.map((h, i) => (
              <div key={i}>
                <Badge value={h.statut} />
                <small>
                  {date(h.datechangement)} ·{' '}
                  {h.commentaire || 'Sans commentaire'}
                </small>
              </div>
            ))}
          </div>
        </section>
      )}
      {delivery && next && !demoMode && (
        <section className="action-box">
          <h3>Mettre à jour le statut</h3>
          {parcel.statut === 'EN_TRANSIT' && (
            <form
              onSubmit={(e) => {
                e.preventDefault()
                const body = new FormData()
                body.append('fichier', file)
                mutate(
                  '/livreurs/' +
                    user.id_livreur +
                    '/colis/' +
                    parcel.id +
                    '/preuve',
                  'PUT',
                  body,
                )
              }}
            >
              <Field
                label="Preuve de livraison (PNG, JPG ou PDF, 5 Mo max)"
                type="file"
                accept=".jpeg,.jpg,.png,.pdf"
                onChange={(e) => setFile(e.target.files[0])}
                required
              />
              <Button kind="secondary" disabled={busy || !file} type="submit">
                <Upload size={16} /> Déposer la preuve
              </Button>
              {parcel.preuve_deposee && <small>Preuve enregistrée</small>}
            </form>
          )}
          <Field label="Commentaire (facultatif)">
            <textarea
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              maxLength={500}
            />
          </Field>
          <Button
            disabled={busy || (next === 'LIVRE' && !parcel.preuve_deposee)}
            onClick={() =>
              mutate(
                '/livreurs/' +
                  user.id_livreur +
                  '/colis/' +
                  parcel.id +
                  '/statut',
                'PATCH',
                { statut: next, commentaire: comment || null },
              )
            }
          >
            Marquer {labels[next].toLowerCase()} <ArrowRight size={17} />
          </Button>
        </section>
      )}
    </Modal>
  )
}
export function Parcels({
  api,
  user,
  compact = false,
  version = 0,
  refresh = () => {},
  onCreate,
}) {
  const manager = user.role === 'GESTIONNAIRE',
    canCreate = !demoMode && (manager || user.role === 'CLIENT')
  const [page, setPage] = useState(1),
    [search, setSearch] = useState(''),
    [status, setStatus] = useState(''),
    [priority, setPriority] = useState(''),
    [sort, setSort] = useState('-datecreation'),
    [data, setData] = useState({ items: [], total: 0, pages: 0 }),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(''),
    [modal, setModal] = useState(null),
    [rev, setRev] = useState(0),
    [deletion, setDeletion] = useState(null),
    [busy, setBusy] = useState(false)
  const reload = () => {
    setRev((v) => v + 1)
    refresh()
  }
  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    setError('')
    const timer = setTimeout(() => {
      api(
        parcelPath(user) +
          query({
            page,
            size: compact ? 5 : 10,
            q: search,
            statut: status,
            priorite: priority,
            sort,
          }),
        { signal: controller.signal },
      )
        .then((r) => {
          setData(r)
          if (page > Math.max(r.pages, 1)) setPage(Math.max(r.pages, 1))
        })
        .catch((e) => {
          if (e.name !== 'AbortError') setError(e.message)
        })
        .finally(() => {
          if (!controller.signal.aborted) setLoading(false)
        })
    }, 150)
    return () => {
      clearTimeout(timer)
      controller.abort()
    }
  }, [api, user, page, search, status, priority, sort, rev, compact, version])
  async function remove() {
    setBusy(true)
    try {
      await api('/colis/' + deletion.id, { method: 'DELETE' })
      setDeletion(null)
      reload()
    } catch (e) {
      setError(e.message)
      setDeletion(null)
    } finally {
      setBusy(false)
    }
  }
  return (
    <>
      {!compact && (
        <Header
          kicker="EXPÉDITIONS"
          title={manager ? 'Gestion des colis' : 'Mes colis'}
          description="Consultez vos expéditions et suivez leur progression."
          action={
            canCreate && (
              <Button onClick={() => setModal({ type: 'create' })}>
                <Plus size={19} /> Nouveau colis
              </Button>
            )
          }
        />
      )}
      <section className="panel table-panel">
        <div className="panel-head">
          <div>
            <h2>{compact ? 'Expéditions récentes' : 'Liste des colis'}</h2>
            <p>
              {data.total} colis enregistré{data.total !== 1 ? 's' : ''}
            </p>
          </div>
          {compact && canCreate && (
            <Button
              kind="secondary"
              onClick={() => setModal({ type: 'create' })}
            >
              <Plus size={16} /> Nouveau colis
            </Button>
          )}
        </div>
        {!compact && (
          <div className="toolbar">
            <label className="search-box">
              <Search size={18} />
              <input
                value={search}
                onChange={(e) => {
                  setSearch(e.target.value)
                  setPage(1)
                }}
                aria-label="Rechercher un colis"
                placeholder="Rechercher un colis…"
                maxLength={100}
              />
            </label>
            <select
              aria-label="Statut"
              value={status}
              onChange={(e) => {
                setStatus(e.target.value)
                setPage(1)
              }}
            >
              <option value="">Tous les statuts</option>
              {statuses.map((s) => (
                <option value={s} key={s}>
                  {labels[s]}
                </option>
              ))}
            </select>
            <select
              aria-label="Priorité"
              value={priority}
              onChange={(e) => {
                setPriority(e.target.value)
                setPage(1)
              }}
            >
              <option value="">Toutes priorités</option>
              {priorities.map((p) => (
                <option value={p} key={p}>
                  {labels[p]}
                </option>
              ))}
            </select>
            <select
              aria-label="Tri"
              value={sort}
              onChange={(e) => {
                setSort(e.target.value)
                setPage(1)
              }}
            >
              <option value="-datecreation">Plus récents</option>
              <option value="datecreation">Plus anciens</option>
              <option value="villedestination">Ville A–Z</option>
              <option value="-poids">Poids décroissant</option>
            </select>
          </div>
        )}
        <Alert message={error} />
        {!compact && (search || status || priority || sort !== '-datecreation') && (
          <div className="filter-summary">
            <span><Filter size={14}/> Filtres actifs</span>
            <button className="text-btn" onClick={() => { setSearch(''); setStatus(''); setPriority(''); setSort('-datecreation'); setPage(1) }}>
              <X size={14}/> Réinitialiser
            </button>
          </div>
        )}
        {loading ? (
          <Loading />
        ) : data.items.length === 0 ? (
          <Empty
            title="Aucun colis trouvé"
            text={search || status || priority ? "Essayez d’autres filtres ou réinitialisez la recherche." : "Vos expéditions apparaîtront ici."}
          />
        ) : (
          <div className="table-scroll">
            <table className="parcels-table">
              <thead>
                <tr>
                  <th>Colis</th>
                  <th>Destination</th>
                  <th>Statut</th>
                  <th>Priorité</th>
                  <th>Date</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((p) => (
                  <tr key={p.id}>
                    <td>
                      <div className="parcel-cell">
                        <div className="mini-icon">
                          <Package size={18} />
                        </div>
                        <div>
                          <strong>{p.description}</strong>
                          <small title={p.numerosuivi}>
                            {p.numerosuivi}
                          </small>
                        </div>
                      </div>
                    </td>
                    <td data-label="Destination">{p.villedestination}</td>
                    <td data-label="Statut">
                      <Badge value={p.statut} />
                    </td>
                    <td data-label="Priorité">
                      <Badge value={p.priorite} />
                    </td>
                    <td data-label="Date">{date(p.datecreation)}</td>
                    <td data-label="Actions">
                      <div className="row-actions">
                        <button
                          className="icon-btn"
                          onClick={() => setModal({ type: 'detail', item: p })}
                          title="Voir le colis"
                          aria-label="Voir le colis"
                        >
                          <Eye size={17} />
                        </button>
                        {manager && !demoMode && p.statut !== 'LIVRE' && (
                          <button
                            className="text-btn small"
                            onClick={() => setModal({ type: 'edit', item: p })}
                          >
                            Modifier
                          </button>
                        )}
                        {manager && !demoMode && p.statut === 'CREE' && !compact && (
                          <button
                            className="text-btn danger small"
                            onClick={() => setDeletion(p)}
                          >
                            Supprimer
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination data={data} page={page} setPage={setPage} />
      </section>
      {modal &&
        (modal.type === 'detail' ? (
          <ParcelDetail
            api={api}
            user={user}
            item={modal.item}
            close={() => setModal(null)}
            refresh={reload}
          />
        ) : (
          <ParcelForm
            api={api}
            user={user}
            item={modal.item}
            close={() => setModal(null)}
            refresh={reload}
          />
        ))}
      {deletion && (
        <Modal
          title="Supprimer ce colis ?"
          desc="Cette action supprime également son historique."
          close={() => setDeletion(null)}
        >
          <p>{deletion.description}</p>
          <div className="modal-actions">
            <Button kind="secondary" onClick={() => setDeletion(null)}>
              Annuler
            </Button>
            <Button kind="danger-btn" disabled={busy} onClick={remove}>
              Supprimer
            </Button>
          </div>
        </Modal>
      )}
    </>
  )
}
