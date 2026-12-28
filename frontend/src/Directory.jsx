import React, { useEffect, useState } from 'react'
import { Edit3, MapPin, Plus, Search, Trash2, UserRound } from 'lucide-react'
import { date, labels, query } from './api'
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
} from './components'

const demoMode = import.meta.env.VITE_DEMO_MODE === 'true'
const person = [
  ['nom', 'Nom'],
  ['prenom', 'Prénom'],
  ['email', 'E-mail', 'email'],
  ['telephone', 'Téléphone', 'tel'],
  ['adresse', 'Adresse'],
]
const config = {
  zones: {
    title: 'Zones de livraison',
    singular: 'zone',
    path: '/zones/',
    fields: [
      ['nom', 'Nom de la zone'],
      ['code_postal', 'Code postal'],
    ],
    columns: [
      ['nom', 'Zone'],
      ['code_postal', 'Code postal'],
    ],
  },
  clients: {
    title: 'Clients expéditeurs',
    singular: 'client',
    path: '/clients/',
    fields: person,
    columns: [
      ['nom', 'Nom'],
      ['prenom', 'Prénom'],
      ['email', 'E-mail'],
      ['telephone', 'Téléphone'],
      ['adresse', 'Adresse'],
    ],
  },
  destinataires: {
    title: 'Destinataires',
    singular: 'destinataire',
    path: '/destinataires/',
    fields: person,
    columns: [
      ['nom', 'Nom'],
      ['prenom', 'Prénom'],
      ['email', 'E-mail'],
      ['telephone', 'Téléphone'],
      ['adresse', 'Adresse'],
    ],
  },
  livreurs: {
    title: 'Livreurs',
    singular: 'livreur',
    path: '/livreurs/',
    fields: [
      ['nom', 'Nom'],
      ['prenom', 'Prénom'],
      ['telephone', 'Téléphone', 'tel'],
      ['vehicule', 'Véhicule'],
      ['id_zone', 'Zone (ID)', 'number'],
    ],
    columns: [
      ['nom', 'Nom'],
      ['prenom', 'Prénom'],
      ['telephone', 'Téléphone'],
      ['vehicule', 'Véhicule'],
      ['id_zone', 'Zone'],
    ],
  },
  utilisateurs: {
    title: 'Comptes utilisateurs',
    singular: 'compte',
    path: '/utilisateurs',
    fields: [
      ['email', 'E-mail', 'email'],
      ['mot_de_passe', 'Mot de passe', 'password'],
      ['role', 'Rôle'],
    ],
    columns: [
      ['email', 'E-mail'],
      ['role', 'Rôle'],
      ['id_livreur', 'ID livreur'],
      ['id_client_expediteur', 'ID client'],
      ['date_creation', 'Création'],
    ],
  },
}
const itemPath = (c, id) => c.path.replace(/\/$/, '') + '/' + id
function DirectoryForm({ api, c, kind, item, onClose, onDone }) {
  const [values, setValues] = useState({
      ...Object.fromEntries(c.fields.map(([key]) => [key, item?.[key] ?? ''])),
      ...(kind === 'utilisateurs'
        ? { role: 'CLIENT', id_livreur: '', id_client_expediteur: '' }
        : {}),
    }),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false),
    [options, setOptions] = useState([])
  function change(k, v) {
    setValues((x) => ({ ...x, [k]: v }))
  }
  useEffect(() => {
    let path =
      kind === 'livreurs'
        ? '/zones/'
        : kind === 'utilisateurs'
          ? values.role === 'LIVREUR'
            ? '/livreurs/'
            : values.role === 'CLIENT'
              ? '/clients/'
              : null
          : null
    setOptions([])
    if (path)
      api(path + query({ page: 1, size: 100 }))
        .then((x) => setOptions(x.items))
        .catch((e) => setError(e.message))
  }, [api, kind, values.role])
  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      const body = Object.fromEntries(
        c.fields.map(([key, , type]) => [
          key,
          type === 'number' ? Number(values[key]) : values[key],
        ]),
      )
      if (kind === 'utilisateurs') {
        if (values.role === 'CLIENT')
          body.id_client_expediteur = Number(values.id_client_expediteur)
        if (values.role === 'LIVREUR')
          body.id_livreur = Number(values.id_livreur)
      }
      const result = await api(item ? itemPath(c, item.id) : c.path, {
        method: item ? 'PUT' : 'POST',
        body,
      })
      onDone(result)
      onClose()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <Modal
      title={(item ? 'Modifier : ' : 'Ajouter : ') + c.singular}
      close={onClose}
    >
      <form className="form-grid" onSubmit={submit}>
        <Alert message={error} />
        {c.fields.map(([key, label, type]) =>
          key === 'role' ? (
            <Field label={label} key={key}>
              <select
                value={values.role}
                onChange={(e) => change(key, e.target.value)}
              >
                {['CLIENT', 'LIVREUR', 'GESTIONNAIRE'].map((r) => (
                  <option key={r} value={r}>
                    {labels[r]}
                  </option>
                ))}
              </select>
            </Field>
          ) : key === 'id_zone' ? (
            <Field label="Zone" key={key}>
              <select
                required
                value={values[key]}
                onChange={(e) => change(key, e.target.value)}
              >
                <option value="">Sélectionner une zone</option>
                {options.map((x) => (
                  <option key={x.id} value={x.id}>
                    {x.nom}
                  </option>
                ))}
              </select>
            </Field>
          ) : (
            <Field
              key={key}
              label={label}
              value={values[key]}
              type={type || 'text'}
              onChange={(e) => change(key, e.target.value)}
              required
              minLength={key === 'mot_de_passe' ? 8 : undefined}
              pattern={key === 'code_postal' ? '[0-9]{5}' : undefined}
              autoComplete={key === 'mot_de_passe' ? 'new-password' : undefined}
            />
          ),
        )}
        {kind === 'utilisateurs' && values.role !== 'GESTIONNAIRE' && (
          <Field label="Fiche liée">
            <select
              required
              value={
                values[
                  values.role === 'LIVREUR'
                    ? 'id_livreur'
                    : 'id_client_expediteur'
                ]
              }
              onChange={(e) =>
                change(
                  values.role === 'LIVREUR'
                    ? 'id_livreur'
                    : 'id_client_expediteur',
                  e.target.value,
                )
              }
            >
              <option value="">Sélectionner…</option>
              {options.map((x) => (
                <option key={x.id} value={x.id}>
                  {x.nom + ' ' + x.prenom}
                </option>
              ))}
            </select>
          </Field>
        )}
        <div className="modal-actions">
          <Button kind="secondary" type="button" onClick={onClose}>
            Annuler
          </Button>
          <Button disabled={busy} type="submit">
            {busy ? 'Enregistrement…' : 'Enregistrer'}
          </Button>
        </div>
      </form>
    </Modal>
  )
}
export default function Directory({ api, user, kind }) {
  const c = config[kind],
    manager = user.role === 'GESTIONNAIRE',
    createOnly = user.role === 'CLIENT' && kind === 'destinataires',
    readOnly = demoMode || (!manager && !createOnly)
  const [data, setData] = useState({ items: [], pages: 0, total: 0 }),
    [page, setPage] = useState(1),
    [search, setSearch] = useState(''),
    [role, setRole] = useState(''),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(''),
    [revision, setRevision] = useState(0),
    [form, setForm] = useState(null),
    [deletion, setDeletion] = useState(null),
    [busy, setBusy] = useState(false),
    [created, setCreated] = useState(null)
  const reload = () => setRevision((r) => r + 1)
  useEffect(() => {
    if (createOnly) return
    const ctrl = new AbortController()
    setLoading(true)
    setError('')
    const timer = setTimeout(
      () =>
        api(
          c.path +
            query({
              page,
              size: 10,
              ...(kind === 'utilisateurs' ? { role } : { q: search }),
            }),
          { signal: ctrl.signal },
        )
          .then((r) => {
            setData(r)
            if (page > Math.max(r.pages, 1)) setPage(Math.max(r.pages, 1))
          })
          .catch((e) => e.name !== 'AbortError' && setError(e.message))
          .finally(() => !ctrl.signal.aborted && setLoading(false)),
      150,
    )
    return () => {
      clearTimeout(timer)
      ctrl.abort()
    }
  }, [api, c.path, kind, page, search, role, revision, createOnly])
  async function remove() {
    setBusy(true)
    try {
      await api(itemPath(c, deletion.id), { method: 'DELETE' })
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
      <Header
        kicker="GESTION"
        title={c.title}
        description={
          readOnly
            ? 'Consultez les informations disponibles.'
            : createOnly
              ? 'Créez les destinataires de vos prochaines expéditions.'
              : 'Organisez et gérez vos données métier.'
        }
        action={
          !readOnly && (
            <Button onClick={() => setForm({})}>
              <Plus size={18} /> Ajouter
            </Button>
          )
        }
      />
      <section className="panel table-panel">
        <div className="panel-head">
          <div>
            <h2>{c.title}</h2>
            <p>
              {createOnly
                ? 'La liste globale est réservée aux gestionnaires.'
                : data.total + ' enregistrement(s)'}
            </p>
          </div>
        </div>
        <Alert message={error} />
        {createOnly ? (
          <div className="empty">
            <div className="empty-icon">
              <UserRound />
            </div>
            <strong>{demoMode ? 'Gestion des destinataires' : 'Créer un destinataire'}</strong>
            <span>{demoMode ? 'La création est disponible dans la version complète.' : 'Vous pouvez utiliser son ID sur un nouveau colis.'}</span>
            {created && (
              <div className="success-message" role="status">
                Destinataire créé : ID <strong>{created.id}</strong> ·{' '}
                {created.nom} {created.prenom}
              </div>
            )}
            {!demoMode && <Button onClick={() => setForm({})}>
              <Plus size={18} /> Ajouter un destinataire
            </Button>}
          </div>
        ) : (
          <>
            <div className="toolbar">
              {kind === 'utilisateurs' ? (
                <select aria-label="Filtrer par rôle"
                  value={role}
                  onChange={(e) => {
                    setRole(e.target.value)
                    setPage(1)
                  }}
                >
                  <option value="">Tous les rôles</option>
                  {['GESTIONNAIRE', 'CLIENT', 'LIVREUR'].map((r) => (
                    <option key={r} value={r}>
                      {labels[r]}
                    </option>
                  ))}
                </select>
              ) : (
                <label className="search-box">
                  <Search size={18} />
                  <input
                    value={search}
                    onChange={(e) => {
                      setSearch(e.target.value)
                      setPage(1)
                    }}
                    aria-label="Rechercher"
                    placeholder="Rechercher…"
                    maxLength={100}
                  />
                </label>
              )}
            </div>
            {loading ? (
              <Loading />
            ) : !data.items.length ? (
              <Empty />
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      {c.columns.map(([key, label]) => (
                        <th key={key}>{label}</th>
                      ))}
                      {manager && !demoMode && <th>Actions</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {data.items.map((item) => (
                      <tr key={item.id}>
                        <td>#{item.id}</td>
                        {c.columns.map(([key]) => (
                          <td key={key}>
                            {key === 'role' ? (
                              <Badge value={item[key]} />
                            ) : key === 'date_creation' ? (
                              date(item[key])
                            ) : (
                              (item[key] ?? '—')
                            )}
                          </td>
                        ))}
                        {manager && !demoMode && (
                          <td>
                            <div className="row-actions">
                              {kind !== 'utilisateurs' && (
                                <button
                                  className="icon-btn"
                                  title="Modifier"
                                  onClick={() => setForm({ item })}
                                  aria-label="Modifier"
                                >
                                  <Edit3 size={17} />
                                </button>
                              )}
                              {!(
                                kind === 'utilisateurs' && item.id === user.id
                              ) && (
                                <button
                                  className="icon-btn danger"
                                  title="Supprimer"
                                  onClick={() => setDeletion(item)}
                                  aria-label="Supprimer"
                                >
                                  <Trash2 size={17} />
                                </button>
                              )}
                            </div>
                          </td>
                        )}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            <Pagination data={data} page={page} setPage={setPage} />
          </>
        )}
      </section>
      {form && (
        <DirectoryForm
          api={api}
          c={c}
          kind={kind}
          item={form.item}
          onClose={() => setForm(null)}
          onDone={(result) => {
            setCreated(result)
            reload()
          }}
        />
      )}
      {deletion && (
        <Modal
          title="Confirmer la suppression ?"
          desc="Les règles du backend protègent les fiches liées et les comptes actifs."
          close={() => setDeletion(null)}
        >
          <p>
            Supprimer {c.singular} #{deletion.id} ?
          </p>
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
