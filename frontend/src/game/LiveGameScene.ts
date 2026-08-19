import Phaser from "phaser";

import type {
  AnimalPayload,
  EggPayload,
  GameEvent,
  LiveSnapshot,
  RankingPayload,
  UserPayload,
} from "../types/events";

type MovingAnimal = {
  body: Phaser.GameObjects.Container;
  label: Phaser.GameObjects.Text;
  behavior: string;
  targetX: number;
  targetY: number;
  speed: number;
};

type EggView = {
  body: Phaser.GameObjects.Container;
  shell: Phaser.GameObjects.Ellipse | Phaser.GameObjects.Image;
  label: Phaser.GameObjects.Text;
  countdown: Phaser.GameObjects.Text;
  cracks?: Phaser.GameObjects.Graphics;
  hatchAt: number | null;
};

const rarityColors: Record<string, number> = {
  COMMON: 0xffd65a,
  UNCOMMON: 0x78d284,
  RARE: 0x6bb7ff,
  EPIC: 0xb780ff,
  MYTHIC: 0x50b46b,
  MAGICAL: 0xff83d8,
  LEGENDARY: 0xffd24a,
  SUPREME: 0xff5a35,
};

const animalAssetBySpecies: Record<string, string> = {
  chicken: "chicken",
  rare_chick: "chick",
  duck: "duck",
  turkey: "turkey",
  peacock: "peacock",
  owl: "owl",
  eagle: "eagle",
  alligator: "alligator",
  dinosaur: "dinosaur",
  unicorn: "unicorn",
  dragon: "dragon",
  legendary_dragon: "legendary-dragon",
};

const eggAssetKeys = [
  "common",
  "spotted",
  "blue",
  "large",
  "shiny",
  "lunar",
  "golden",
  "cracked-green",
  "jurassic",
  "rainbow",
  "fire",
  "legendary",
];

export class LiveGameScene extends Phaser.Scene {
  private animals = new Map<string, MovingAnimal>();
  private eggs = new Map<string, EggView>();
  private eggSlots = new Map<string, number>();
  private rankingText?: Phaser.GameObjects.Text;
  private chickenCountText?: Phaser.GameObjects.Text;

  constructor() {
    super("LiveGameScene");
  }

  preload() {
    Object.entries(animalAssetBySpecies).forEach(([species, asset]) => {
      this.load.image(`animal:${species}`, `/assets/animals/${asset}.png`);
    });
    eggAssetKeys.forEach((asset) => {
      this.load.image(`egg:${asset}`, `/assets/eggs/${asset}.png`);
    });
  }

  create() {
    this.drawWorld();
    this.drawHud();
  }

  update(_: number, delta: number) {
    for (const animal of this.animals.values()) {
      const distance = Phaser.Math.Distance.Between(
        animal.body.x,
        animal.body.y,
        animal.targetX,
        animal.targetY,
      );
      if (distance < 8) {
        const target = this.nextAnimalTarget(animal.behavior);
        animal.targetX = target.targetX;
        animal.targetY = target.targetY;
      }
      const angle = Phaser.Math.Angle.Between(animal.body.x, animal.body.y, animal.targetX, animal.targetY);
      const step = (animal.speed * delta) / 1000;
      animal.body.x = Phaser.Math.Clamp(animal.body.x + Math.cos(angle) * step, 180, 1700);
      animal.body.y = Phaser.Math.Clamp(animal.body.y + Math.sin(angle) * step, 410, 940);
      animal.label.setPosition(animal.body.x, animal.body.y - 52);
    }

    for (const egg of this.eggs.values()) {
      if (!egg.hatchAt) {
        continue;
      }
      const seconds = Math.max(0, Math.ceil((egg.hatchAt - Date.now()) / 1000));
      egg.countdown.setText(`${seconds}s`);
    }
  }

