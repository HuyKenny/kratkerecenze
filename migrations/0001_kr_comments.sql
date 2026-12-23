-- Shared database slozpc-community: only adds kr_* tables, never touches the tables of slozpc.cz.
CREATE TABLE IF NOT EXISTS kr_comments (
  id INTEGER PRIMARY KEY AUTOINCREMENT, post INTEGER NOT NULL, parent INTEGER NOT NULL DEFAULT 0,
  jmeno TEXT NOT NULL, email TEXT NOT NULL DEFAULT '', text TEXT NOT NULL, hvezdy INTEGER,
  stav TEXT NOT NULL DEFAULT 'ceka' CHECK (stav IN ('ceka','ok','spam')), redakce INTEGER NOT NULL DEFAULT 0,
  ano INTEGER NOT NULL DEFAULT 0, ne INTEGER NOT NULL DEFAULT 0, datum TEXT NOT NULL, otisk TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS kr_comments_post ON kr_comments (post, stav);
CREATE INDEX IF NOT EXISTS kr_comments_stav ON kr_comments (stav, id);
CREATE TABLE IF NOT EXISTS kr_votes (comment INTEGER NOT NULL, otisk TEXT NOT NULL, hlas INTEGER NOT NULL, cas INTEGER NOT NULL, PRIMARY KEY (comment, otisk)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS kr_limit (klic TEXT NOT NULL, cas INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS kr_limit_klic ON kr_limit (klic, cas);
