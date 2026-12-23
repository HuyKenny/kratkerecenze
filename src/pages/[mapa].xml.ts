import { mapa, mapy } from '../lib/xml';
export const getStaticPaths = () => Object.keys(mapy).map((m) => ({ params: { mapa: m } }));
export const GET = ({ params }: any) => mapa(params.mapa);