  handleGameEvent(event: GameEvent) {
    if (event.type === "STATE_SYNC") {
      this.applySnapshot(event.payload as unknown as LiveSnapshot);
      return;
    }

    if (event.type === "GIFT_RECEIVED") {
      const payload = event.payload as {
        user: UserPayload;
        gift: { display_name: string; quantity: number; visual_event: string; impact: string };
      };
      this.showGift(payload.user.display_name, payload.gift.display_name, payload.gift.quantity);
      this.runGiftEffect(payload.gift.visual_event);
    }

    if (event.type === "SPECIAL_EVENT") {
      const payload = event.payload as { kind: string; user?: UserPayload; animal?: AnimalPayload };
      this.runGiftEffect(payload.kind, payload.user?.display_name);
    }

    if (event.type === "EGG_CREATED" || event.type === "EGG_UPDATED") {
      const payload = event.payload as { user?: UserPayload; egg: EggPayload };
      this.upsertEgg(payload.egg, payload.user?.display_name);
    }

    if (event.type === "EGG_HATCHING") {
      const payload = event.payload as { egg: EggPayload };
      this.crackEgg(payload.egg.id);
    }

    if (event.type === "EGG_HATCHED") {
      const payload = event.payload as { egg: EggPayload };
      this.removeEgg(payload.egg.id);
    }

    if (event.type === "ANIMAL_CREATED" || event.type === "ANIMAL_UPDATED") {
      const payload = event.payload as { user?: UserPayload; animal: AnimalPayload };
      this.upsertAnimal(payload.animal, payload.user?.display_name);
    }

    if (event.type === "ANIMAL_REMOVED") {
      const payload = event.payload as { animal: AnimalPayload };
      this.removeAnimal(payload.animal.id);
    }

    if (event.type === "RANKING_UPDATED") {
      const payload = event.payload as { ranking: RankingPayload };
      this.updateRanking(payload.ranking);
    }
  }

  private applySnapshot(snapshot: LiveSnapshot) {
    for (const view of this.eggs.values()) {
      view.body.destroy();
    }
    for (const view of this.animals.values()) {
      view.body.destroy();
      view.label.destroy();
    }
    this.eggs.clear();
    this.eggSlots.clear();
    this.animals.clear();
    snapshot.eggs.forEach((egg) => this.upsertEgg(egg));
    snapshot.animals.forEach((animal) => this.upsertAnimal(animal));
    this.updateRanking(snapshot.ranking);
  }

