-- Game service database. SQLite dialect, so the same file runs on Cloudflare D1 and on the local dev server.
-- Money is stored as whole micro-dollars (1 USD = 1,000,000). Times are ISO 8601 UTC text.

create table if not exists users (
  id          text primary key,
  email       text not null unique,
  name        text not null,
  role        text not null default 'player' check (role in ('player', 'creator', 'admin')),
  country     text,
  banned_at   text,
  -- Year and month of birth ('2010-04'), asked for only when a game with an age rating is opened. The day is not needed.
  birth       text,
  -- A few words a player says about themselves on their profile.
  bio         text not null default '',
  -- A creator's own markup in percent, set by the company. Null means the site's markup applies.
  markup_percent integer,
  -- For company accounts: 'ops' or 'finance'. Null on a company account means super admin.
  admin_level text,
  created_at  text not null
);

-- A player's own picture, made small in the browser before it is sent (base64 of a JPEG, PNG or WebP).
create table if not exists avatars (
  user_id     text primary key references users(id),
  mime        text not null,
  data        text not null,
  updated_at  text not null
);

create table if not exists sessions (
  token       text primary key,
  user_id     text not null references users(id),
  created_at  text not null,
  expires_at  text not null
);

-- Creation is by invitation. Redeeming a code makes the user a creator and grants the credit.
create table if not exists invites (
  code         text primary key,
  email        text,
  credit_micro integer not null,
  created_by   text not null references users(id),
  created_at   text not null,
  used_by      text references users(id),
  used_at      text
);

-- Vouchers add creation credit to any signed-in account. Each code works once; it does not make a player a creator.
create table if not exists vouchers (
  code         text primary key,
  amount_micro integer not null,
  note         text,
  expires_at   text,
  created_by   text not null references users(id),
  created_at   text not null,
  used_by      text references users(id),
  used_at      text,
  void_at      text
);

-- Credit bought by card. One row per payment page opened; the credit is added once, when the payment service says it was paid.
create table if not exists topups (
  session      text primary key,
  user_id      text not null references users(id),
  amount_micro integer not null,
  status       text not null default 'open' check (status in ('open', 'paid')),
  created_at   text not null,
  paid_at      text
);
create index if not exists topups_user on topups(user_id, created_at);

create table if not exists games (
  id           text primary key,
  owner_id     text not null references users(id),
  title        text not null,
  blurb        text not null default '',
  category     text not null,
  -- Tags from server/taxonomy.ts, stored as ",a,b," (empty when there are none).
  tags         text not null default '',
  orientation  text not null check (orientation in ('portrait', 'landscape')),
  cover_a      text not null,
  cover_b      text not null,
  status       text not null default 'draft' check (status in ('draft', 'review', 'listed', 'unlisted', 'rejected')),
  featured     integer not null default 0,
  playable     integer not null default 0,
  minutes      integer not null default 3,
  -- How many people can play at the same time (on one screen, or over the network later).
  players      integer not null default 1,
  -- 1 when those players can sit at different devices and meet in a room over the network.
  online       integer not null default 0,
  -- From which age the game is meant: 'all', or 12, 15, 18 and older. A rated game needs an account with the year of birth.
  rating       text not null default 'all',
  -- The size the game was designed for, in its own points. 0 = the standard of its orientation (540x960 upright, 960x540 wide).
  -- The site gives the game a frame of exactly this shape, so no bars appear beside it.
  screen_w     integer not null default 0,
  screen_h     integer not null default 0,
  plays        integer not null default 0,
  review_note  text,
  created_at   text not null,
  updated_at   text not null
);
create index if not exists games_status on games(status, created_at);
create index if not exists games_owner on games(owner_id);

-- Every generation or edit of a game is one version.
create table if not exists versions (
  id          integer primary key autoincrement,
  game_id     text not null references games(id),
  n           integer not null,
  prompt      text not null,
  model       text,
  cost_micro  integer not null default 0,
  created_at  text not null,
  unique (game_id, n)
);

-- Every prompt of a project made in the studio, kept for review by the company. Rows are only ever added:
-- the creator's own words (the idea, each change request) and each prompt the pipeline sent to a model.
create table if not exists prompts (
  id         integer primary key autoincrement,
  game_id    text not null references games(id),
  user_id    text not null references users(id),
  version    integer not null,
  job_id     integer,
  source     text not null check (source in ('creator', 'pipeline')),
  step       text not null,
  model      text,
  body       text not null,
  mark       text not null default '' check (mark in ('', 'ok', 'flagged')),
  note       text,
  marked_by  text,
  marked_at  text,
  at         text not null
);
create index if not exists prompts_game on prompts(game_id, id);
create index if not exists prompts_mark on prompts(mark, id);

-- A creator's asset library. One asset can be used by many games.
create table if not exists assets (
  id          integer primary key autoincrement,
  owner_id    text not null references users(id),
  name        text not null,
  kind        text not null check (kind in ('image', 'sheet', 'sound', 'music', 'data')),
  path        text not null,
  bytes       integer not null default 0,
  created_at  text not null
);
create table if not exists game_assets (
  game_id   text not null references games(id),
  asset_id  integer not null references assets(id),
  primary key (game_id, asset_id)
);

