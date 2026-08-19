import { Pause, Play, RefreshCcw, Send, Sparkles, Trash2 } from "lucide-react";
import { FormEvent, useEffect, useMemo, useState } from "react";

import {
  broadcastStateSync,
  forceHatch,
  getAdminState,
  removeAnimal,
  resetSession,
  setQueuePaused,
  simulateGift,
} from "../services/api";

type AdminState = {
  session: { id: string | null; total_gifts: number; total_eggs: number; total_animals: number };
  queue: { size: number; paused: boolean };
  counts: Record<string, number>;
  recent_events: { id: string; gift_name: string; quantity: number; created_at: string }[];
  event_log: { id: string; type: string; created_at: string; payload: Record<string, unknown> }[];
  users: {
    id: string;
    username: string;
    display_name: string;
    xp: number;
    level: number;
    total_gifts: number;
    total_eggs: number;
    total_animals: number;
    legendary_animals: number;
  }[];
  eggs: { id: string; rarity: string; species: string; status: string; hatch_at: string | null }[];
  animals: { id: string; species: string; rarity: string; name: string; level: number; xp: number; state: string }[];
  ranking: {
    top_gifts: { display_name: string; value: number; level: number }[];
    top_xp: { display_name: string; value: number; level: number }[];
    top_animals: { display_name: string; value: number; level: number }[];
    top_legendary: { display_name: string; value: number; level: number }[];
  };
  gifts: Record<string, { display_name: string; impact: string; egg_count: number; allowed_rarities: string[]; hatch_time: number }>;
  rarities: Record<string, { key: string; weight: number; color: string; species: string[] }>;
  animal_types: Record<string, { coin_value: number; animal_name: string; egg_name: string; rarity: string; behavior: string }>;
};

const emptyState: AdminState = {
  session: { id: null, total_gifts: 0, total_eggs: 0, total_animals: 0 },
  queue: { size: 0, paused: false },
  counts: {},
  recent_events: [],
  event_log: [],
  users: [],
  eggs: [],
  animals: [],
  ranking: { top_gifts: [], top_xp: [], top_animals: [], top_legendary: [] },
  gifts: {},
  rarities: {},
  animal_types: {},
};

