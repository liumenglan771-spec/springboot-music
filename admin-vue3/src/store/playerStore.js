import { reactive } from "vue";

import storage from "@/utils/storage";

const PLAYER_STORAGE_PREFIX = "music-player-state";
const GUEST_PLAYER_KEY = `${PLAYER_STORAGE_PREFIX}:guest`;
const VALID_PLAY_MODES = ["loop", "single", "shuffle"];

export const playerState = reactive({
  current: null,
  playlist: [],
  currentIndex: -1,
  playing: false,
  playMode: "loop",
  currentTime: 0,
  duration: 0,
  progress: 0,
});

let activeStorageKey = resolvePlayerStorageKey();

function normalizeList(list) {
  if (!Array.isArray(list)) return [];
  return list.filter((item) => item && item.yinleshipin);
}

function dedupeList(list) {
  const used = new Set();
  return normalizeList(list).filter((item) => {
    const key = item.id != null ? `id-${item.id}` : `src-${item.yinleshipin}`;
    if (used.has(key)) return false;
    used.add(key);
    return true;
  });
}

export function buildPlaybackQueue(track, sources = []) {
  if (!track || !track.yinleshipin) return [];

  const queue = [];
  const used = new Set();

  const add = (item) => {
    if (!item || !item.yinleshipin) return;
    const key = item.id != null ? `id-${item.id}` : `src-${item.yinleshipin}`;
    if (used.has(key)) return;
    used.add(key);
    queue.push(item);
  };

  add(track);
  if (Array.isArray(sources)) {
    sources.forEach(add);
  } else if (sources && typeof sources[Symbol.iterator] === "function") {
    for (const item of sources) {
      add(item);
    }
  }

  return queue;
}

function findTrackIndex(track, list) {
  if (!track || !Array.isArray(list)) return -1;
  if (track.id != null) {
    return list.findIndex((item) => item && item.id != null && String(item.id) === String(track.id));
  }
  return list.findIndex((item) => item && item.yinleshipin === track.yinleshipin);
}

function resetProgressState() {
  playerState.currentTime = 0;
  playerState.duration = 0;
  playerState.progress = 0;
}

function resolvePlayerStorageKey() {
  const token = storage.get("Token");
  const sessionTable = storage.get("sessionTable");
  if (!token || !sessionTable) {
    return GUEST_PLAYER_KEY;
  }

  const identity = storage.get("userid") || storage.get("adminName");
  if (!identity) {
    return GUEST_PLAYER_KEY;
  }

  return `${PLAYER_STORAGE_PREFIX}:${sessionTable}:${encodeURIComponent(String(identity))}`;
}

function resolveFallbackPlayerStorageKey() {
  const token = storage.get("Token");
  const sessionTable = storage.get("sessionTable");
  const userId = storage.get("userid");
  const adminName = storage.get("adminName");
  if (!token || !sessionTable || !userId || !adminName || String(userId) === String(adminName)) {
    return "";
  }

  return `${PLAYER_STORAGE_PREFIX}:${sessionTable}:${encodeURIComponent(String(adminName))}`;
}

function normalizeIndex(index, list) {
  const safeIndex = Number(index);
  if (!Number.isInteger(safeIndex) || safeIndex < 0 || safeIndex >= list.length) {
    return list.length ? 0 : -1;
  }
  return safeIndex;
}

function normalizePlayMode(value) {
  return VALID_PLAY_MODES.includes(value) ? value : "loop";
}

function buildPlayerSnapshot() {
  const playlist = dedupeList(playerState.playlist);
  let current = playerState.current?.yinleshipin ? playerState.current : null;
  let currentIndex = current ? findTrackIndex(current, playlist) : normalizeIndex(playerState.currentIndex, playlist);

  if (!current && currentIndex >= 0) {
    current = playlist[currentIndex] || null;
  }

  if (current && currentIndex < 0) {
    playlist.unshift(current);
    currentIndex = 0;
  }

  return {
    current,
    currentIndex: current ? currentIndex : normalizeIndex(currentIndex, playlist),
    playMode: normalizePlayMode(playerState.playMode),
    playlist,
  };
}

function persistPlayerState() {
  activeStorageKey = resolvePlayerStorageKey();
  try {
    storage.set(activeStorageKey, buildPlayerSnapshot());
  } catch (error) {
    console.warn("Failed to persist player state.", error);
  }
}

function readPlayerSnapshot(key) {
  try {
    return storage.getObj(key);
  } catch (error) {
    console.warn("Failed to read player state.", error);
    return null;
  }
}

