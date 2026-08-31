CREATE TABLE IF NOT EXISTS flashcards (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  spanish TEXT NOT NULL,
  normalized_spanish TEXT NOT NULL,
  english TEXT NOT NULL,
  example TEXT NOT NULL,
  familiarity INTEGER NOT NULL DEFAULT 1 CHECK (familiarity BETWEEN 1 AND 5),
  reviews INTEGER NOT NULL DEFAULT 0,
  perfect_streak INTEGER NOT NULL DEFAULT 0,
  retired INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(user_id, normalized_spanish)
);

CREATE INDEX IF NOT EXISTS flashcards_user_updated
  ON flashcards(user_id, updated_at DESC);
