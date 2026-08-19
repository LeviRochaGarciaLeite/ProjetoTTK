export type GameEventType =
  | "GIFT_RECEIVED"
  | "EGG_CREATED"
  | "EGG_UPDATED"
  | "EGG_HATCHING"
  | "EGG_HATCHED"
  | "ANIMAL_CREATED"
  | "ANIMAL_UPDATED"
  | "ANIMAL_REMOVED"
  | "XP_UPDATED"
  | "LEVEL_UP"
  | "SPECIAL_EVENT"
  | "RANKING_UPDATED"
  | "STATE_SYNC"
  | "SESSION_UPDATED";

export type GameEvent = {
  type: GameEventType;
  event_id: string;
  payload: Record<string, unknown>;
};

export type UserPayload = {
  id: string;
  username: string;
  display_name: string;
  level: number;
  xp: number;
};

export type AnimalPayload = {
  id: string;
  owner_id: string;
  species: string;
  animal_name: string;
  rarity: string;
  behavior: string;
  coin_value: number;
  name: string;
  level: number;
  xp: number;
  x: number;
  y: number;
  state: string;
  is_active: boolean;
};

export type EggPayload = {
  id: string;
  owner_id: string;
  rarity: string;
  species: string;
  egg_type: string;
  coin_value: number;
  status: string;
  x: number;
  y: number;
  hatch_at: string | null;
  hatched_at: string | null;
};

export type RankingEntry = {
  user_id: string;
  display_name: string;
  username: string;
  value: number;
  level: number;
};

export type RankingPayload = {
  top_gifts: RankingEntry[];
  top_xp: RankingEntry[];
  top_animals: RankingEntry[];
  top_legendary: RankingEntry[];
};

export type LiveSnapshot = {
  server_time: string;
  eggs: EggPayload[];
  animals: AnimalPayload[];
  ranking: RankingPayload;
  rarities: Record<string, { key: string; color: string; weight: number }>;
};
