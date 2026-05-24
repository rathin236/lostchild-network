import { useEffect, useRef } from "react";
import mapboxgl from "mapbox-gl";
import "mapbox-gl/dist/mapbox-gl.css";

interface Props {
  center?: [number, number];
  zoom?: number;
}

export function Map({ center = [-79.3832, 43.6532], zoom = 12 }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<mapboxgl.Map | null>(null);

  useEffect(() => {
    const token = import.meta.env.VITE_MAPBOX_TOKEN;
    if (!containerRef.current || !token) return;
    mapboxgl.accessToken = token;
    const map = new mapboxgl.Map({
      container: containerRef.current,
      style: "mapbox://styles/mapbox/dark-v11",
      center,
      zoom,
    });
    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const hasToken = Boolean(import.meta.env.VITE_MAPBOX_TOKEN);
  return (
    <div className="relative h-[480px] w-full overflow-hidden rounded-lg border border-white/5">
      <div ref={containerRef} className="absolute inset-0" />
      {!hasToken && (
        <div className="absolute inset-0 flex items-center justify-center bg-bg-panel/80 text-sm text-slate-400">
          Set <code className="mx-1 font-mono">VITE_MAPBOX_TOKEN</code> in apps/web/.env to render the map.
        </div>
      )}
    </div>
  );
}