  private drawWorld() {
    this.add.rectangle(960, 220, 1920, 440, 0x99d1f0);
    this.add.circle(1700, 130, 64, 0xffe39a);
    this.drawCloud(280, 130);
    this.drawCloud(980, 92);
    this.drawCloud(1460, 170);

    this.add.ellipse(360, 420, 1120, 300, 0x8abb58);
    this.add.ellipse(1300, 420, 1180, 330, 0x82b856);
    this.add.ellipse(960, 470, 1500, 250, 0x6e9f4f, 0.62);
    this.add.rectangle(960, 610, 1920, 600, 0x9dca6d);
    this.add.rectangle(960, 920, 1920, 320, 0x5f9d47);

    for (let y = 805; y < 1020; y += 44) {
      this.add.rectangle(960, y, 1920, 10, 0x6fa54b, 0.35);
    }

    this.add.ellipse(1530, 780, 520, 198, 0x92784d, 0.5);
    for (let x = 1290; x <= 1770; x += 58) {
      this.add.circle(x, 716 + Math.sin(x) * 18, 34, 0xb0a37c);
    }
    this.add.ellipse(1530, 780, 500, 190, 0x4fa7bf);
    this.add.ellipse(1530, 760, 430, 130, 0x71c7dc, 0.78);
    for (let x = 80; x < 1840; x += 120) {
      this.add.rectangle(x, 340, 18, 160, 0x8a5a2b);
      this.add.rectangle(x + 48, 300, 18, 160, 0x8a5a2b);
    }
    this.add.rectangle(960, 330, 1840, 22, 0xb57b3b);
    this.add.rectangle(960, 390, 1840, 22, 0xb57b3b);
    this.add.rectangle(438, 560, 520, 310, 0x9a622e, 0.18);
    this.add.rectangle(420, 540, 430, 270, 0xc28a45);
    this.add.rectangle(420, 540, 382, 228, 0xae7438);
    for (let x = 245; x <= 590; x += 44) {
      this.add.rectangle(x, 540, 8, 222, 0x8a552b, 0.28);
    }
    this.add.triangle(420, 380, 0, -80, -252, 76, 252, 76, 0x55723a);
    this.add.triangle(420, 398, 0, -78, -224, 56, 224, 56, 0x6a442b);
    this.add.rectangle(420, 640, 136, 116, 0x2c2118);
    this.add.rectangle(420, 696, 170, 26, 0xc99a53);
    this.add.circle(535, 525, 35, 0xf7d986);
    this.add.rectangle(420, 462, 468, 18, 0xe3b46a);
    this.add.rectangle(254, 590, 86, 120, 0x4c3727, 0.34);
    this.add.rectangle(585, 590, 86, 120, 0x4c3727, 0.34);

    this.add.rectangle(930, 760, 610, 230, 0xd79b5a, 0.14);
    this.add.ellipse(930, 855, 660, 135, 0x8a5a2b, 0.14);
    this.add.text(710, 610, "NINHOS DE INCUBACAO", {
      fontFamily: "Arial",
      fontSize: "26px",
      color: "#fff7d6",
      stroke: "#3d4a28",
      strokeThickness: 5,
    });
    for (let x = 665; x <= 1195; x += 106) {
      this.add.ellipse(x, 815, 104, 34, 0x75502f, 0.28);
      this.add.ellipse(x, 805, 82, 24, 0xf1d18a, 0.45);
    }

    this.drawTree(1320, 430);
    this.drawTree(1580, 430);
    this.drawTree(1760, 500);
    this.drawTree(180, 520);
    this.drawFlowers();
  }

  private drawHud() {
    this.drawChickenMark(88, 112);
    this.add.text(140, 88, "GALINHEIRO DA LIVE", {
      fontFamily: "Arial",
      fontSize: "54px",
      color: "#173c22",
      fontStyle: "bold",
    }).setDepth(50);
    this.add.text(144, 154, "Acompanhe em tempo real a vida no galinheiro!", {
      fontFamily: "Arial",
      fontSize: "24px",
      color: "#173c22",
    }).setDepth(50);

    this.drawWoodSign(165, 770);
    this.rankingText = this.add.text(205, 810, "TOP APOIADORES", {
      fontFamily: "Arial",
      fontSize: "24px",
      color: "#ffe08a",
      lineSpacing: 16,
      stroke: "#4a2f19",
      strokeThickness: 3,
    }).setDepth(60);

    this.drawStatusCards();
  }

  private drawWoodSign(x: number, y: number) {
    this.add.rectangle(x - 55, y - 38, 28, 165, 0x6d421f).setDepth(45);
    this.add.rectangle(x + 310, y - 38, 28, 165, 0x6d421f).setDepth(45);
    const board = this.add.rectangle(x + 128, y, 438, 168, 0x7c4d25, 0.92).setDepth(46);
    board.setStrokeStyle(4, 0x5c351a);
    for (let i = 0; i < 4; i += 1) {
      this.add.rectangle(x + 128, y - 62 + i * 42, 410, 3, 0x9d6a36, 0.55).setDepth(47);
    }
  }

  private drawChickenMark(x: number, y: number) {
    const mark = this.add.container(x, y).setDepth(50);
    mark.add(this.add.ellipse(0, 10, 42, 54, 0x12391f));
    mark.add(this.add.circle(22, -16, 18, 0x12391f));
    mark.add(this.add.triangle(42, -12, -2, -10, 24, 0, -2, 10, 0xd4993a));
    mark.add(this.add.circle(27, -22, 3, 0xf6f0d8));
    mark.add(this.add.rectangle(-8, 42, 5, 24, 0x12391f));
    mark.add(this.add.rectangle(10, 42, 5, 24, 0x12391f));
    mark.add(this.add.triangle(-30, -4, 10, -24, -34, 0, 10, 24, 0x12391f));
  }

