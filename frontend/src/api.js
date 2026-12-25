// Une seule fonction HTTP : le token reste dans la session du navigateur.
const BASE = import.meta.env?.VITE_API_URL || '/api'
export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}
export async function request(
  path,
  { token, method = 'GET', body, signal, blob = false } = {},
) {
  const headers = {}
  if (token) headers.Authorization = 'Bearer ' + token
  let payload = body
  if (
    body &&
    !(body instanceof FormData) &&
    !(body instanceof URLSearchParams)
  ) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  let response
  try {
    response = await fetch(BASE + path, {
      method,
      headers,
      body: payload,
      signal,
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new ApiError(
      'Connexion à SmartLogi impossible. Vérifiez le serveur.',
      0,
    )
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    const details = data.error?.details?.map((d) => d.message).join(' · ')
    throw new ApiError(
      [data.error?.message || 'Erreur HTTP ' + response.status, details]
        .filter(Boolean)
        .join(' — '),
      response.status,
    )
  }
  if (response.status === 204) return null
  return blob ? response.blob() : response.json()
}
export const statuses = ['CREE', 'COLLECTE', 'EN_STOCK', 'EN_TRANSIT', 'LIVRE']
export const labels = {
  CREE: 'Créé',
  COLLECTE: 'Collecté',
  EN_STOCK: 'En stock',
  EN_TRANSIT: 'En transit',
  LIVRE: 'Livré',
  BASSE: 'Basse',
  NORMALE: 'Normale',
  HAUTE: 'Haute',
  GESTIONNAIRE: 'Gestionnaire',
  CLIENT: 'Client expéditeur',
  LIVREUR: 'Livreur',
}
export function parcelPath(user) {
  if (user.role === 'CLIENT')
    return '/clients/' + user.id_client_expediteur + '/colis'
  if (user.role === 'LIVREUR') return '/livreurs/' + user.id_livreur + '/colis'
  return '/colis/'
}
export const date = (value) =>
  value
    ? new Date(value).toLocaleDateString('fr-FR', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
      })
    : '—'
export const query = (params) =>
  '?' +
  new URLSearchParams(
    Object.entries(params).filter(([, value]) => value !== '' && value != null),
  )
