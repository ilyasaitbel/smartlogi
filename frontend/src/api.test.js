import { test } from 'node:test'
import assert from 'node:assert/strict'
import { request, parcelPath, query, ApiError } from './api.js'

test('Chaque rôle utilise uniquement sa route de colis', () => {
  assert.equal(parcelPath({ role: 'GESTIONNAIRE' }), '/colis/')
  assert.equal(
    parcelPath({ role: 'CLIENT', id_client_expediteur: 4 }),
    '/clients/4/colis',
  )
  assert.equal(
    parcelPath({ role: 'LIVREUR', id_livreur: 7 }),
    '/livreurs/7/colis',
  )
})
test('Les filtres vides ne sont pas envoyés', () => {
  assert.equal(
    query({ page: 1, size: 10, q: '', statut: 'LIVRE', priorite: null }),
    '?page=1&size=10&statut=LIVRE',
  )
})
test('Le client HTTP transmet le token et encode le JSON', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url, opts) => {
    assert.equal(url, '/api/colis/')
    assert.equal(opts.headers.Authorization, 'Bearer token-factice')
    assert.equal(opts.headers['Content-Type'], 'application/json')
    assert.equal(opts.body, JSON.stringify({ priorite: 'HAUTE' }))
    return new Response(JSON.stringify({ id: 1 }), { status: 201 })
  })
  assert.deepEqual(
    await request('/colis/', {
      token: 'token-factice',
      method: 'POST',
      body: { priorite: 'HAUTE' },
    }),
    { id: 1 },
  )
})
test('Une erreur du backend est présentée clairement', async (t) => {
  t.mock.method(
    globalThis,
    'fetch',
    async () =>
      new Response(
        JSON.stringify({ error: { message: 'Numéro de suivi introuvable.' } }),
        { status: 404 },
      ),
  )
  await assert.rejects(
    request('/suivi/INCONNU'),
    (e) =>
      e instanceof ApiError &&
      e.status === 404 &&
      e.message === 'Numéro de suivi introuvable.',
  )
})
test('Une suppression 204 ne tente pas de lire un JSON vide', async (t) => {
  t.mock.method(
    globalThis,
    'fetch',
    async () => new Response(null, { status: 204 }),
  )
  assert.equal(await request('/colis/1', { method: 'DELETE' }), null)
})