  private drawStatusCards() {
    const left = this.add.rectangle(880, 945, 470, 145, 0x234f2e, 0.94).setDepth(55);
    left.setStrokeStyle(3, 0x69935f);
    this.add.circle(672, 924, 30, 0xd6bd75).setDepth(56);
    this.add.ellipse(672, 924, 25, 34, 0xffe1a3).setDepth(57);
    this.add.text(728, 895, "GALINHAS", {
      fontFamily: "Arial",
      fontSize: "22px",
      color: "#f4ecd6",
      fontStyle: "bold",
    }).setDepth(57);
    this.chickenCountText = this.add.text(728, 932, "0", {
      fontFamily: "Arial",
      fontSize: "44px",
      color: "#ffffff",
      fontStyle: "bold",
    }).setDepth(57);
    this.add.text(728, 990, "Ativas no galinheiro", {
      fontFamily: "Arial",
      fontSize: "19px",
      color: "#f4ecd6",
    }).setDepth(57);

    const right = this.add.rectangle(1365, 945, 470, 145, 0x234f2e, 0.94).setDepth(55);
    right.setStrokeStyle(3, 0x69935f);
    this.add.circle(1158, 924, 34, 0x614f33).setDepth(56);
    this.add.circle(1148, 916, 14, 0xe94848).setDepth(57);
    this.add.circle(1168, 916, 14, 0xe94848).setDepth(57);
    this.add.triangle(1158, 940, -34, -10, 34, -10, 0, 30, 0xe94848).setDepth(57);
    this.add.text(1218, 895, "SAUDE DO PLANTEL", {
      fontFamily: "Arial",
      fontSize: "22px",
      color: "#f4ecd6",
      fontStyle: "bold",
    }).setDepth(57);
    this.add.text(1218, 932, "100%", {
      fontFamily: "Arial",
      fontSize: "44px",
      color: "#ffffff",
      fontStyle: "bold",
    }).setDepth(57);
    this.add.rectangle(1390, 1010, 400, 9, 0x4fc34e).setDepth(57);
  }

  private drawTree(x: number, y: number) {
    this.add.rectangle(x, y + 85, 34, 170, 0x7b4a24);
    this.add.circle(x, y, 86, 0x2d6b3b);
    this.add.circle(x - 55, y + 30, 70, 0x3f8d45);
    this.add.circle(x + 52, y + 30, 70, 0x357d3f);
  }

  private drawCloud(x: number, y: number) {
    this.add.circle(x, y, 36, 0xffffff, 0.88);
    this.add.circle(x + 38, y - 12, 48, 0xffffff, 0.9);
    this.add.circle(x + 82, y, 34, 0xffffff, 0.86);
    this.add.ellipse(x + 42, y + 22, 132, 34, 0xffffff, 0.82);
  }

  private drawFlowers() {
    for (let i = 0; i < 44; i += 1) {
      const x = Phaser.Math.Between(40, 1850);
      const y = Phaser.Math.Between(600, 990);
      const color = Phaser.Math.RND.pick([0xf4cf63, 0xffffff, 0xe683b2, 0xc45fd4]);
      this.add.circle(x, y, 4, color, 0.8);
      this.add.circle(x + 5, y + 3, 3, color, 0.7);
      this.add.circle(x - 4, y + 3, 3, color, 0.7);
    }
  }

  private showGift(userName: string, giftName: string, quantity: number) {
    const text = this.add
      .text(960, 130, `${userName.toUpperCase()} ENVIOU ${giftName.toUpperCase()} x${quantity}`, {
        fontFamily: "Arial",
        fontSize: "46px",
        color: "#fff7d6",
        backgroundColor: "#2f6b44",
        padding: { x: 28, y: 14 },
      })
      .setOrigin(0.5);
    this.tweens.add({ targets: text, y: 160, alpha: 0, delay: 1900, duration: 700, onComplete: () => text.destroy() });
  }