function applyPlayerSnapshot(snapshot) {
  const playlist = dedupeList(snapshot?.playlist || []);
  let current = snapshot?.current?.yinleshipin ? snapshot.current : null;

  if (current && findTrackIndex(current, playlist) < 0) {
    playlist.unshift(current);
  }

  let currentIndex = current ? findTrackIndex(current, playlist) : normalizeIndex(snapshot?.currentIndex, playlist);
  if (!current && currentIndex >= 0) {
    current = playlist[currentIndex] || null;
  }
  currentIndex = current ? findTrackIndex(current, playlist) : normalizeIndex(currentIndex, playlist);

  playerState.playlist = playlist;
  playerState.current = current;
  playerState.currentIndex = current ? currentIndex : (playlist.length ? normalizeIndex(currentIndex, playlist) : -1);
  playerState.playing = false;
  playerState.playMode = normalizePlayMode(snapshot?.playMode);
  resetProgressState();
}

export function restorePlayerForCurrentSession(options = {}) {
  const nextStorageKey = resolvePlayerStorageKey();
  if (!options.force && nextStorageKey === activeStorageKey) {
    return;
  }

  activeStorageKey = nextStorageKey;
  if (options.clearGuest && activeStorageKey === GUEST_PLAYER_KEY) {
    applyPlayerSnapshot(null);
    return;
  }

  let snapshot = readPlayerSnapshot(activeStorageKey);
  const fallbackStorageKey = resolveFallbackPlayerStorageKey();
  if (!snapshot && fallbackStorageKey && fallbackStorageKey !== activeStorageKey) {
    snapshot = readPlayerSnapshot(fallbackStorageKey);
    if (snapshot) {
      storage.set(activeStorageKey, snapshot);
    }
  }
  applyPlayerSnapshot(snapshot);
}

export function setPlaylist(list = [], options = {}) {
  const keepCurrent = options.keepCurrent !== false;
  const safeList = dedupeList(list);

  playerState.playlist = safeList;
  if (!safeList.length) {
    if (!keepCurrent) {
      playerState.current = null;
      playerState.currentIndex = -1;
      playerState.playing = false;
      resetProgressState();
    }
    persistPlayerState();
    return;
  }

  if (keepCurrent && playerState.current) {
    const index = findTrackIndex(playerState.current, safeList);
    if (index >= 0) {
      playerState.currentIndex = index;
      persistPlayerState();
      return;
    }
  }

  playerState.currentIndex = 0;
  persistPlayerState();
}

export function syncCurrentTrack(track, list, options = {}) {
  if (!track || !track.yinleshipin) return;

  const sameTrack = findTrackIndex(track, [playerState.current]) >= 0;
  const autoplay = typeof options.autoplay === "boolean" ? options.autoplay : playerState.playing;
  let nextPlaylist = Array.isArray(list) ? dedupeList(list) : playerState.playlist.slice();

  if (!nextPlaylist.length) {
    nextPlaylist = [track];
  } else if (findTrackIndex(track, nextPlaylist) < 0) {
    nextPlaylist = [track, ...nextPlaylist];
  }

  nextPlaylist = dedupeList(nextPlaylist);
  playerState.playlist = nextPlaylist;
  playerState.currentIndex = findTrackIndex(track, nextPlaylist);
  playerState.current = sameTrack && playerState.current
    ? { ...playerState.current, ...track }
    : track;

  if (!sameTrack) {
    resetProgressState();
  }

  playerState.playing = autoplay;
  persistPlayerState();
}

export function playTrack(track, list) {
  if (Array.isArray(list)) {
    setPlaylist(list, { keepCurrent: false });
  }

  if (!track || !track.yinleshipin) return;

  const nextPlaylist = playerState.playlist.slice();
  let index = findTrackIndex(track, nextPlaylist);
  if (index < 0) {
    nextPlaylist.push(track);
    playerState.playlist = nextPlaylist;
    index = nextPlaylist.length - 1;
  }

  playerState.current = track;
  playerState.currentIndex = index;
  playerState.playing = true;
  resetProgressState();
  persistPlayerState();
}

