import React from 'react';
import {Composition, Still} from 'remotion';
import {ArticleCover} from './ArticleCover';
import {EffortVideo} from './EffortVideo';
import {FPS, H, TL, W} from './lib';
import {TeciliVideo, TL_TECILI} from './yukaz/TeciliVideo';
import {QiymetVideo, TL_QIYMET} from './yukaz/QiymetVideo';
import {CoverQiymet, CoverTecili} from './yukaz/Covers';
import {CtrlXVVideo, TL_CTRLXV} from './yukaz/CtrlXVVideo';
import {CoverCtrlXV} from './yukaz/CoverCtrlXV';

export const Root: React.FC = () => (
  <>
    <Composition
      id="EffortVideo"
      component={EffortVideo}
      durationInFrames={Math.round(TL.duration * FPS)}
      fps={FPS}
      width={W}
      height={H}
    />
    <Still id="ArticleCover" component={ArticleCover} width={2000} height={800} />
    {/* Yük.az Instagram Reels, 1080×1920 — see yukaz/README.md */}
    <Composition id="YukazTecili" component={TeciliVideo} durationInFrames={Math.round(TL_TECILI.duration * TL_TECILI.fps)} fps={TL_TECILI.fps} width={1080} height={1920} defaultProps={{guides: false}} />
    <Composition id="YukazQiymet" component={QiymetVideo} durationInFrames={Math.round(TL_QIYMET.duration * TL_QIYMET.fps)} fps={TL_QIYMET.fps} width={1080} height={1920} defaultProps={{guides: false}} />
    <Composition id="YukazCtrlXV" component={CtrlXVVideo} durationInFrames={Math.round(TL_CTRLXV.duration * TL_CTRLXV.fps)} fps={TL_CTRLXV.fps} width={1080} height={1920} defaultProps={{guides: false}} />
    <Still id="YukazCoverCtrlXV" component={CoverCtrlXV} width={1080} height={1920} defaultProps={{guides: false}} />
    <Still id="YukazCoverTecili" component={CoverTecili} width={1080} height={1920} defaultProps={{guides: false}} />
    <Still id="YukazCoverQiymet" component={CoverQiymet} width={1080} height={1920} defaultProps={{guides: false}} />
  </>
);
