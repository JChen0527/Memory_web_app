-- 場景解鎖。deeds 記做過的事（同一件只算一次），unlocks 記已經打開的場景，打開後不會收回
CREATE TABLE deeds (user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, kind TEXT NOT NULL, k TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (user_id, kind, k));
CREATE TABLE unlocks (user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, env TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (user_id, env));
-- 在這之前就加入的玩家，原本能用的場景全部保留
INSERT INTO unlocks SELECT id, 'city', made FROM users;
INSERT INTO unlocks SELECT id, 'snow', made FROM users;
