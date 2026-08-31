'use client';

import { FormEvent, useEffect, useState } from 'react';

type Word = { id: string; spanish: string; english: string; example: string; familiarity: number; reviews: number; perfectStreak: number; retired: boolean };
const starterWords: Word[] = [
  { id: '1', spanish: 'aprovechar', english: 'to make the most of; to take advantage of', example: 'Quiero aprovechar el tiempo que tengo.', familiarity: 1, reviews: 0, perfectStreak: 0, retired: false },
  { id: '2', spanish: 'echar de menos', english: 'to miss someone or something', example: 'Echo de menos a mis amigos de Madrid.', familiarity: 2, reviews: 1, perfectStreak: 0, retired: false },
  { id: '3', spanish: 'quedarse', english: 'to stay; to remain', example: 'Hoy prefiero quedarme en casa.', familiarity: 4, reviews: 3, perfectStreak: 1, retired: false },
];
const labels = ['No idea', 'Vague', 'Learning', 'Almost', 'Easy'];
let speechRequestId = 0;

function spanishVoice(voices: SpeechSynthesisVoice[]) {
  const normalizedLanguage = (voice: SpeechSynthesisVoice) => voice.lang.toLowerCase().replace('_', '-');
  return voices.find((voice) => normalizedLanguage(voice) === 'es-es')
    ?? voices.find((voice) => normalizedLanguage(voice).startsWith('es-es'))
    ?? voices.find((voice) => normalizedLanguage(voice).startsWith('es-'));
}

function pronounceSpanish(text: string) {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;
  const synthesis = window.speechSynthesis;
  const requestId = ++speechRequestId;
  synthesis.cancel();

  const speak = (voices: SpeechSynthesisVoice[]) => {
    if (requestId !== speechRequestId) return;
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'es-ES';
    utterance.voice = spanishVoice(voices) ?? null;
    synthesis.speak(utterance);
  };

  const availableVoices = synthesis.getVoices();
  if (availableVoices.length) { speak(availableVoices); return }

  let spoken = false;
  const speakWhenReady = () => {
    if (spoken) return;
    spoken = true;
    synthesis.removeEventListener('voiceschanged', speakWhenReady);
    speak(synthesis.getVoices());
  };
  synthesis.addEventListener('voiceschanged', speakWhenReady, { once: true });
  window.setTimeout(speakWhenReady, 500);
}

function weightedPick(words: Word[], exclude?: string) {
  let pool = words.filter((word) => !word.retired && word.id !== exclude);
  if (!pool.length) pool = words.filter((word) => !word.retired);
  if (!pool.length) return null;
  const weights = pool.map((word) => Math.max(.15, Math.pow(6 - word.familiarity, 2)));
  let target = Math.random() * weights.reduce((sum, weight) => sum + weight, 0);
  for (let i = 0; i < pool.length; i++) { target -= weights[i]; if (target <= 0) return pool[i] }
  return pool[pool.length - 1];
}

