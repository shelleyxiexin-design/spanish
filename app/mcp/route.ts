import { addCard, findCard, updateCard, userId } from '../../lib/cards';

const siteUrl = 'https://palabra-spanish-vocabulary.shelleyxiexin.chatgpt.site';

const tools = [
  {
    name: 'find_flashcard',
    title: 'Find a Palabra flashcard',
    description: 'Check whether a Spanish word or phrase is already in the signed-in user’s Palabra deck. Always call this before adding.',
    inputSchema: { type: 'object', properties: { spanish: { type: 'string', description: 'Spanish word or phrase to look up.' } }, required: ['spanish'], additionalProperties: false },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
  {
    name: 'add_flashcard',
    title: 'Add a Palabra flashcard',
    description: 'Add a confirmed Spanish flashcard. Before calling, preview the Spanish, concise English explanation, and one natural Spanish example sentence and obtain the user’s confirmation. New cards start at familiarity 1.',
    inputSchema: { type: 'object', properties: { spanish: { type: 'string' }, english: { type: 'string' }, example: { type: 'string' } }, required: ['spanish', 'english', 'example'], additionalProperties: false },
    annotations: { readOnlyHint: false, idempotentHint: false, openWorldHint: false },
  },
  {
    name: 'update_flashcard',
    title: 'Update a Palabra flashcard',
    description: 'Update the English explanation and Spanish example of an existing card after the user explicitly chooses to replace it. Review progress is preserved.',
    inputSchema: { type: 'object', properties: { id: { type: 'string' }, english: { type: 'string' }, example: { type: 'string' } }, required: ['id', 'english', 'example'], additionalProperties: false },
    annotations: { readOnlyHint: false, idempotentHint: true, openWorldHint: false },
  },
];

const result = (id: unknown, value: unknown) => Response.json({ jsonrpc: '2.0', id, result: value }, { headers: { 'MCP-Protocol-Version': '2025-06-18' } });
const error = (id: unknown, code: number, message: string, status = 200) => Response.json({ jsonrpc: '2.0', id, error: { code, message } }, { status, headers: { 'MCP-Protocol-Version': '2025-06-18' } });
const content = (value: unknown, isError = false) => ({ content: [{ type: 'text', text: JSON.stringify(value) }], structuredContent: value, ...(isError ? { isError: true } : {}) });

export async function POST(request: Request) {
  const owner = userId(request);
  const message = await request.json() as { id?: unknown; method?: string; params?: { name?: string; arguments?: Record<string, unknown> } };
  if (message.method === 'initialize') return result(message.id, { protocolVersion: '2025-06-18', capabilities: { tools: { listChanged: false } }, serverInfo: { name: 'palabra', title: 'Palabra Flashcards', version: '1.0.0' } });
  if (message.method === 'notifications/initialized') return new Response(null, { status: 202 });
  if (!owner) return error(message.id, -32001, 'Sign in with ChatGPT to access your Palabra deck.', 401);
  if (message.method === 'tools/list') return result(message.id, { tools });
  if (message.method !== 'tools/call') return error(message.id, -32601, 'Method not found');

  const name = message.params?.name;
  const args = message.params?.arguments ?? {};
  try {
    if (name === 'find_flashcard') {
      const spanish = String(args.spanish ?? '').trim();
      if (!spanish) return result(message.id, content({ error: 'spanish_required' }, true));
      const card = await findCard(owner, spanish);
      return result(message.id, content({ found: Boolean(card), card }));
    }
    if (name === 'add_flashcard') {
      const spanish = String(args.spanish ?? '').trim(); const english = String(args.english ?? '').trim(); const example = String(args.example ?? '').trim();
      if (!spanish || !english || !example) return result(message.id, content({ error: 'all_fields_required' }, true));
      const added = await addCard(owner, { spanish, english, example });
      if (added.duplicate) return result(message.id, content({ error: 'duplicate', existing: added.card, nextStep: 'Ask whether to update the existing card or keep it unchanged.' }, true));
      return result(message.id, content({ saved: true, card: added.card, message: `Added “${spanish}” to Palabra.`, siteUrl }));
    }
    if (name === 'update_flashcard') {
      const id = String(args.id ?? ''); const english = String(args.english ?? '').trim(); const example = String(args.example ?? '').trim();
      if (!id || !english || !example) return result(message.id, content({ error: 'id_english_example_required' }, true));
      const card = await updateCard(owner, id, { english, example });
      return result(message.id, content(card ? { updated: true, card, siteUrl } : { error: 'not_found' }, !card));
    }
    return result(message.id, content({ error: 'unknown_tool' }, true));
  } catch {
    return result(message.id, content({ error: 'service_unavailable', message: 'Palabra could not save the card. No partial change was made.' }, true));
  }
}

export async function GET() {
  return new Response('Palabra MCP endpoint', { headers: { 'content-type': 'text/plain; charset=utf-8' } });
}
