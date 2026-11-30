import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Film} from './Film';
import {FILM} from './config';

const Root:React.FC=()=> <Composition id="DryStockHackathonFinal" component={Film} width={FILM.width} height={FILM.height} fps={FILM.fps} durationInFrames={FILM.frames} defaultProps={{audioSrc:null}}/>;
registerRoot(Root);
