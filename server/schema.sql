-- Game service database. SQLite dialect, so the same file runs on Cloudflare D1 and on the local dev server.
-- Money is stored as whole micro-dollars (1 USD = 1,000,000). Times are ISO 8601 UTC text.

create table if not exists game_users (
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
  -- What the company has allowed this creator: bringing own pictures and sounds into games, and selling in the
  -- asset store. Both are switched by a company account and are off for a new creator.
  can_upload  integer not null default 0,
  can_sell    integer not null default 0,
  -- For company accounts: 'ops' or 'finance'. Null on a company account means super admin.
  admin_level text,
  created_at  text not null,
  -- 1 when the player keeps to themselves which games they played and what they play right now.
  hide_plays  integer not null default 0
);

-- A player's own picture, made small in the browser before it is sent (base64 of a JPEG, PNG or WebP).
create table if not exists game_avatars (
  user_id     text primary key references game_users(id),
  mime        text not null,
  data        text not null,
  updated_at  text not null
);

-- Which version of the terms of use and the privacy policy an account agreed to, and when.
create table if not exists game_agreed (
  user_id     text not null references game_users(id),
  version     text not null,
  at          text not null,
  primary key (user_id, version)
);

create table if not exists game_sessions (
  token       text primary key,
  user_id     text not null references game_users(id),
  created_at  text not null,
  expires_at  text not null
);

-- Creation is by invitation. Redeeming a code makes the user a creator and grants the credit.
create table if not exists game_invites (
  code         text primary key,
  email        text,
  credit_micro integer not null,
  created_by   text not null references game_users(id),
  created_at   text not null,
  used_by      text references game_users(id),
  used_at      text
);

-- Vouchers add creation credit to any signed-in account. Each code works once; it does not make a player a creator.
create table if not exists game_vouchers (
  code         text primary key,
  amount_micro integer not null,
  note         text,
  expires_at   text,
  created_by   text not null references game_users(id),
  created_at   text not null,
  used_by      text references game_users(id),
  used_at      text,
  void_at      text
);

-- Credit bought by card. One row per payment page opened; the credit is added once, when the payment service says it was paid.
create table if not exists game_topups (
  session      text primary key,
  user_id      text not null references game_users(id),
  amount_micro integer not null,
  status       text not null default 'open' check (status in ('open', 'paid')),
  created_at   text not null,
  paid_at      text
);
create index if not exists game_topups_user on game_topups(user_id, created_at);

-- The monthly subscription. One row per subscription at the payment service, written from what the service says.
create table if not exists game_plus (
  sub_id     text primary key,
  user_id    text not null references game_users(id),
  customer   text not null default '',
  status     text not null,
  -- End of the paid time. A subscription counts while its status is active and this lies ahead.
  until      text not null,
  -- 1 when it will not be renewed at the end of the paid time.
  ending     integer not null default 0,
  updated_at text not null
);
create index if not exists game_plus_user on game_plus(user_id, until);

-- What a signed-in player is playing right now, as their page last said. Older than a few minutes means: nothing.
create table if not exists game_presence (
  user_id text primary key references game_users(id),
  game_id text not null references game_games(id),
  at      text not null
);

-- A player calling a friend into a call beside a game. The friend's pages ask for these every few seconds;
-- a ring that nobody answered within half a minute counts as missed.
create table if not exists game_call_rings (
  id      integer primary key autoincrement,
  code    text not null,
  game_id text not null references game_games(id),
  from_id text not null references game_users(id),
  to_id   text not null references game_users(id),
  at      text not null,
  state   text not null default 'ringing' check (state in ('ringing', 'accepted', 'declined', 'ended')),
  unique (code, to_id)
);
create index if not exists game_call_rings_to on game_call_rings(to_id, at);

-- Calls with friends: the rooms we hold on the shared call server, so that we never hold more than allowed.
-- Who is showing which game live right now (the picture itself goes through the relay, see server/shows.ts).
-- One row per player; a row whose beat is old is a show that ended without saying so.
create table if not exists game_live (
  id         text primary key,
  user_id    text not null unique references game_users(id),
  game_id    text not null references game_games(id),
  started_at text not null,
  beat_at    text not null
);
create index if not exists game_live_game on game_live(game_id, beat_at);

