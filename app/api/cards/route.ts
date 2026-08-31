import { addCard, listCards, updateCard, userId } from '../../../lib/cards';

const json = (body: unknown, status = 200) => Response.json(body, { status });

export async function GET(request: Request) {
  const owner = userId(request);
  if (!owner) return json({ error: 'authentication_required' }, 401);
  return json({ cards: await listCards(owner) });
}

export async function POST(request: Request) {
  const owner = userId(request);
  if (!owner) return json({ error: 'authentication_required' }, 401);
  const body = await request.json() as { cards?: Array<{ id?: string; spanish: string; english: string; example: string }>; spanish?: string; english?: string; example?: string };
  const inputs = body.cards ?? (body.spanish && body.english && body.example ? [body as { spanish: string; english: string; example: string }] : []);
  if (!inputs.length || inputs.some((card) => !card.spanish?.trim() || !card.english?.trim() || !card.example?.trim())) return json({ error: 'invalid_card' }, 400);
  const results = [];
  for (const input of inputs) results.push(await addCard(owner, input));
  return json({ cards: results.map((result) => result.card), added: results.filter((result) => !result.duplicate).length, duplicates: results.filter((result) => result.duplicate).length }, results.length === 1 && results[0].duplicate ? 409 : 201);
}

export async function PATCH(request: Request) {
  const owner = userId(request);
  if (!owner) return json({ error: 'authentication_required' }, 401);
  const body = await request.json() as { id?: string; english?: string; example?: string; familiarity?: number; reviews?: number; perfectStreak?: number; retired?: boolean };
  if (!body.id) return json({ error: 'id_required' }, 400);
  const card = await updateCard(owner, body.id, body);
  return card ? json({ card }) : json({ error: 'not_found' }, 404);
}
