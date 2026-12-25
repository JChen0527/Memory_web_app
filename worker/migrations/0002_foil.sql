-- 閃卡：0 是一般，1 以上是亮膜的種類。抽到就固定，之後增加新種類也不影響舊的
ALTER TABLE media ADD COLUMN foil INTEGER NOT NULL DEFAULT 0;
