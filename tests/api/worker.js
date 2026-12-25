// 測試專用入口：把 Google 換成假的登入服務。正式入口 worker/src/index.js 沒有這個開關
import { makeApp } from '../../worker/src/app.js';
import { PROVIDERS } from '../../worker/src/auth.js';
const f = p => e => e.FAKE + p;
export default makeApp({ google: { ...PROVIDERS.google, auth: f('/auth'), token: f('/token'), jwks: f('/jwks'), iss: ['https://fake.test'] }, line: { ...PROVIDERS.line, auth: f('/auth'), token: f('/token-line'), iss: ['https://fake.test'] } });