create table if not exists game_call_rooms (
  room text primary key,
  at   text not null
);

create table if not exists game_games (
  id           text primary key,
  owner_id     text not null references game_users(id),
  title        text not null,
  blurb        text not null default '',
  -- The title and the one-line text in other languages, as JSON by language ({"ja": "…", "zh": "…"}); '' when there
  -- are none. `title` and `blurb` hold the English ones, which every language without its own text falls back to.
  titles       text not null default '',
  blurbs       text not null default '',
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
  -- What the game page tells players, as JSON by language ("en", "ja", "zh"): the manual ({goal, steps, controls, tips})
  -- and the description (plain text). Empty until written. Each has to be confirmed by the creator before the game
  -- can be sent for review; a new version of the game takes the confirmation away again.
  manual       text not null default '',
  about        text not null default '',
  manual_ok    integer not null default 0,
  about_ok     integer not null default 0,
  -- How much the game leans on the platform while it runs (server/gate.ts): 'none', 'weak', 'medium' or 'strong'.
  gate         text not null default 'weak',
  created_at   text not null,
  updated_at   text not null
);
create index if not exists game_games_status on game_games(status, created_at);
create index if not exists game_games_owner on game_games(owner_id);

-- Every generation or edit of a game is one version.
create table if not exists game_versions (
  id          integer primary key autoincrement,
  game_id     text not null references game_games(id),
  n           integer not null,
  prompt      text not null,
  model       text,
  cost_micro  integer not null default 0,
  created_at  text not null,
  unique (game_id, n)
);