  private upsertEgg(egg: EggPayload, ownerName?: string) {
    if (this.eggs.has(egg.id)) {
      return;
    }
    const position = this.eggDisplayPosition(egg.id);
    const color = rarityColors[egg.rarity] ?? 0xfff1c7;
    const body = this.add.container(position.x, position.y).setDepth(30);
    const scale = egg.coin_value >= 5000 ? 0.92 : egg.coin_value >= 500 ? 0.78 : 0.68;
    const nest = this.add.ellipse(0, 0, 110 * scale, 32 * scale, 0x684221, 0.38);
    const straw = this.add.ellipse(0, -8 * scale, 82 * scale, 22 * scale, 0xf1d18a, 0.48);
    const glow = this.add.ellipse(0, -48 * scale, 100 * scale, 126 * scale, color, egg.rarity === "SUPREME" ? 0.38 : 0.14);
    const shell = this.textures.exists(`egg:${egg.egg_type}`)
      ? this.add.image(0, -52 * scale, `egg:${egg.egg_type}`).setDisplaySize(112 * scale, 128 * scale)
      : this.add.ellipse(0, -52 * scale, 76 * scale, 104 * scale, color);
    const highlight = this.add.ellipse(-16 * scale, -78 * scale, 18 * scale, 30 * scale, 0xffffff, 0.32);
    const coin = this.add.circle(0, -42 * scale, egg.coin_value >= 1000 ? 22 * scale : 18 * scale, 0xffd25a);
    const coinText = this.add.text(0, -42 * scale, String(egg.coin_value), {
      fontFamily: "Arial",
      fontSize: egg.coin_value >= 1000 ? "13px" : "16px",
      color: "#4b3210",
      fontStyle: "bold",
    }).setOrigin(0.5);
    body.add([nest, straw, glow, shell, highlight, coin, coinText]);
    const label = this.add.text(0, -128 * scale, ownerName ? `Ovo de ${ownerName}` : `${egg.rarity}`, {
      fontFamily: "Arial",
      fontSize: "16px",
      color: "#24351f",
      backgroundColor: "#fff7d6",
      padding: { x: 7, y: 4 },
    }).setOrigin(0.5);
    const countdown = this.add.text(0, 20 * scale, "", {
      fontFamily: "Arial",
      fontSize: "18px",
      color: "#ffffff",
      stroke: "#233527",
      strokeThickness: 4,
    }).setOrigin(0.5);
    body.add([label, countdown]);
    this.eggs.set(egg.id, { body, shell, label, countdown, hatchAt: egg.hatch_at ? new Date(egg.hatch_at).getTime() : null });
    this.tweens.add({ targets: body, angle: { from: -4, to: 4 }, yoyo: true, repeat: -1, duration: 280 });
    this.tweens.add({ targets: glow, alpha: { from: glow.alpha, to: glow.alpha + 0.18 }, yoyo: true, repeat: -1, duration: 900 });
  }

  private eggDisplayPosition(eggId: string) {
    if (!this.eggSlots.has(eggId)) {
      this.eggSlots.set(eggId, this.eggSlots.size);
    }
    const index = this.eggSlots.get(eggId) ?? 0;
    const columns = 8;
    const col = index % columns;
    const row = Math.floor(index / columns) % 3;
    return {
      x: 620 + col * 86,
      y: 792 + row * 46,
    };
  }

