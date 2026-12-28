/**
 * The leaking kitchen behind PhotoMap.astro, with a camera frame around each
 * photo in PHOTO_SHOTS. It is SVG markup with every style written inline, so
 * the page and the share images (pages/og/) draw the same picture. The
 * numbers on the frames are not part of it: each user draws its own, so they
 * stay readable at its size.
 */
import { PHOTO_SHOTS } from './data';

export const PHOTO_MAP_W = 960;
export const PHOTO_MAP_H = 520;

export const PHOTO_MAP_ALT =
  'A kitchen with a burst supply line under the sink. Water covers the floor, has soaked the bottom of a wall, and has reached a chair and a box. Part of another wall has been opened. Numbered frames mark the five shots listed below.';

// Strokes. The fill comes from each shape; the group below defaults it to none.
const line = 'stroke="#6b655e" stroke-width="2.5"';
const thin = 'stroke="#6b655e" stroke-width="1.5"';
const handle = 'stroke="#6b655e" stroke-width="4"';
const pipe = 'stroke="#44403b" stroke-width="6"';
const chair = 'stroke="#8a6a3f" stroke-width="6"';
const wet = 'stroke="#3d75d8" stroke-width="6"';
const water = 'stroke="#3d75d8" stroke-width="2.5"';
const spray = 'stroke="#3d75d8" stroke-width="4"';
const frame = 'stroke="#000000" stroke-width="4" stroke-linecap="square" stroke-linejoin="miter"';

/** The corners of a camera frame. Its number goes in the top left one. */
const corners = ({ x, y, w, h }: (typeof PHOTO_SHOTS)[number]) => {
  const c = Math.min(26, w / 4);
  return [
    `M${x + w - c} ${y}H${x + w}V${y + c}`,
    `M${x + w} ${y + h - c}V${y + h}H${x + w - c}`,
    `M${x + c} ${y + h}H${x}V${y + h - c}`,
  ].join('');
};

const ticks = Array.from({ length: 11 }, (_, i) => `M662 ${388 - i * 9}h${i % 2 ? 6 : 10}`).join('');

export const KITCHEN_ALT = 'A kitchen with a burst pipe under the sink and water across the floor.';

