import React, { useEffect, useRef } from 'react';
import api from '../lib/api';
import { useAuth } from '../context/AuthContext';

export default function GoogleButton() {
  const box = useRef(null);
  const { loginGoogle } = useAuth();

  useEffect(() => {
    Promise.resolve(api.get('/api/auth/config')).then((res) => {
      const data = res?.data;
      if (!data?.google_client_id) return;
      const script = document.createElement('script');
      script.src = 'https://accounts.google.com/gsi/client';
      script.onload = () => {
        if (!box.current) return;
        window.google.accounts.id.initialize({
          client_id: data.google_client_id,
          callback: (r) => loginGoogle(r.credential),
        });
        window.google.accounts.id.renderButton(box.current, { theme: 'outline', size: 'large', width: 300 });
      };
      document.head.appendChild(script);
    }).catch(() => {});
  }, [loginGoogle]);

  return <div ref={box} style={{ display: 'flex', justifyContent: 'center', marginTop: 12 }} />;
}