  private crackEgg(eggId: string) {
    const egg = this.eggs.get(eggId);
    if (!egg) {
      return;
    }
    if (!egg.cracks) {
      const cracks = this.add.graphics();
      cracks.lineStyle(5, 0x4a2a1f, 0.78);
      cracks.beginPath();
      cracks.moveTo(-6, -48);
      cracks.lineTo(8, -26);
      cracks.lineTo(-4, -10);
      cracks.lineTo(14, 10);
      cracks.lineTo(2, 34);
      cracks.strokePath();
      egg.body.add(cracks);
      egg.cracks = cracks;
    }
    this.tweens.add({ targets: egg.shell, scaleX: 1.22, scaleY: 0.78, yoyo: true, repeat: 5, duration: 120 });
  }

  private removeEgg(eggId: string) {
    const egg = this.eggs.get(eggId);
    if (!egg) {
      return;
    }
    this.time.delayedCall(850, () => {
      this.tweens.add({
      targets: [egg.body, egg.label, egg.countdown],
      alpha: 0,
      scale: 1.18,
      duration: 420,
      onComplete: () => {
        egg.body.destroy();
        this.eggs.delete(eggId);
      },
      });
    });
  }

  private upsertAnimal(animal: AnimalPayload, ownerName?: string) {
    if (this.animals.has(animal.id)) {
      return;
    }
    const color = rarityColors[animal.rarity] ?? 0xffd65a;
    const body = this.add.container(animal.x, animal.y).setDepth(28);
    if (this.textures.exists(`animal:${animal.species}`)) {
      const sprite = this.add.image(0, 0, `animal:${animal.species}`);
      const size = animal.rarity === "SUPREME" ? 150 : animal.coin_value >= 5000 ? 120 : animal.coin_value >= 500 ? 92 : 72;
      sprite.setDisplaySize(size, size);
      body.add(sprite);
    } else {
      body.add(this.add.circle(0, 0, animal.rarity === "SUPREME" ? 40 : animal.rarity === "LEGENDARY" ? 34 : 26, color));
      body.add(this.add.circle(14, -10, 12, color));
      body.add(this.add.circle(18, -14, 3, 0x1d1b16));
      body.add(this.add.triangle(42, -8, -10, -8, 12, 0, -10, 8, 0xe28d31));
    }
    if (animal.rarity === "LEGENDARY") {
      body.add(this.add.star(0, 0, 6, 38, 52, 0xfff2a8, 0.35));
    }
    const label = this.add.text(animal.x, animal.y - 56, `${(ownerName ?? animal.name).toUpperCase()}  NV.${animal.level}`, {
      fontFamily: "Arial",
      fontSize: "15px",
      color: "#1b2b18",
      backgroundColor: "#fff7d6",
      padding: { x: 7, y: 3 },
    }).setOrigin(0.5).setDepth(29);
    const target = this.nextAnimalTarget(animal.behavior);
    this.animals.set(animal.id, {
      body,
      label,
      behavior: animal.behavior,
      targetX: target.targetX,
      targetY: target.targetY,
      speed: this.speedForBehavior(animal.behavior),
    });
  }

  private nextAnimalTarget(behavior: string) {
    if (["water_seeker", "water_lurker"].includes(behavior)) {
      return { targetX: Phaser.Math.Between(1320, 1720), targetY: Phaser.Math.Between(700, 870) };
    }
    if (behavior === "perch") {
      return { targetX: Phaser.Math.RND.pick([180, 1320, 1580, 1760]), targetY: Phaser.Math.Between(390, 560) };
    }
    if (["flyer", "dragon_flight", "legendary_dragon"].includes(behavior)) {
      return { targetX: Phaser.Math.Between(520, 1660), targetY: Phaser.Math.Between(300, 680) };
    }
    return { targetX: Phaser.Math.Between(300, 1280), targetY: Phaser.Math.Between(560, 890) };
  }

  private speedForBehavior(behavior: string) {
    if (behavior === "quick_steps") {
      return Phaser.Math.Between(48, 72);
    }
    if (["slow_showoff", "water_lurker", "heavy_steps"].includes(behavior)) {
      return Phaser.Math.Between(16, 28);
    }
    if (["flyer", "dragon_flight", "legendary_dragon"].includes(behavior)) {
      return Phaser.Math.Between(42, 72);
    }
    return Phaser.Math.Between(24, 46);
  }

