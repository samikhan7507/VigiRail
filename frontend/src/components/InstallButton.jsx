import React, { useEffect, useState } from 'react';

let saved = null;
window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  saved = e;
  window.dispatchEvent(new Event('can-install'));
});

export default function InstallButton() {
  const [ready, setReady] = useState(Boolean(saved));
  const [help, setHelp] = useState(false);
  useEffect(() => {
    const on = () => setReady(true);
    window.addEventListener('can-install', on);
    return () => window.removeEventListener('can-install', on);
  }, []);
  if (window.matchMedia?.('(display-mode: standalone)').matches) return null;
  const install = async () => {
    if (!ready || !saved) return setHelp(true);
    await saved.prompt();
    saved = null;
    setReady(false);
  };
  return (
    <div style={{ marginTop: 12 }}>
      <button type="button" className="btn btn-block" onClick={install}>Install VigiRail app</button>
      {help && <p className="login-sub">Open your browser menu and choose “Install app” or “Add to Home screen”.</p>}
    </div>
  );
}
