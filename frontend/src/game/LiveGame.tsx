import Phaser from "phaser";
import { useEffect, useRef } from "react";

import { LiveGameScene } from "./LiveGameScene";
import type { GameEvent } from "../types/events";

type Props = {
  events: GameEvent[];
};

export function LiveGame({ events }: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const gameRef = useRef<Phaser.Game | null>(null);
  const sceneRef = useRef<LiveGameScene | null>(null);
  const lastEventIdRef = useRef<string | null>(null);

  useEffect(() => {
    if (!containerRef.current || gameRef.current) {
      return;
    }

    const scene = new LiveGameScene();
    sceneRef.current = scene;
    gameRef.current = new Phaser.Game({
      type: Phaser.AUTO,
      parent: containerRef.current,
      width: 1920,
      height: 1080,
      backgroundColor: "#87b96b",
      scale: {
        mode: Phaser.Scale.FIT,
        autoCenter: Phaser.Scale.CENTER_BOTH,
      },
      scene,
    });

    return () => {
      gameRef.current?.destroy(true);
      gameRef.current = null;
    };
  }, []);

  useEffect(() => {
    const latest = events[0];
    if (!latest || latest.event_id === lastEventIdRef.current) {
      return;
    }
    lastEventIdRef.current = latest.event_id;
    sceneRef.current?.handleGameEvent(latest);
  }, [events]);

  return <div className="game-canvas" ref={containerRef} />;
}