export function queueNextTrack(track) {
  if (!track || !track.yinleshipin) return false;

  if (!playerState.current?.yinleshipin) {
    playerState.playlist = [track];
    playerState.current = track;
    playerState.currentIndex = findTrackIndex(track, playerState.playlist);
    playerState.playing = false;
    resetProgressState();
    persistPlayerState();
    return true;
  }

  const current = playerState.current;
  let nextPlaylist = dedupeList(playerState.playlist.length ? playerState.playlist : [current]);

  if (findTrackIndex(current, nextPlaylist) < 0) {
    nextPlaylist = [current, ...nextPlaylist];
  }

  if (findTrackIndex(track, [current]) >= 0) {
    playerState.playlist = nextPlaylist;
    playerState.currentIndex = findTrackIndex(current, nextPlaylist);
    persistPlayerState();
    return true;
  }

  nextPlaylist = nextPlaylist.filter((item) => findTrackIndex(track, [item]) < 0);
  const currentIndex = Math.max(0, findTrackIndex(current, nextPlaylist));
  nextPlaylist.splice(currentIndex + 1, 0, track);

  playerState.playlist = dedupeList(nextPlaylist);
  playerState.currentIndex = findTrackIndex(current, playerState.playlist);
  persistPlayerState();
  return true;
}

export function playByIndex(index) {
  if (!playerState.playlist.length) return;
  const safeIndex = Math.max(0, Math.min(index, playerState.playlist.length - 1));
  const track = playerState.playlist[safeIndex];
  if (!track) return;
  playerState.current = track;
  playerState.currentIndex = safeIndex;
  playerState.playing = true;
  resetProgressState();
  persistPlayerState();
}

export function removeTrackAt(index) {
  if (!playerState.playlist.length) return;
  const safeIndex = Number(index);
  if (!Number.isInteger(safeIndex) || safeIndex < 0 || safeIndex >= playerState.playlist.length) return;

  const nextPlaylist = playerState.playlist.slice();
  nextPlaylist.splice(safeIndex, 1);

  if (!nextPlaylist.length) {
    playerState.playlist = [];
    playerState.current = null;
    playerState.currentIndex = -1;
    playerState.playing = false;
    resetProgressState();
    persistPlayerState();
    return;
  }

  playerState.playlist = nextPlaylist;

  if (safeIndex === playerState.currentIndex) {
    const nextIndex = Math.min(safeIndex, nextPlaylist.length - 1);
    playerState.current = nextPlaylist[nextIndex];
    playerState.currentIndex = nextIndex;
    resetProgressState();
    persistPlayerState();
    return;
  }

  if (safeIndex < playerState.currentIndex) {
    playerState.currentIndex -= 1;
  }
  persistPlayerState();
}

export function playPrev() {
  if (!playerState.playlist.length) return;
  if (playerState.playMode === "shuffle") {
    playByIndex(getRandomIndex(playerState.currentIndex));
    return;
  }
  const index = playerState.currentIndex <= 0 ? playerState.playlist.length - 1 : playerState.currentIndex - 1;
  playByIndex(index);
}

export function playNext() {
  if (!playerState.playlist.length) return;
  if (playerState.playMode === "single") {
    playByIndex(playerState.currentIndex >= 0 ? playerState.currentIndex : 0);
    return;
  }
  if (playerState.playMode === "shuffle") {
    playByIndex(getRandomIndex(playerState.currentIndex));
    return;
  }
  const index = playerState.currentIndex >= playerState.playlist.length - 1 ? 0 : playerState.currentIndex + 1;
  playByIndex(index);
}

export function togglePlaying(value) {
  playerState.playing = typeof value === "boolean" ? value : !playerState.playing;
}

export function syncProgress(currentTime = 0, duration = 0) {
  const safeDuration = Number(duration) > 0 ? Number(duration) : 0;
  const safeCurrent = Number(currentTime) > 0 ? Number(currentTime) : 0;

  playerState.duration = safeDuration;
  playerState.currentTime = Math.min(safeCurrent, safeDuration || safeCurrent);
  playerState.progress = safeDuration > 0 ? Math.min(playerState.currentTime / safeDuration, 1) : 0;
}

export function seekProgress(progress = 0) {
  const safe = Math.max(0, Math.min(Number(progress) || 0, 1));
  playerState.progress = safe;
  playerState.currentTime = playerState.duration * safe;
}

export function cyclePlayMode() {
  const order = ["loop", "single", "shuffle"];
  const index = order.findIndex((item) => item === playerState.playMode);
  const next = index < 0 ? 0 : (index + 1) % order.length;
  playerState.playMode = order[next];
  persistPlayerState();
  return playerState.playMode;
}

export function playModeLabel() {
  if (playerState.playMode === "single") return "\u5355\u66f2";
  if (playerState.playMode === "shuffle") return "\u968f\u673a";
  return "\u5217\u8868";
}

function getRandomIndex(currentIndex) {
  if (playerState.playlist.length <= 1) return 0;
  let index = currentIndex;
  while (index === currentIndex) {
    index = Math.floor(Math.random() * playerState.playlist.length);
  }
  return index;
}

restorePlayerForCurrentSession({ force: true });
