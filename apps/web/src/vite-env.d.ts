/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_MAPBOX_TOKEN?: string;
  readonly VITE_API_BASE?: string;
  readonly VITE_RESPONDER_ID?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
