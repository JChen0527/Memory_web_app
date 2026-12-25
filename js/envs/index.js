/* 環境包註冊處
   新增環境：複製一個檔案、改內容、在這裡加一行。核心程式不用動。
   每個環境包要有：
   id, name, stages[4]      名稱與四個舊化階段的說法
   traits{moisture,bleed,affinity,opacity,dry,bleedColor}  與其他材質結合時的特性
   glsl                     舊化材質：lay_<id>(d,a,b,age,sh, out cov,h,col,rough,opac)
   gesture{kind:'rub'|'hold', radius, power}               摸亮的手勢
   particle{colors,size,gravity,spread,soft,rate}          掉落的東西
   sound{rub:[頻率,Q],amb:[頻率,音量]}
   air{mode,count,color,...}                               空氣中的東西
   bg                       遠景著色
   build({renderer,THREE}) → {group, update(light,t)}       近景 3D
   nightLift（可不填）      夜裡額外補的環境光
   sun(light) → Vector3     主光方向 */
import window_ from './window.js';
import forest from './forest.js';
import snow from './snow.js';
export const ENVS = [window_, forest, snow];
export const envOf = id => ENVS.find(e => e.id === id) || ENVS[0];
export const envIndex = id => Math.max(0, ENVS.findIndex(e => e.id === id));