create table if not exists likes (
  user_id text not null references users(id),
  game_id text not null references games(id),
  at      text not null,
  primary key (user_id, game_id)
);
create table if not exists favorites (
  user_id text not null references users(id),
  game_id text not null references games(id),
  at      text not null,
  primary key (user_id, game_id)
);
create table if not exists plays (
  id      integer primary key autoincrement,
  game_id text not null references games(id),
  user_id text references users(id),
  at      text not null
);
create index if not exists plays_game on plays(game_id, at);
create index if not exists plays_user on plays(user_id, at);

-- One row per player, game and board: the best score.
create table if not exists scores (
  game_id text not null references games(id),
  user_id text not null references users(id),
  board   text not null default 'main',
  score   integer not null,
  at      text not null,
  primary key (game_id, user_id, board)
);
create index if not exists scores_rank on scores(game_id, board, score desc);

-- What players say about a game. Other people see a comment only after it has been reviewed ('shown').
create table if not exists comments (
  id          integer primary key autoincrement,
  game_id     text not null references games(id),
  user_id     text not null references users(id),
  body        text not null,
  status      text not null default 'pending' check (status in ('pending', 'shown', 'hidden')),
  note        text,
  -- 'ai' or the id of the staff member who decided.
  reviewed_by text,
  reviewed_at text,
  at          text not null
);
create index if not exists comments_game on comments(game_id, status, id desc);
create index if not exists comments_status on comments(status, id);

-- Friends. One row per pair, from the one who asked to the one who was asked; a request until accepted_at is set.
create table if not exists friends (
  from_id     text not null references users(id),
  to_id       text not null references users(id),
  at          text not null,
  accepted_at text,
  primary key (from_id, to_id)
);
create index if not exists friends_to on friends(to_id);
-- The code a player hands to a friend. Made the first time the player opens the friends page.
create table if not exists friend_codes (
  user_id text primary key references users(id),
  code    text not null unique
);

-- Creation credit. The balance is the sum of delta_micro. Rows are never changed or deleted.
create table if not exists credit_ledger (
  id          integer primary key autoincrement,
  user_id     text not null references users(id),
  delta_micro integer not null,
  reason      text not null check (reason in ('invite', 'topup', 'generate', 'edit', 'build', 'export', 'refund', 'adjust')),
  ref         text,
  at          text not null
);
create index if not exists credit_user on credit_ledger(user_id, at);

-- Creator income, kept apart from creation credit. share_micro is the creator's part of gross_micro.
create table if not exists earnings_ledger (
  id          integer primary key autoincrement,
  user_id     text not null references users(id),
  game_id     text not null references games(id),
  source      text not null check (source in ('ad', 'pay', 'payout')),
  gross_micro integer not null,
  share_micro integer not null,
  at          text not null
);
create index if not exists earnings_user on earnings_ledger(user_id, at);

create table if not exists reviews (
  id       integer primary key autoincrement,
  game_id  text not null references games(id),
  verdict  text not null check (verdict in ('approve', 'reject', 'flag')),
  by_kind  text not null check (by_kind in ('ai', 'admin')),
  by_id    text,
  note     text,
  at       text not null
);

-- Long work (generate, edit, build, export). The site polls a job for its step.
create table if not exists jobs (
  id         integer primary key autoincrement,
  user_id    text not null references users(id),
  game_id    text references games(id),
  kind       text not null check (kind in ('generate', 'edit', 'build', 'export')),
  status     text not null default 'queued' check (status in ('queued', 'running', 'done', 'failed')),
  step       text,
  error      text,
  created_at text not null,
  updated_at text not null,
  -- What the model calls of this job cost us so far, whether it ended well or not.
  cost_micro integer not null default 0
);

-- What a job did, line by line, for the progress the studio shows. `code` is turned into words by the site.
create table if not exists job_events (
  id      integer primary key autoincrement,
  job_id  integer not null references jobs(id),
  step    text not null,
  code    text not null,
  data    text not null default '{}',
  at      text not null
);
create index if not exists job_events_job on job_events(job_id, id);

-- Statistics of play, sent by the engine (engine/cocos/analytics.ts). Nothing here says who played:
-- a visit has a random name made by the game page and no account. One row per visit...
create table if not exists game_sessions (
  session    text primary key,
  game_id    text not null references games(id),
  started_at text not null,
  via        text not null default '',     -- 'frame' (site), 'shell' (app), 'direct'
  country    text,
  device     text not null default '',     -- 'phone', 'tablet', 'desktop'
  lang       text not null default '',
  load_ms    integer,
  seconds    integer not null default 0,   -- time really played
  errors     integer not null default 0
);
create index if not exists game_sessions_game on game_sessions(game_id, started_at);

-- ...and one row per moment worth keeping: scene changes, faults, and what the game itself names.
create table if not exists game_events (
  id      integer primary key autoincrement,
  game_id text not null references games(id),
  session text not null,
  at      text not null,
  t       integer not null default 0,      -- ms since the game was opened
  name    text not null,
  scene   text not null default '',
  data    text not null default '{}'
);
create index if not exists game_events_game on game_events(game_id, name, at);

-- Request counters for rate limits: one row per caller, kind of request and time window.
create table if not exists rate (
  key  text not null,
  slot integer not null,
  n    integer not null,
  primary key (key, slot)
);

-- What staff and the system did, kept for looking back.
create table if not exists audit (
  id      integer primary key autoincrement,
  at      text not null,
  user_id text,
  action  text not null,
  target  text,
  detail  text
);

-- Settings the company can change without a release. A missing row means the default in app.ts.
create table if not exists settings (
  key        text primary key,
  value      text not null,
  updated_by text,
  updated_at text not null
);