export function AdminPage() {
  const [username, setUsername] = useState("joao");
  const [displayName, setDisplayName] = useState("Joao");
  const [giftName, setGiftName] = useState("Rose");
  const [quantity, setQuantity] = useState(1);
  const [coinValue, setCoinValue] = useState(1);
  const [forcedRarity, setForcedRarity] = useState("");
  const [search, setSearch] = useState("");
  const [state, setState] = useState<AdminState>(emptyState);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const users = useMemo(
    () =>
      state.users.filter((user) =>
        `${user.username} ${user.display_name}`.toLowerCase().includes(search.toLowerCase()),
      ),
    [search, state.users],
  );

  async function refresh() {
    setState(await getAdminState());
  }

  useEffect(() => {
    refresh().catch(() => undefined);
    const interval = window.setInterval(() => refresh().catch(() => undefined), 3000);
    return () => window.clearInterval(interval);
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    await run(async () => {
      await simulateGift({
        username,
        display_name: displayName,
        gift_name: giftName,
        quantity,
        coins: coinValue,
        forced_rarity: forcedRarity || null,
      });
    });
  }

  async function quickGift(name: string) {
    setGiftName(name);
    const quickCoins = name === "Galaxy" ? 10000 : name === "Dino" ? 1000 : 1;
    setCoinValue(quickCoins);
    await run(async () => {
      await simulateGift({
        username,
        display_name: displayName,
        gift_name: name,
        quantity,
        coins: quickCoins,
        forced_rarity: forcedRarity || null,
      });
    });
  }

  async function run(action: () => Promise<unknown>) {
    setBusy(true);
    setError(null);
    try {
      await action();
      await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Erro ao executar acao");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="admin-page">
      <aside className="admin-sidebar">
        <h1>Galinheiro da Live</h1>
        <a href="/live">Abrir /live</a>
        <button className="sidebar-button" onClick={() => run(broadcastStateSync)} type="button">
          <RefreshCcw size={18} />
          Sincronizar
        </button>
      </aside>

      <section className="admin-content">
        <header className="admin-header">
          <div>
            <p>Sessao atual</p>
            <h2>{state.session.id ?? "Aguardando backend"}</h2>
          </div>
          <div className="header-actions">
            <button className="icon-button" type="button" title="Resetar sessao" onClick={() => run(resetSession)}>
              <RefreshCcw size={20} />
            </button>
            <button className="icon-button" type="button" title={state.queue.paused ? "Retomar fila" : "Pausar fila"} onClick={() => run(() => setQueuePaused(!state.queue.paused))}>
              {state.queue.paused ? <Play size={20} /> : <Pause size={20} />}
            </button>
          </div>
        </header>

        <div className="metrics-grid">
          <Metric label="Usuarios" value={state.counts.users ?? 0} />
          <Metric label="Presentes" value={state.session.total_gifts} />
          <Metric label="Ovos ativos" value={state.counts.active_eggs ?? 0} />
          <Metric label="Animais" value={state.counts.animals ?? 0} />
          <Metric label="Raros" value={state.counts.rare ?? 0} />
          <Metric label="Epicos" value={state.counts.epic ?? 0} />
          <Metric label="Lendarios" value={state.counts.legendary ?? 0} />
          <Metric label="XP total" value={state.counts.xp ?? 0} />
        </div>

        <form className="admin-panel" onSubmit={submit}>
          <h3>Simulador de presentes</h3>
          <div className="quick-actions">
            <button type="button" onClick={() => quickGift("Rose")}>Simular Rosa</button>
            <button type="button" onClick={() => quickGift("Dino")}>Simular Dino</button>
            <button type="button" onClick={() => quickGift("Galaxy")}>Simular Galaxy</button>
            <button type="button" onClick={() => run(() => forceHatch())}>
              <Sparkles size={16} />
              Forcar hatch
            </button>
          </div>
          <div className="form-grid">
            <label>Usuario<input value={username} onChange={(event) => setUsername(event.target.value)} /></label>
            <label>Nome exibido<input value={displayName} onChange={(event) => setDisplayName(event.target.value)} /></label>
            <label>
              Presente
              <select value={giftName} onChange={(event) => setGiftName(event.target.value)}>
                <option>Rose</option>
                <option>Dino</option>
                <option>Galaxy</option>
              </select>
            </label>
            <label>Quantidade<input min={1} max={100} type="number" value={quantity} onChange={(event) => setQuantity(Number(event.target.value))} /></label>
            <label>
              Moedas do nascimento
              <select value={coinValue} onChange={(event) => setCoinValue(Number(event.target.value))}>
                {[1, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000].map((coins) => (
                  <option key={coins} value={coins}>
                    {coins} - {state.animal_types[String(coins)]?.animal_name ?? "Animal"}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Forcar raridade
              <select value={forcedRarity} onChange={(event) => setForcedRarity(event.target.value)}>
                <option value="">Automatico</option>
                <option value="COMMON">Comum</option>
                <option value="UNCOMMON">Incomum</option>
                <option value="RARE">Raro</option>
                <option value="EPIC">Epico</option>
                <option value="LEGENDARY">Lendario</option>
              </select>
            </label>
          </div>
          {error && <p className="error">{error}</p>}
          <button className="primary-button" disabled={busy} type="submit">
            <Send size={18} />
            {busy ? "Executando" : "Enviar evento"}
          </button>
        </form>

        <div className="admin-columns">
          <section className="admin-panel">
            <h3>Ranking</h3>
            <Ranking title="Top presentes" rows={state.ranking.top_gifts} />
            <Ranking title="Top XP" rows={state.ranking.top_xp} />
          </section>

          <section className="admin-panel">
            <h3>Usuarios</h3>
            <input placeholder="Pesquisar usuario" value={search} onChange={(event) => setSearch(event.target.value)} />
            <div className="table-list">
              {users.slice(0, 12).map((user) => (
                <div className="data-row" key={user.id}>
                  <span>{user.display_name}</span>
                  <strong>NV {user.level}</strong>
                  <small>{user.xp} XP</small>
                </div>
              ))}
            </div>
          </section>
        </div>

        <div className="admin-columns">
          <section className="admin-panel">
            <h3>Ovos</h3>
            <div className="table-list">
              {state.eggs.slice(0, 14).map((egg) => (
                <div className="data-row" key={egg.id}>
                  <span>{egg.species}</span>
                  <strong>{egg.rarity}</strong>
                  <small>{egg.status}</small>
                </div>
              ))}
            </div>
          </section>

          <section className="admin-panel">
            <h3>Animais</h3>
            <div className="table-list">
              {state.animals.slice(0, 14).map((animal) => (
                <div className="data-row" key={animal.id}>
                  <span>{animal.name}</span>
                  <strong>{animal.rarity}</strong>
                  <button className="mini-button" type="button" title="Remover animal" onClick={() => run(() => removeAnimal(animal.id))}>
                    <Trash2 size={14} />
                  </button>
                </div>
              ))}
            </div>
          </section>
        </div>

        <div className="admin-columns">
          <section className="admin-panel">
            <h3>Presentes</h3>
            <div className="config-grid">
              {Object.entries(state.animal_types).map(([key, animal]) => (
                <div className="config-item" key={key}>
                  <strong>{animal.coin_value} moedas</strong>
                  <span>{animal.egg_name} · {animal.animal_name} · {animal.rarity}</span>
                </div>
              ))}
            </div>
          </section>
          <section className="admin-panel">
            <h3>Raridades</h3>
            <div className="config-grid">
              {Object.entries(state.rarities).map(([key, rarity]) => (
                <div className="config-item" key={key}>
                  <strong>{rarity.key}</strong>
                  <span>Peso {rarity.weight} · {rarity.species?.join(", ")}</span>
                </div>
              ))}
            </div>
          </section>
        </div>

        <section className="admin-panel">
          <h3>Event log</h3>
          <div className="event-list">
            {state.event_log.slice(0, 18).map((event) => (
              <div className="event-row" key={event.id}>
                <span>{event.type}</span>
                <time>{new Date(event.created_at).toLocaleTimeString()}</time>
              </div>
            ))}
          </div>
        </section>
      </section>
    </main>
  );
}

function Metric({ label, value }: { label: string; value: number }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function Ranking({ title, rows }: { title: string; rows: { display_name: string; value: number; level: number }[] }) {
  return (
    <div className="ranking-block">
      <h4>{title}</h4>
      {rows.slice(0, 5).map((row, index) => (
        <div className="data-row" key={`${title}-${row.display_name}`}>
          <span>{index + 1}. {row.display_name}</span>
          <strong>{row.value}</strong>
          <small>NV {row.level}</small>
        </div>
      ))}
    </div>
  );
}