-- Every prompt of a project made in the studio, kept for review by the company. Rows are only ever added:
-- the creator's own words (the idea, each change request) and each prompt the pipeline sent to a model.
create table if not exists game_prompts (
  id         integer primary key autoincrement,
  game_id    text not null references game_games(id),
  user_id    text not null references game_users(id),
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
create index if not exists game_prompts_game on game_prompts(game_id, id);
create index if not exists game_prompts_mark on game_prompts(mark, id);

-- A creator's asset library. One asset can be used by many games.
create table if not exists game_assets (
  id          integer primary key autoincrement,
  owner_id    text not null references game_users(id),
  name        text not null,
  kind        text not null check (kind in ('image', 'sheet', 'sound', 'music', 'data')),
  path        text not null,
  bytes       integer not null default 0,
  -- 'made' by a generation, or an 'upload' of the creator's own file.
  source      text not null default 'made',
  created_at  text not null
);
create table if not exists game_asset_links (
  game_id   text not null references game_games(id),
  asset_id  integer not null references game_assets(id),
  primary key (game_id, asset_id)
);

create table if not exists game_likes (
  user_id text not null references game_users(id),
  game_id text not null references game_games(id),
  at      text not null,
  primary key (user_id, game_id)
);
create table if not exists game_favorites (
  user_id text not null references game_users(id),
  game_id text not null references game_games(id),
  at      text not null,
  primary key (user_id, game_id)
);
create table if not exists game_plays (
  id      integer primary key autoincrement,
  game_id text not null references game_games(id),
  user_id text references game_users(id),
  at      text not null
);
create index if not exists game_plays_game on game_plays(game_id, at);
create index if not exists game_plays_user on game_plays(user_id, at);

-- One row per player, game and board: the best score.
create table if not exists game_scores (
  game_id text not null references game_games(id),
  user_id text not null references game_users(id),
  board   text not null default 'main',
  score   integer not null,
  at      text not null,
  primary key (game_id, user_id, board)
);
create index if not exists game_scores_rank on game_scores(game_id, board, score desc);

-- What players say about a game. Other people see a comment only after it has been reviewed ('shown').
create table if not exists game_comments (
  id          integer primary key autoincrement,
  game_id     text not null references game_games(id),
  user_id     text not null references game_users(id),
  body        text not null,
  status      text not null default 'pending' check (status in ('pending', 'shown', 'hidden')),
  note        text,
  -- 'ai' or the id of the staff member who decided.
  reviewed_by text,
  reviewed_at text,
  at          text not null
);
create index if not exists game_comments_game on game_comments(game_id, status, id desc);
create index if not exists game_comments_status on game_comments(status, id);

-- Friends. One row per pair, from the one who asked to the one who was asked; a request until accepted_at is set.
create table if not exists game_friends (
  from_id     text not null references game_users(id),
  to_id       text not null references game_users(id),
  at          text not null,
  accepted_at text,
  primary key (from_id, to_id)
);
create index if not exists game_friends_to on game_friends(to_id);
-- The code a player hands to a friend. Made the first time the player opens the friends page.
create table if not exists game_friend_codes (
  user_id text primary key references game_users(id),
  code    text not null unique
);

-- Creation credit. The balance is the sum of delta_micro. Rows are never changed or deleted.
create table if not exists game_credit_ledger (
  id          integer primary key autoincrement,
  user_id     text not null references game_users(id),
  delta_micro integer not null,
  reason      text not null check (reason in ('invite', 'topup', 'generate', 'edit', 'build', 'export', 'refund', 'adjust')),
  ref         text,
  at          text not null
);
create index if not exists game_credit_user on game_credit_ledger(user_id, at);

-- Creator income, kept apart from creation credit. share_micro is the creator's part of gross_micro.
create table if not exists game_earnings_ledger (
  id          integer primary key autoincrement,
  user_id     text not null references game_users(id),
  game_id     text not null references game_games(id),
  source      text not null check (source in ('ad', 'pay', 'payout')),
  gross_micro integer not null,
  share_micro integer not null,
  at          text not null
);
create index if not exists game_earnings_user on game_earnings_ledger(user_id, at);

create table if not exists game_reviews (
  id       integer primary key autoincrement,
  game_id  text not null references game_games(id),
  verdict  text not null check (verdict in ('approve', 'reject', 'flag')),
  by_kind  text not null check (by_kind in ('ai', 'admin')),
  by_id    text,
  note     text,
  at       text not null
);

-- Long work (generate, edit, build, export). The site polls a job for its step.
create table if not exists game_jobs (
  id         integer primary key autoincrement,
  user_id    text not null references game_users(id),
  game_id    text references game_games(id),
  kind       text not null check (kind in ('generate', 'edit', 'build', 'export')),
  status     text not null default 'queued' check (status in ('queued', 'running', 'done', 'failed')),
  step       text,
  error      text,
  created_at text not null,
  updated_at text not null,
  -- What the model calls of this job cost us so far, whether it ended well or not.
  cost_micro integer not null default 0,
  -- While the job builds: how far the build is, as {"p": 0-100, "s": stage}. Empty otherwise.
  progress   text not null default ''
);

-- What a job did, line by line, for the progress the studio shows. `code` is turned into words by the site.
create table if not exists game_job_events (
  id      integer primary key autoincrement,
  job_id  integer not null references game_jobs(id),
  step    text not null,
  code    text not null,
  data    text not null default '{}',
  at      text not null
);
create index if not exists game_job_events_job on game_job_events(job_id, id);

-- Statistics of play, sent by the engine (engine/cocos/analytics.ts). Nothing here says who played:
-- a visit has a random name made by the game page and no account. One row per visit...
create table if not exists game_play_sessions (
  session    text primary key,
  game_id    text not null references game_games(id),
  started_at text not null,
  via        text not null default '',     -- 'frame' (site), 'shell' (app), 'direct'
  country    text,
  device     text not null default '',     -- 'phone', 'tablet', 'desktop'
  lang       text not null default '',
  load_ms    integer,
  seconds    integer not null default 0,   -- time really played
  errors     integer not null default 0
);
create index if not exists game_play_sessions_game on game_play_sessions(game_id, started_at);

-- ...and one row per moment worth keeping: scene changes, faults, and what the game itself names.
-- The short names of each mixed engine file (tools/mix.mjs), to read the errors that games report back into words.
-- `engine` is "<engine hash>.<number>", `names` a JSON object from short name to real name. Only staff ever see what
-- comes out of it; the table itself is never handed out.
create table if not exists game_engine_names (
  engine  text primary key,
  names   text not null,
  made_at text not null
);

create table if not exists game_play_events (
  id      integer primary key autoincrement,
  game_id text not null references game_games(id),
  session text not null,
  at      text not null,
  t       integer not null default 0,      -- ms since the game was opened
  name    text not null,
  scene   text not null default '',
  data    text not null default '{}'
);
create index if not exists game_play_events_game on game_play_events(game_id, name, at);

-- Request counters for rate limits: one row per caller, kind of request and time window.
create table if not exists game_rate (
  key  text not null,
  slot integer not null,
  n    integer not null,
  primary key (key, slot)
);

-- What staff and the system did, kept for looking back.
create table if not exists game_audit (
  id      integer primary key autoincrement,
  at      text not null,
  user_id text,
  action  text not null,
  target  text,
  detail  text
);

-- Settings the company can change without a release. A missing row means the default in app.ts.
create table if not exists game_settings (
  key        text primary key,
  value      text not null,
  updated_by text,
  updated_at text not null
);

-- The gate (server/gate.ts): what the platform decides and keeps while a game is played.

-- Saves of signed-in players: one row per key, the value as JSON text. `at` is when the player's device wrote it
-- (milliseconds); of two writings the later one stays.
create table if not exists game_saves (
  game_id text not null references game_games(id),
  user_id text not null references game_users(id),
  key     text not null,
  value   text not null,
  at      integer not null,
  primary key (game_id, user_id, key)
);

-- One row per play that passed the gate. The token of a play names its row. Kept for 30 days.
create table if not exists game_runs (
  id         text primary key,
  game_id    text not null references game_games(id),
  version    text not null default '',
  user_id    text,                         -- null for a guest
  origin     text not null default '',     -- the address the game was opened from
  started_at text not null,
  last_at    integer not null default 0    -- when content was last handed out or a result taken, in ms
);
create index if not exists game_runs_started on game_runs(started_at);

-- How the site tells the game who is signed in: a ticket that is good for a minute and for one use.
create table if not exists game_tickets (
  ticket     text primary key,
  user_id    text not null references game_users(id),
  game_id    text not null references game_games(id),
  expires_at text not null
);

-- Signing keys of the gate, one per day. The private half is stored encrypted and removed once the key is out of
-- use; the public half and the times stay as a record.
create table if not exists game_sign_keys (
  n          integer primary key,
  public     text not null,
  secret_enc text,
  slot       integer not null,             -- the stretch of time the key was made for
  made_at    text not null,
  until      text not null,                -- tokens signed with it pass until then
  voided_at  text
);

-- Checks that failed, counted per day (Japan time), game, reason and calling address.
create table if not exists game_gate_reports (
  day     text not null,
  game_id text not null,
  reason  text not null,
  origin  text not null,
  n       integer not null,
  primary key (day, game_id, reason, origin)
);

-- Content of games that is kept here and not in the game's files (tools/content.mjs), per build version.
-- Part -1 of a set says what the set is (JSON: kind, count, batch, line, index, limits); parts from 0 hold the
-- entries, a few at a time, as JSON text.
create table if not exists game_content (
  game_id text not null,
  version text not null,
  name    text not null,
  part    integer not null,
  data    text not null,
  primary key (game_id, version, name, part)
);

-- What the platform has decided for a player in a game: how far each set of content is open and the best result
-- of each entry, as JSON. `who` is an account's id, or "g:" and the id of a guest's device. Only a result that
-- passed the gate changes a row.
create table if not exists game_progress (
  game_id    text not null,
  who        text not null,
  data       text not null,
  updated_at text not null,
  primary key (game_id, who)
);
