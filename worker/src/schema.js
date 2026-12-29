// 資料表由後端自己建立和升級：部署用的權杖沒有資料庫權限。只往後加新檔案，舊檔案上線後就不能再改
import m1 from '../migrations/0001_init.sql';
import m2 from '../migrations/0002_foil.sql';
import m3 from '../migrations/0003_unlock.sql';
import m4 from '../migrations/0004_share.sql';
export const MIGRATIONS = [m1, m2, m3, m4]; let done = null;
const lines = sql => sql.replace(/--.*$/gm, '').split(';').map(s => s.trim()).filter(Boolean), at = async D => (await D.prepare('SELECT MAX(v) AS v FROM schema_v').first())?.v || 0;
async function run(D) {
  await D.prepare('CREATE TABLE IF NOT EXISTS schema_v (v INTEGER PRIMARY KEY, at INTEGER NOT NULL)').run();
  for (let v = await at(D); v < MIGRATIONS.length; v++) try { await D.batch([D.prepare('INSERT INTO schema_v VALUES (?,?)').bind(v + 1, Date.now()), ...lines(MIGRATIONS[v]).map(s => D.prepare(s))]); } // 整批一起成功或一起不算
    catch (e) { if (await at(D) <= v) throw e; } // 別的請求同時做完了
}
export const ready = D => done ||= run(D).catch(e => { done = null; throw e; });
