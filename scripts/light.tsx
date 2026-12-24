// The page that guests get: the same components as in app/page.tsx, brought to life by the small twin of React (scripts/light.mjs).
import {hydrateRoot} from 'react-dom/client';
import Home from '../app/page';
hydrateRoot(document.getElementById('s3')!,<Home/>);