export default function Home() {
  const [words, setWords] = useState<Word[]>(starterWords);
  const [tab, setTab] = useState<'review' | 'add' | 'library'>('review');
  const [currentId, setCurrentId] = useState('1');
  const [revealed, setRevealed] = useState(false);
  const [authenticated, setAuthenticated] = useState<boolean | null>(null);
  const [syncError, setSyncError] = useState('');
  const [sessionReviews, setSessionReviews] = useState(0);
  const [importCount, setImportCount] = useState(0);

  async function loadDeck() {
    const response = await fetch('/api/cards', { cache: 'no-store' });
    if (response.status === 401) { setAuthenticated(false); return }
    if (!response.ok) throw new Error('sync_failed');
    setAuthenticated(true);
    let remote = (await response.json() as { cards: Word[] }).cards;
    const saved = localStorage.getItem('palabra-spaced-words');
    if (saved && !localStorage.getItem('palabra-cloud-migrated')) {
      const local = JSON.parse(saved) as Word[];
      if (local.length) {
        const migration = await fetch('/api/cards', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ cards: local }) });
        if (!migration.ok) throw new Error('migration_failed');
        localStorage.setItem('palabra-cloud-migrated', new Date().toISOString());
        const refreshed = await fetch('/api/cards', { cache: 'no-store' });
        remote = (await refreshed.json() as { cards: Word[] }).cards;
      }
    }
    setWords(remote); setCurrentId(weightedPick(remote)?.id ?? '');
  }
  useEffect(() => { loadDeck().catch(() => { setAuthenticated(true); setSyncError('Cloud sync is temporarily unavailable. Your local backup was not deleted.') }) }, []);
  const current = words.find((word) => word.id === currentId) ?? words.find((word) => !word.retired);
  const active = words.filter((word) => !word.retired);
  const retired = words.filter((word) => word.retired);
  const progress = words.length ? Math.round((retired.length / words.length) * 100) : 0;

  function nextCard(updated = words, previousId = currentId) { const picked = weightedPick(updated, previousId); setCurrentId(picked?.id ?? ''); setRevealed(false) }
  async function rate(rating: number) {
    if (!current) return;
    const nextStreak = rating === 5 ? current.perfectStreak + 1 : 0;
    const updated = words.map((word) => word.id === current.id ? { ...word, familiarity: rating, reviews: word.reviews + 1, perfectStreak: nextStreak, retired: nextStreak >= 3 } : word);
    setWords(updated); setSessionReviews((count) => count + 1); nextCard(updated, current.id);
    const changed = updated.find((word) => word.id === current.id)!;
    const response = await fetch('/api/cards', { method: 'PATCH', headers: { 'content-type': 'application/json' }, body: JSON.stringify(changed) });
    if (!response.ok) { setWords(words); setSyncError('That rating could not be synced. Please try again.') }
  }
  async function importWords(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); const form = event.currentTarget; const raw = String(new FormData(form).get('bulk'));
    const added = raw.split('\n').map((line) => line.trim()).filter(Boolean).map((line) => { const parts = line.includes('\t') ? line.split('\t') : line.split('|'); if (parts.length < 3) return null; return { id: crypto.randomUUID(), spanish: parts[0].trim(), english: parts[1].trim(), example: parts.slice(2).join('|').trim(), familiarity: 1, reviews: 0, perfectStreak: 0, retired: false } satisfies Word }).filter((word): word is Word => Boolean(word));
    if (!added.length) { setImportCount(-1); return }
    const response = await fetch('/api/cards', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ cards: added }) });
    if (!response.ok) { setImportCount(-2); return }
    const payload = await response.json() as { added: number; duplicates: number };
    setImportCount(payload.added); form.reset(); await loadDeck();
  }
  async function restore(id: string) { const updated = words.map((word) => word.id === id ? { ...word, retired: false, perfectStreak: 0, familiarity: 3 } : word); const changed = updated.find((word) => word.id === id)!; setWords(updated); setCurrentId(id); await fetch('/api/cards', { method: 'PATCH', headers: { 'content-type': 'application/json' }, body: JSON.stringify(changed) }) }

  return <main className="app-shell">
    <header className="topbar"><div className="brand"><span className="brand-mark">P</span><span>palabra</span></div>{authenticated === false ? <a className="signin" href="/signin-with-chatgpt?return_to=/">Sign in with ChatGPT</a> : <div className="streak"><span>✦</span> {sessionReviews} reviewed now</div>}</header>
    <section className="hero"><p className="eyebrow">SMART REVIEW</p><h1>Good good study.<br/><em>Day day up.</em></h1><div className="progress-row"><span>{retired.length} mastered</span><div className="progress"><i style={{ width: `${progress}%` }} /></div><span>{active.length} active</span></div></section>
    <section className="workspace">{syncError && <div className="sync-error">{syncError}</div>}
      {authenticated === false && <div className="signin-card"><span>☁</span><h2>Your deck, everywhere</h2><p>Sign in with ChatGPT to sync Palabra across your phone, computer, and ChatGPT conversations.</p><a href="/signin-with-chatgpt?return_to=/">Sign in with ChatGPT →</a></div>}
      {authenticated !== false && <>
      {tab === 'review' && <div className="learn-view"><div className="section-heading"><div><p className="eyebrow">RANDOM REVIEW</p><h2>{current ? 'How well do you know it?' : 'Deck complete'}</h2></div><button className="text-button" onClick={() => setTab('library')}>Your deck →</button></div>
        {current ? <><article className={`flashcard ${revealed ? 'revealed' : ''}`} onClick={() => setRevealed(true)}><div className="priority">Familiarity {current.familiarity}/5</div><p className="card-label">SPANISH</p><h3>{current.spanish}</h3><button className="sound" aria-label="Hear Spanish pronunciation" onClick={(event) => { event.stopPropagation(); pronounceSpanish(current.spanish) }}>◖))</button><div className="answer"><p className="card-label">MEANING</p><strong>{current.english}</strong><blockquote>“{current.example}”</blockquote></div>{!revealed && <p className="tap-hint">Tap card to reveal the answer</p>}</article>
          {revealed ? <div className="rating-panel"><p>How familiar was this?</p><div className="ratings">{labels.map((label, i) => <button key={label} onClick={() => rate(i + 1)}><strong>{i + 1}</strong><span>{label}</span></button>)}</div><small>Lower ratings return sooner. Three consecutive 5s retire the card.</small></div> : <button className="reveal-button" onClick={() => setRevealed(true)}>Reveal answer <span>→</span></button>}</> : <div className="empty-card"><span>✓</span><h3>Everything is mastered</h3><p>Add new words or bring a card back from your library.</p></div>}
      </div>}
      {tab === 'add' && <div className="form-view"><p className="eyebrow">BULK INPUT</p><h2>Paste your vocabulary list</h2><p className="intro">Put one card on each line. Separate the Spanish, English, and example sentence with a vertical bar <b>|</b> or paste three columns from a spreadsheet.</p><div className="format-example"><span>SPANISH | ENGLISH | EXAMPLE</span><code>darse cuenta | to realize | Me di cuenta de la verdad.</code><code>sin embargo | however | Sin embargo, decidimos ir.</code></div><form onSubmit={importWords}><label>Your list<textarea className="bulk-input" name="bulk" required placeholder={'aprovechar | to make the most of | Quiero aprovechar el día.\nechar de menos | to miss | Echo de menos a mi familia.'} /></label><button className="save-button">Create flashcards <span>→</span></button>{importCount > 0 && <p className="success">✓ {importCount} flashcards added and synced</p>}{importCount === -1 && <p className="error">Use three parts on each line, separated by |</p>}{importCount === -2 && <p className="error">The cards could not be synced. Please try again.</p>}</form></div>}
      {tab === 'library' && <div className="library-view"><div className="section-heading"><div><p className="eyebrow">YOUR CLOUD DECK</p><h2>{words.length} flashcards</h2></div><button className="add-small" onClick={() => setTab('add')}>+ Import words</button></div><div className="legend"><span><i className="dot learning"/> Needs practice</span><span><i className="dot familiar"/> Familiar</span><span><i className="dot mastered"/> Phased out</span></div><div className="word-list">{words.map((word) => <article key={word.id} className={word.retired ? 'retired' : ''}><div><h3>{word.spanish}</h3><p>{word.english}</p><small>{word.example}</small></div><div className="word-status"><b>{word.retired ? 'Mastered' : `${word.familiarity}/5`}</b><span>{word.reviews} reviews</span>{word.retired && <button onClick={() => restore(word.id)}>Review again</button>}</div></article>)}</div></div>}
      </>}
    </section>
    <nav className="bottom-nav" aria-label="Main navigation"><button className={tab === 'review' ? 'active' : ''} onClick={() => setTab('review')}><span>◫</span>Review</button><button className={`nav-add ${tab === 'add' ? 'active' : ''}`} onClick={() => setTab('add')}><span>+</span>Import</button><button className={tab === 'library' ? 'active' : ''} onClick={() => setTab('library')}><span>▤</span>My deck</button></nav>
  </main>;
}
