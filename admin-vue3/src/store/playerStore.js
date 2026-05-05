import { reactive } from "vue";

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
    return;
  }

  if (keepCurrent && playerState.current) {
    const index = findTrackIndex(playerState.current, safeList);
    if (index >= 0) {
      playerState.currentIndex = index;
      return;
    }
  }

  playerState.currentIndex = 0;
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
}

export function queueNextTrack(track) {
  if (!track || !track.yinleshipin) return false;

  if (!playerState.current?.yinleshipin) {
    playerState.playlist = [track];
    playerState.current = track;
    playerState.currentIndex = findTrackIndex(track, playerState.playlist);
    playerState.playing = false;
    resetProgressState();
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
    return true;
  }

  nextPlaylist = nextPlaylist.filter((item) => findTrackIndex(track, [item]) < 0);
  const currentIndex = Math.max(0, findTrackIndex(current, nextPlaylist));
  nextPlaylist.splice(currentIndex + 1, 0, track);

  playerState.playlist = dedupeList(nextPlaylist);
  playerState.currentIndex = findTrackIndex(current, playerState.playlist);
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
    return;
  }

  playerState.playlist = nextPlaylist;

  if (safeIndex === playerState.currentIndex) {
    const nextIndex = Math.min(safeIndex, nextPlaylist.length - 1);
    playerState.current = nextPlaylist[nextIndex];
    playerState.currentIndex = nextIndex;
    resetProgressState();
    return;
  }

  if (safeIndex < playerState.currentIndex) {
    playerState.currentIndex -= 1;
  }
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