  private removeAnimal(animalId: string) {
    const animal = this.animals.get(animalId);
    if (!animal) {
      return;
    }
    animal.body.destroy();
    animal.label.destroy();
    this.animals.delete(animalId);
  }

  private runGiftEffect(kind: string, userName?: string) {
    if (kind === "DINO_STOMP") {
      this.cameras.main.shake(450, 0.012);
      for (let i = 0; i < 8; i += 1) {
        this.add.ellipse(640 + i * 90, 760 + (i % 2) * 45, 70, 34, 0x5a3b24, 0.55);
      }
      this.flash(0xc0803d, 0.25);
      return;
    }
    if (kind === "GALAXY_SKY" || kind === "LEGENDARY_EGG" || kind === "LEGENDARY_BIRTH") {
      this.flash(0x1c1238, 0.72, 1200);
      for (let i = 0; i < (kind === "LEGENDARY_EGG" ? 130 : 90); i += 1) {
        const star = this.add.circle(Phaser.Math.Between(120, 1800), Phaser.Math.Between(80, 920), Phaser.Math.Between(2, 6), 0xfff4a8);
        this.tweens.add({ targets: star, alpha: 0, y: star.y + Phaser.Math.Between(40, 120), duration: Phaser.Math.Between(1200, 2200), onComplete: () => star.destroy() });
      }
      if (kind === "LEGENDARY_EGG" && userName) {
        const banner = this.add.text(960, 250, `OVO LENDARIO\nEnviado por ${userName.toUpperCase()}`, {
          fontFamily: "Arial",
          fontSize: "54px",
          color: "#fff0a6",
          align: "center",
          stroke: "#3a1510",
          strokeThickness: 8,
        }).setOrigin(0.5).setDepth(90);
        this.tweens.add({ targets: banner, alpha: 0, y: 215, delay: 2600, duration: 700, onComplete: () => banner.destroy() });
      }
      if (kind === "LEGENDARY_BIRTH" && userName) {
        const banner = this.add.text(960, 250, `${userName.toUpperCase()} DESPERTOU UM DRAGAO LENDARIO!`, {
          fontFamily: "Arial",
          fontSize: "46px",
          color: "#fff0a6",
          align: "center",
          stroke: "#3a1510",
          strokeThickness: 8,
        }).setOrigin(0.5).setDepth(90);
        this.tweens.add({ targets: banner, alpha: 0, y: 215, delay: 3200, duration: 700, onComplete: () => banner.destroy() });
      }
      if (userName) {
        this.showGift(userName, "GALAXY", 1);
      }
      return;
    }
    this.spawnRoseParticles();
  }

  private flash(color: number, alpha: number, duration = 450) {
    const overlay = this.add.rectangle(960, 540, 1920, 1080, color, alpha);
    this.tweens.add({ targets: overlay, alpha: 0, duration, onComplete: () => overlay.destroy() });
  }

  private spawnRoseParticles() {
    for (let index = 0; index < 24; index += 1) {
      const petal = this.add.circle(Phaser.Math.Between(760, 1160), Phaser.Math.Between(180, 380), Phaser.Math.Between(5, 10), 0xf56b8a);
      this.tweens.add({ targets: petal, x: petal.x + Phaser.Math.Between(-120, 120), y: petal.y + Phaser.Math.Between(140, 300), alpha: 0, duration: Phaser.Math.Between(900, 1600), onComplete: () => petal.destroy() });
    }
  }

  private updateRanking(ranking: RankingPayload) {
    const lines = ranking.top_gifts.slice(0, 5).map((item, index) => `${index + 1}. ${item.display_name} - ${item.value}`);
    this.rankingText?.setText(["TOP APOIADORES", ...lines].join("\n\n"));
    this.chickenCountText?.setText(String(this.animals.size));
  }
}
