import {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

export const W = 1080;
export const H = 1920;

/**
 * Instagram Reels safe zone on a 1080×1920 canvas.
 * top: profile / "Reels" header; bottom: caption, username, audio;
 * right: like / comment / share / remix column. Key content stays inside.
 * Cover crops: profile grid shows the centre 3:4 (y 240–1680),
 * some surfaces still show the centre 1:1 (y 420–1500).
 */
export const SAFE = {top: 260, bottom: 1480, left: 90, right: 930};
export const SAFE_W = SAFE.right - SAFE.left;
export const SAFE_CX = (SAFE.left + SAFE.right) / 2;
export const CROP_34 = {top: 240, bottom: 1680};
export const CROP_11 = {top: 420, bottom: 1500};

export const C = {
  bg: '#141312',
  panel: '#1E1C1A',
  panelHi: '#2A2724',
  line: 'rgba(246,243,238,0.10)',
  lineHi: 'rgba(246,243,238,0.20)',
  cream: '#F6F3EE',
  creamDim: 'rgba(246,243,238,0.68)',
  muted: 'rgba(246,243,238,0.42)',
  faint: 'rgba(246,243,238,0.14)',
  orange: '#FF4C00',
  orangeHi: '#FF7A3D',
  grey: '#4A4A4A',
  ink: '#141312',
};

export const F = {
  display: '"Unbounded", "Inter Variable", sans-serif',
  sans: '"Inter Variable", Inter, system-ui, sans-serif',
  mono: '"JetBrains Mono", ui-monospace, monospace',
};

export const PHONE = '050 209 62 99';

export const useBrandFonts = () => {
  const [handle] = useState(() => delayRender('brand fonts'));
  useEffect(() => {
    const unb = new FontFace('Unbounded', `url(${staticFile('fonts/Unbounded.ttf')})`, {weight: '200 900'});
    (document.fonts as unknown as {add: (f: FontFace) => void}).add(unb);
    Promise.all([
      unb.load(),
      document.fonts.load('400 20px "JetBrains Mono"'),
      document.fonts.load('600 20px "JetBrains Mono"'),
      document.fonts.load('400 20px "Inter Variable"'),
      document.fonts.load('600 20px "Inter Variable"'),
    ]).then(() => continueRender(handle));
  }, [handle]);
};

/** Light, paper-like palette for illustrated pieces. Brand orange/grey stay the anchors. */
export const LC = {
  bg: '#F7F4EF',
  paper: '#FFFFFF',
  ink: '#161514',
  inkDim: 'rgba(22,21,20,0.62)',
  muted: 'rgba(22,21,20,0.40)',
  line: 'rgba(22,21,20,0.10)',
  orange: '#FF4C00',
  orangeHi: '#FF7A3D',
  grey: '#4A4A4A',
  greyLo: '#3A3938',
  ghost: '#C4BCB1',
  wallA: '#ECE6DE',
  floorA: '#D9C9B5',
  wallB: '#FBE8DC',
  floorB: '#E9D6C0',
  kraft: '#C99C6C',
  kraftLo: '#AC8053',
  leaf: '#2E5B4E',
  leafHi: '#3F7565',
  glass: '#DCE7EA',
  cream: '#F6F3EE',
};