/** The kitchen on its own, for the home page. Goes inside <svg viewBox="0 0 960 520">. */
export const KITCHEN_SCENE = `<g fill="none" stroke-linejoin="round" stroke-linecap="round">
<!-- Room -->
<rect width="${PHOTO_MAP_W}" height="400" fill="#ffffff"/>
<rect y="400" width="${PHOTO_MAP_W}" height="120" fill="#e6e0d8"/>
<path d="M0 400H960" ${line}/>
<rect x="-4" y="386" width="756" height="14" ${line} fill="#f5f3f1"/>
<rect x="902" y="386" width="70" height="14" ${line} fill="#f5f3f1"/>

<!-- Window over the sink, upper cabinets -->
<rect x="416" y="76" width="88" height="104" ${line} fill="#f1f5fb"/>
<path d="M460 76V180M416 128H504M408 182H512" ${line}/>
${[320, 520]
  .map(
    (x) =>
      `<rect x="${x}" y="70" width="80" height="116" ${line} fill="#f5f3f1"/><rect x="${x + 10}" y="80" width="60" height="96" ${thin}/>`,
  )
  .join('')}
<path d="M384 150v16M536 150v16" ${handle}/>

<!-- Fridge -->
<rect x="214" y="128" width="98" height="266" rx="5" ${line} fill="#f5f3f1"/>
<path d="M214 218H312" ${line}/>
<path d="M300 178v26M300 232v46" ${handle}/>

<!-- Base cabinets and counter -->
<rect x="324" y="386" width="272" height="14" fill="#6b655e"/>
<rect x="320" y="268" width="280" height="120" ${line} fill="#f5f3f1"/>
<rect x="330" y="278" width="60" height="100" ${thin}/>
<rect x="530" y="278" width="60" height="100" ${thin}/>
<path d="M340 290v16M580 290v16" ${handle}/>
<path d="M460 254v-30a13 13 0 0 1 26 0v8" ${pipe}/>
<rect x="314" y="254" width="292" height="14" rx="2" ${line} fill="#d7d2cc"/>

<!-- Open sink cabinet -->
<rect x="402" y="270" width="116" height="118" ${line} fill="#d7cfc5"/>
<path d="M428 269h64v15a8 8 0 0 1-8 8h-48a8 8 0 0 1-8-8z" ${line} fill="#ffffff"/>
<path d="M474 292v36a11 11 0 0 0 22 0v-6h20" ${pipe}/>
<path d="M402 270l-30-5v136l30-13zM518 270l30-5v136l-30-13z" ${line} fill="#ece7e1"/>

<!-- Water: inside the cabinet, over its edge, across the floor -->
<path d="M403 374h114v13h-114zM404 388h112v14h-112z" fill="#b4c9ef"/>
<path d="M44 426c0-22 170-26 416-26s424 4 424 24c0 16-110 16-196 26-78 10-140 24-236 22-88-2-130-18-212-20-104-2-196-6-196-26z" fill="#b4c9ef"/>
<path d="M403 374h114M300 428h70M418 450h92M560 424h58M250 440h34M772 424h40" ${water}/>

<!-- Burst supply line -->
<path d="M440 292v22M440 334v30" ${pipe}/>
<path d="M430 364h20M440 364v10" ${pipe}/>
<path d="M433 314l5 4 4-5 5 4M433 334l5-4 4 5 5-4" ${line}/>
<path d="M434 324l-20-10M432 328l-20 10M447 322l14-10M448 328l14 12M436 332l-8 18" ${spray}/>

<!-- Soaked wall and tape measure -->
<path d="M601 400v-76c16-8 30-2 46-6 16-5 28-4 44-2 20 2 38-6 61-2v86z" fill="#3d75d8" fill-opacity="0.2"/>
<path d="M601 324c16-8 30-2 46-6 16-5 28-4 44-2 20 2 38-6 61-2" ${water}/>
<rect x="662" y="292" width="18" height="108" ${line} fill="#ffd166"/>
<path d="M658 291h26" ${handle}/>
<path d="${ticks}" ${thin}/>
<rect x="650" y="396" width="42" height="36" rx="8" fill="#44403b"/>
<circle cx="671" cy="414" r="9" fill="#ffd166"/>

<!-- Opened wall: studs, bottom plate, wet insulation, and the piece cut out -->
<path d="M752 400V256l14-7 18 6 22-9 24 8 22-6 24 9 26-6v149z" ${line} fill="#8f8377"/>
${[766, 834]
  .map(
    (x) =>
      `<rect x="${x}" y="264" width="54" height="122" fill="#f4dfd6"/>` +
      `<path d="M${x + 11} 282q16-11 32 0M${x + 11} 304q16-11 32 0M${x + 11} 326q16-11 32 0" ${thin}/>` +
      `<path d="M${x} 344q13.5-9 27 0t27 0v42h-54z" fill="#8fa9dc"/>`,
  )
  .join('')}
${[752, 820, 888].map((x) => `<rect x="${x}" y="260" width="14" height="126" ${thin} fill="#e8cfa4"/>`).join('')}
<rect x="752" y="386" width="150" height="14" ${thin} fill="#e8cfa4"/>

<!-- Chair and box standing in the water -->
<path d="M78 350v82M122 350v82" ${chair}/>
<path d="M78 412v20M122 412v20" ${wet}/>
<path d="M80 272v72M120 272v72M80 280h40M80 300h40M80 320h40" ${chair}/>
<path d="M78 342h44l8 12H70z" ${line} fill="#e8cfa4"/>
<rect x="138" y="376" width="60" height="62" fill="#dcbf93"/>
<path d="M138 416q10-7 20 0t20 0 20 0v22h-60z" fill="#8fa9dc"/>
<path d="M160 376v18h16v-18z" ${thin} fill="#f5f3f1"/>
<rect x="138" y="376" width="60" height="62" ${line}/>
</g>`;

/** The kitchen with its camera frames. Same viewBox. */
export const PHOTO_MAP_SCENE = `${KITCHEN_SCENE}
<g fill="none">${PHOTO_SHOTS.map((s) => `<path d="${corners(s)}" ${frame}/>`).join('')}</g>`;
