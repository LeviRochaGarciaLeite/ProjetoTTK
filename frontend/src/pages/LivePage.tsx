import { LiveGame } from "../game/LiveGame";
import { useLiveEvents } from "../hooks/useLiveEvents";

export function LivePage() {
  const { connected, events } = useLiveEvents();

  return (
    <main className="live-page">
      <LiveGame events={events} />
      <div className="live-status" data-connected={connected}>
        {connected ? "AO VIVO" : "CONECTANDO"}
      </div>
    </main>
  );
}
