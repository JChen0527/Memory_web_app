-- 分享時一起送的照片、影片、聲音。連結裡的鑰匙只存雜湊；media 是分享當下有哪幾個檔案，之後再加的不會跟著送出去
CREATE TABLE shares (hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, ball_id TEXT NOT NULL, media TEXT NOT NULL, made INTEGER NOT NULL, expires INTEGER NOT NULL);
CREATE INDEX shares_ball ON shares(user_id, ball_id);
