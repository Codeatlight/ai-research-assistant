import { useEffect, useState } from 'react';
import { Loader2 } from 'lucide-react';
import { API_BASE_URL } from '../config';

/**
 * The API runs on a free host that sleeps when idle and takes about a minute to wake.
 * This pings it as soon as the site opens and, if it is slow to answer, explains the wait
 * instead of letting the first upload look broken.
 */
const ServerStatus = () => {
  const [state, setState] = useState<'checking' | 'waking' | 'ready' | 'down'>('checking');

  useEffect(() => {
    let cancelled = false;
    const slow = setTimeout(() => !cancelled && setState(s => (s === 'checking' ? 'waking' : s)), 2500);
    const ping = async (attempt: number): Promise<void> => {
      try {
        const res = await fetch(`${API_BASE_URL}/`, { cache: 'no-store' });
        if (!res.ok) throw new Error(String(res.status));
        if (!cancelled) setState('ready');
      } catch {
        if (cancelled) return;
        if (attempt >= 8) { setState('down'); return; }
        await new Promise(r => setTimeout(r, 10000));
        return ping(attempt + 1);
      }
    };
    ping(1);
    return () => { cancelled = true; clearTimeout(slow); };
  }, []);

  if (state === 'checking' || state === 'ready') return null;
  return (
    <div role="status" className="fixed top-4 left-1/2 -translate-x-1/2 z-50 bg-neo-yellow text-gray-900 neo-border neo-shadow-sm rounded-2xl px-5 py-3 font-bold flex items-center gap-3 max-w-[90vw]">
      {state === 'waking' ? (
        <><Loader2 className="w-5 h-5 animate-spin shrink-0" /> Starting the server. It runs on free hosting, so this can take up to a minute.</>
      ) : (
        <>The server isn't answering right now. Please try again in a few minutes.</>
      )}
    </div>
  );
};

export default ServerStatus;
