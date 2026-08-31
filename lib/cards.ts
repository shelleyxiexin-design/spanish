import { env } from 'cloudflare:workers';

export type Card = {
  id: string;
  spanish: string;
  english: string;
  example: string;
  familiarity: number;
  reviews: number;
  perfectStreak: number;
  retired: boolean;
  createdAt: string;
  updatedAt: string;
};

type CardRow = {
  id: string; spanish: string; english: string; example: string;
  familiarity: number; reviews: number; perfect_streak: number;
  retired: number; created_at: string; updated_at: string;
};

export function userId(request: Request) {
  return request.headers.get('oai-authenticated-user-id');
}

export function normalizeSpanish(value: string) {
  return value.normalize('NFKC').trim().toLocaleLowerCase('es');
}

function toCard(row: CardRow): Card {
  return { id: row.id, spanish: row.spanish, english: row.english, example: row.example, familiarity: row.familiarity, reviews: row.reviews, perfectStreak: row.perfect_streak, retired: Boolean(row.retired), createdAt: row.created_at, updatedAt: row.updated_at };
}

let schemaReady: Promise<unknown> | null = null;
function ensureSchema() {
  schemaReady ??= env.DB.prepare(`CREATE TABLE IF NOT EXISTS flashcards (
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL, spanish TEXT NOT NULL,
    normalized_spanish TEXT NOT NULL, english TEXT NOT NULL, example TEXT NOT NULL,
    familiarity INTEGER NOT NULL DEFAULT 1, reviews INTEGER NOT NULL DEFAULT 0,
    perfect_streak INTEGER NOT NULL DEFAULT 0, retired INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, normalized_spanish)
  )`).run();
  return schemaReady;
}

export async function listCards(owner: string) {
  await ensureSchema();
  const result = await env.DB.prepare('SELECT * FROM flashcards WHERE user_id = ? ORDER BY updated_at DESC').bind(owner).all<CardRow>();
  return result.results.map(toCard);
}

export async function findCard(owner: string, spanish: string) {
  await ensureSchema();
  const row = await env.DB.prepare('SELECT * FROM flashcards WHERE user_id = ? AND normalized_spanish = ?').bind(owner, normalizeSpanish(spanish)).first<CardRow>();
  return row ? toCard(row) : null;
}

export async function addCard(owner: string, input: { spanish: string; english: string; example: string; id?: string }) {
  await ensureSchema();
  const existing = await findCard(owner, input.spanish);
  if (existing) return { card: existing, duplicate: true };
  const id = input.id || crypto.randomUUID();
  await env.DB.prepare('INSERT INTO flashcards (id, user_id, spanish, normalized_spanish, english, example) VALUES (?, ?, ?, ?, ?, ?)').bind(id, owner, input.spanish.trim(), normalizeSpanish(input.spanish), input.english.trim(), input.example.trim()).run();
  return { card: await findCard(owner, input.spanish), duplicate: false };
}

export async function updateCard(owner: string, id: string, input: Partial<Pick<Card, 'english' | 'example' | 'familiarity' | 'reviews' | 'perfectStreak' | 'retired'>>) {
  await ensureSchema();
  const current = await env.DB.prepare('SELECT * FROM flashcards WHERE user_id = ? AND id = ?').bind(owner, id).first<CardRow>();
  if (!current) return null;
  await env.DB.prepare('UPDATE flashcards SET english = ?, example = ?, familiarity = ?, reviews = ?, perfect_streak = ?, retired = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ? AND id = ?').bind(input.english ?? current.english, input.example ?? current.example, input.familiarity ?? current.familiarity, input.reviews ?? current.reviews, input.perfectStreak ?? current.perfect_streak, (input.retired ?? Boolean(current.retired)) ? 1 : 0, owner, id).run();
  const row = await env.DB.prepare('SELECT * FROM flashcards WHERE user_id = ? AND id = ?').bind(owner, id).first<CardRow>();
  return row ? toCard(row) : null;
}
