<template>
  <section class="detail-shell" :class="{ 'focus-mode': wideMode }" v-if="song">
    <button v-if="wideMode" class="focus-exit" type="button" @click="toggleWideMode">
      {{ T.exitFocus }}
    </button>
    <div class="player-stage">
      <div ref="turntableRef" class="turntable-zone">
        <div class="deck-frame"></div>
        <div ref="pivotNodeRef" class="pivot-node">
          <span class="pivot-line horizontal" :style="horizontalLineStyle"></span>
        </div>
        <span class="pivot-line diagonal" :style="diagonalLineStyle"></span>
        <div class="tonearm" :class="{ on: isCurrentPlaying }">
          <span class="arm-body"></span>
          <span class="arm-head"></span>
        </div>
        <div ref="platterRef" class="platter" :class="{ spin: isCurrentPlaying }" :style="platterOutlineStyle">
          <svg class="platter-outline" viewBox="0 0 420 420" aria-hidden="true">
            <circle cx="210" cy="210" r="209" pathLength="360" />
          </svg>
          <span class="ring outer"></span>
          <span class="ring outer-mid"></span>
          <span class="ring mid"></span>
          <div class="label-disc">
            <img :src="asset(song.shipinfengmian)" alt="cover" />
          </div>
        </div>
      </div>

      <div class="content-zone">
        <div class="song-head">
          <div class="title-line">
            <h1>{{ song.yinlemingcheng }}</h1>
            <span class="badge">原创</span>
            <span class="badge subtle">{{ song.quyu || T.platformSource }}</span>
          </div>
          <p class="meta">
            <span>{{ T.album }}{{ song.categories || T.originalWork }}</span>
            <span>{{ T.singer }}{{ song.yonghuxingming || T.unknownSinger }}</span>
            <span>{{ T.source }}{{ T.platformSource }}</span>
          </p>

          <div class="tab-bar">
            <span class="tab-label">{{ T.tabLyric }}</span>
          </div>

          <div class="action-row">
            <button @click="toggleFavorite">{{ favorited ? T.unfavorite : T.favorite }}</button>
            <button @click="likeSong">{{ liked ? T.unlike : T.like }} {{ song.thumbsupnum || 0 }}</button>
            <button @click="openSongReportDialog">{{ T.reportSong }}</button>
          </div>
        </div>

        <div class="lyric-block">
          <div
            ref="lyricBoxRef"
            class="lyric-pane"
            @wheel.passive="markUserLyricScroll"
            @pointerdown.passive="markUserLyricScroll"
            @touchstart.passive="markUserLyricScroll"
          >
            <div v-if="lyrics.length" class="lyric-spacer" :style="{ height: `${lyricTopSpacer}px` }"></div>
            <p
              v-for="(line, index) in lyrics"
              :key="line.text + index"
              :data-lyric-index="index"
              :class="lyricLineClass(index)"
            >
              {{ line.text }}
            </p>
            <div v-if="lyrics.length" class="lyric-spacer" :style="{ height: `${lyricBottomSpacer}px` }"></div>
            <p v-if="!lyrics.length" class="empty-lyric">{{ T.emptyLyric }}</p>
          </div>
        </div>
      </div>
    </div>

    <div v-if="songReportVisible" class="report-dialog-mask" @click.self="closeSongReportDialog">
      <div class="report-dialog">
        <div class="report-dialog-head">
          <strong>{{ T.reportSong }}</strong>
          <button type="button" class="report-dialog-close" @click="closeSongReportDialog">×</button>
        </div>
        <textarea
          v-model.trim="songReportReason"
          class="report-dialog-textarea"
          :placeholder="T.reportSongPlaceholder"
        />
        <div class="report-dialog-actions">
          <button type="button" class="report-dialog-btn ghost" @click="closeSongReportDialog">{{ T.cancel }}</button>
          <button type="button" class="report-dialog-btn" :disabled="songReportSubmitting" @click="submitSongReport">
            {{ songReportSubmitting ? T.reporting : T.submitReport }}
          </button>
        </div>
      </div>
    </div>
  </section>
  <section v-else class="detail-empty">
    <div class="empty-panel">
      <strong>{{ detailLoading ? T.loadingSong : T.songMissing }}</strong>
      <p>{{ detailLoading ? T.loadingSongDesc : T.songMissingDesc }}</p>
      <button v-if="!detailLoading" type="button" @click="router.push('/discover')">{{ T.backDiscover }}</button>
    </div>
  </section>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage } from "element-plus";

import base from "@/utils/base";
import http from "@/utils/http";
import storage from "@/utils/storage";
import { isFrontGuestMode } from "@/utils/auth";
import { buildPlaybackQueue, playerState, setPlaylist, syncCurrentTrack } from "@/store/playerStore";

const T = {
  album: "专辑：",
  originalWork: "原创作品",
  singer: "歌手：",
  unknownSinger: "未知歌手",
  source: "来源：",
  platformSource: "原创音乐平台",
  favorite: "收藏",
  unfavorite: "取消收藏",
  like: "点赞",
  unlike: "取消点赞",
  reportSong: "举报作品",
  reportSongPlaceholder: "请输入举报原因...",
  submitReport: "提交举报",
  reporting: "提交中...",
  cancel: "取消",
  submitFailed: "提交失败",
  exitFocus: "退出专注",
  tabLyric: "歌词",
  emptyLyric: "暂无歌词",
  msgFavorited: "已收藏",
  msgUnfavorited: "已取消收藏",
  msgLiked: "操作成功",
  loadingSong: "正在加载歌曲...",
  loadingSongDesc: "正在获取歌曲详情。",
  songMissing: "未找到歌曲",
  songMissingDesc: "这首歌可能来自已过期的播放数据，请返回首页重新选择。",
  backDiscover: "返回首页",
};

const route = useRoute();
const router = useRouter();
const baseUrl = base.get().url;

const song = ref(null);
const detailLoading = ref(false);
const favorited = ref(false);
const liked = ref(false);
const songReportVisible = ref(false);
const songReportSubmitting = ref(false);
const songReportReason = ref("");
const turntableRef = ref(null);
const pivotNodeRef = ref(null);
const platterRef = ref(null);
const lyricBoxRef = ref(null);
const lyricSource = ref("");
const wideMode = ref(false);
const horizontalLineStyle = ref({ visibility: "hidden" });
const diagonalLineStyle = ref({ visibility: "hidden" });
const platterOutlineStyle = ref({});
const lastScrolledLyricIndex = ref(-1);
const lyricTopSpacer = ref(0);
const lyricBottomSpacer = ref(0);
const lyricAnchorOffset = ref(0);
const userScrollingUntil = ref(0);
const lyricAutoReturnTimer = ref(null);
const LYRIC_LINES_BEFORE_ACTIVE = 2;
const LYRIC_METADATA_KEYS = "(ti|ar|al|au|by|offset|length|re|ve|tool|kana|歌词|作词|作曲|编曲|演唱|歌手|专辑|标题|制作|制作人|制作团队|监制|混音|母带|和声|录音|企划|推广|出品|特别鸣谢|原唱|翻唱|composer|lyricist|artist|album)";
const LYRIC_METADATA_BRACKET_RE = new RegExp(`^\\[${LYRIC_METADATA_KEYS}:.*\\]$`, "i");
const LYRIC_METADATA_PREFIX_RE = new RegExp(`^${LYRIC_METADATA_KEYS}\\s*[:：]`, "i");

const songId = computed(() => Number(route.params.id || 0));

const lyrics = computed(() => parseLyric(lyricSource.value));

const isCurrentPlaying = computed(() => {
  if (!song.value) return false;
  return playerState.playing && Number(playerState.current?.id || 0) === Number(song.value.id || 0);
});

const activeLyricIndex = computed(() => {
  if (!isCurrentPlaying.value || !lyrics.value.length) return -1;
  const timedLines = lyrics.value.filter((item) => item.time >= 0);
  if (!timedLines.length) {
    if (playerState.duration <= 0) return 0;
    const progress = Math.max(0, Math.min(playerState.currentTime / playerState.duration, 1));
    return Math.min(lyrics.value.length - 1, Math.floor(progress * lyrics.value.length));
  }

  let index = 0;
  for (let i = 0; i < lyrics.value.length; i += 1) {
    const line = lyrics.value[i];
    if (line.time >= 0 && playerState.currentTime >= line.time) {
      index = i;
    }
  }
  return index;
});

function asset(value) {
  return `${baseUrl}${value || ""}`;
}

function isFrontUserSession() {
  const token = storage.get("Token");
  return !isFrontGuestMode() && !!token && storage.get("sessionTable") === "users";
}

function ensureLogin() {
  if (!isFrontUserSession()) {
    router.push({ path: "/login", query: { redirect: route.fullPath } });
    return false;
  }
  return true;
}

function toggleWideMode() {
  wideMode.value = !wideMode.value;
}

function hideDiagonalLine() {
  diagonalLineStyle.value = { visibility: "hidden" };
}

function hideTurntableLines() {
  horizontalLineStyle.value = { visibility: "hidden" };
  platterOutlineStyle.value = {
    "--platter-visible-arc": 360,
    "--platter-gap-arc": 0,
    "--platter-dash-offset": 0,
  };
  hideDiagonalLine();
}

function updateDiagonalLine() {
  const turntable = turntableRef.value;
  const pivotNode = pivotNodeRef.value;
  const platter = platterRef.value;

  if (!turntable || !pivotNode || !platter || window.innerWidth <= 760) {
    hideTurntableLines();
    return;
  }

  const pivotRect = {
    left: pivotNode.offsetLeft,
    top: pivotNode.offsetTop,
    width: pivotNode.offsetWidth,
    height: pivotNode.offsetHeight,
  };
  const platterRect = {
    left: platter.offsetLeft,
    top: platter.offsetTop,
    width: platter.offsetWidth,
    height: platter.offsetHeight,
  };
  const radius = Math.min(platterRect.width, platterRect.height) / 2;
  const center = {
    x: platterRect.left + platterRect.width / 2,
    y: platterRect.top + platterRect.height / 2,
  };
  const pivotTopAnchor = {
    x: pivotRect.left + pivotRect.width / 2,
    y: pivotRect.top,
  };
  const pivotLowerLeftAnchor = {
    x: pivotRect.left + pivotRect.width * 0.15,
    y: pivotRect.top + pivotRect.height * 0.85,
  };
  const horizontalStartX = pivotTopAnchor.x;
  const horizontalDeltaY = pivotTopAnchor.y - center.y;
  const horizontalCircleOffset = Math.sqrt(Math.max(0, radius * radius - horizontalDeltaY * horizontalDeltaY));
  const horizontalEndX = center.x - horizontalCircleOffset;
  const horizontalWidth = horizontalEndX - horizontalStartX + 5;
  const horizontalCirclePoint = {
    x: horizontalEndX,
    y: pivotTopAnchor.y,
  };

  horizontalLineStyle.value = Number.isFinite(horizontalWidth) && horizontalWidth > 0
    ? {
        left: `${pivotRect.width / 2}px`,
        top: "-1px",
        width: `${horizontalWidth}px`,
        visibility: "visible",
      }
    : { visibility: "hidden" };

  const start = pivotLowerLeftAnchor;
  const offsetX = start.x - center.x;
  const offsetY = start.y - center.y;
  const distanceSquared = offsetX * offsetX + offsetY * offsetY;
  const radiusSquared = radius * radius;

  if (distanceSquared <= radiusSquared) {
    hideDiagonalLine();
    return;
  }

  const base = radiusSquared / distanceSquared;
  const spread = radius * Math.sqrt(distanceSquared - radiusSquared) / distanceSquared;
  const tangentPoints = [-1, 1].map((side) => ({
    x: center.x + base * offsetX + side * spread * -offsetY,
    y: center.y + base * offsetY + side * spread * offsetX,
  }));
  const tangentPoint = tangentPoints.reduce((lowest, point) => (
    point.y > lowest.y ? point : lowest
  ));
  const cssCircleAngle = (point) => (
    (Math.atan2(point.x - center.x, center.y - point.y) * 180 / Math.PI + 360) % 360
  );
  const horizontalAngle = cssCircleAngle(horizontalCirclePoint);
  const diagonalAngle = cssCircleAngle(tangentPoint);
  const clockwiseGap = (diagonalAngle - horizontalAngle + 360) % 360;
  const gapStart = clockwiseGap <= 180 ? horizontalAngle : diagonalAngle;
  const gapArc = Math.max(0, Math.min(clockwiseGap <= 180 ? clockwiseGap : 360 - clockwiseGap, 110));
  const gapEnd = gapStart + gapArc;
  platterOutlineStyle.value = {
    "--platter-visible-arc": 360 - gapArc,
    "--platter-gap-arc": gapArc,
    "--platter-dash-offset": gapEnd - 360,
  };
  const deltaX = tangentPoint.x - start.x;
  const deltaY = tangentPoint.y - start.y;
  const length = Math.hypot(deltaX, deltaY);

  if (!Number.isFinite(length) || length <= 0) {
    hideDiagonalLine();
    return;
  }

  diagonalLineStyle.value = {
    left: `${start.x}px`,
    top: `${start.y}px`,
    height: `${length + 3}px`,
    transform: `rotate(${-Math.atan2(deltaX, deltaY) * 180 / Math.PI}deg)`,
    visibility: "visible",
  };
}

function getLyricLineElements() {
  if (!lyricBoxRef.value) return [];
  return Array.from(lyricBoxRef.value.querySelectorAll("[data-lyric-index]"));
}

function clampNumber(value, min, max) {
  return Math.max(min, Math.min(value, max));
}

function measureLyricViewport() {
  const container = lyricBoxRef.value;
  const lineEls = getLyricLineElements();

  if (!container || !lineEls.length) {
    lyricTopSpacer.value = 0;
    lyricBottomSpacer.value = 0;
    lyricAnchorOffset.value = 0;
    return;
  }

  const firstLine = lineEls[0];
  const lastLine = lineEls[lineEls.length - 1];
  const firstLineHeight = firstLine.offsetHeight || 32;
  const lastLineHeight = lastLine?.offsetHeight || firstLineHeight;
  const marginBottom = parseFloat(window.getComputedStyle(firstLine).marginBottom || "0") || 0;
  const fallbackRowStep = firstLineHeight + marginBottom;
  const measuredRowStep = lineEls.length > 1
    ? lineEls[1].offsetTop - firstLine.offsetTop
    : fallbackRowStep;
  const rowStep = Math.max(measuredRowStep, fallbackRowStep, firstLineHeight);

  if (activeLyricIndex.value < 0) {
    lyricAnchorOffset.value = 0;
    lyricTopSpacer.value = 0;
    lyricBottomSpacer.value = rowStep;
    return;
  }

  const preferredAnchor = Math.round(rowStep * LYRIC_LINES_BEFORE_ACTIVE + firstLineHeight / 2);
  const minAnchor = Math.round(firstLineHeight / 2 + 4);
  const maxAnchor = Math.max(minAnchor, Math.round(container.clientHeight * 0.42));
  const anchor = clampNumber(preferredAnchor, minAnchor, maxAnchor);

  lyricAnchorOffset.value = anchor;
  lyricTopSpacer.value = Math.max(Math.round(anchor - firstLineHeight / 2), 0);
  lyricBottomSpacer.value = Math.max(
    Math.round(container.clientHeight - anchor - lastLineHeight / 2),
    rowStep
  );
}

function lyricLineClass(index) {
  const activeIndex = activeLyricIndex.value;
  if (activeIndex < 0) {
    return { idle: true };
  }
  const distance = Math.abs(index - activeIndex);
  return {
    active: index === activeIndex,
    near: distance === 1,
    soft: distance === 2,
    far: distance >= 4,
  };
}

function getLyricAnchorDelta(index) {
  if (!lyricBoxRef.value || index < 0 || !lyricAnchorOffset.value) return null;
  const el = lyricBoxRef.value.querySelector(`[data-lyric-index="${index}"]`);
  if (!el) return null;
  const container = lyricBoxRef.value;
  const containerRect = container.getBoundingClientRect();
  const elRect = el.getBoundingClientRect();
  if (!containerRect.height || !elRect.height) return null;

  const currentCenter = elRect.top - containerRect.top + elRect.height / 2;
  return currentCenter - lyricAnchorOffset.value;
}

function isLyricAnchored(index) {
  const delta = getLyricAnchorDelta(index);
  return delta != null && Math.abs(delta) <= 12;
}

function scrollActiveLyric(index, behavior = "smooth") {
  if (!lyricBoxRef.value || index < 0) return false;
  const container = lyricBoxRef.value;
  if (!lyricAnchorOffset.value) {
    measureLyricViewport();
  }
  const delta = getLyricAnchorDelta(index);
  if (delta == null) return false;

  const targetTop = container.scrollTop + delta;
  const maxTop = Math.max(container.scrollHeight - container.clientHeight, 0);
  container.scrollTo({ top: clampNumber(targetTop, 0, maxTop), behavior });
  window.requestAnimationFrame(() => {
    const nextDelta = getLyricAnchorDelta(index);
    if (nextDelta == null || Math.abs(nextDelta) <= 4) return;
    const nextMaxTop = Math.max(container.scrollHeight - container.clientHeight, 0);
    container.scrollTo({
      top: clampNumber(container.scrollTop + nextDelta, 0, nextMaxTop),
      behavior: "auto",
    });
  });
  return true;
}

function isUserScrollingLyric() {
  return Date.now() < userScrollingUntil.value;
}

function markUserLyricScroll() {
  userScrollingUntil.value = Date.now() + 3000;
  if (lyricAutoReturnTimer.value) {
    window.clearTimeout(lyricAutoReturnTimer.value);
  }
  lyricAutoReturnTimer.value = window.setTimeout(() => {
    userScrollingUntil.value = 0;
    returnToCurrentLyric();
  }, 3000);
}

async function returnToCurrentLyric() {
  if (!lyricBoxRef.value || activeLyricIndex.value < 0) return;
  await nextTick();
  measureLyricViewport();
  await nextTick();
  if (scrollActiveLyric(activeLyricIndex.value, "auto")) {
    lastScrolledLyricIndex.value = activeLyricIndex.value;
  }
}

function parseLyric(text) {
  const source = String(text || "").replace(/\r/g, "");
  if (!source.trim()) return [];
  const lines = source.split("\n").map((item) => item.trim()).filter(Boolean);
  const timedLines = [];
  const plainLines = [];

  for (const line of lines) {
    if (isFilteredLyricNoiseLine(line)) continue;

    const timeTags = [...line.matchAll(/\[(\d{1,3}):(\d{1,2})(?:\.(\d{1,3}))?\]/g)];
    if (timeTags.length) {
      const textOnly = cleanLyricText(line);
      if (!textOnly || isFilteredLyricNoiseLine(textOnly) || isIntroCreditLine(textOnly, timedLines.length + plainLines.length)) continue;

      for (const match of timeTags) {
        const mm = Number(match[1] || 0);
        const ss = Number(match[2] || 0);
        const msRaw = match[3] || "0";
        const ms = Number(msRaw.padEnd(3, "0").slice(0, 3));
        timedLines.push({
          time: mm * 60 + ss + ms / 1000,
          text: textOnly,
        });
      }
    } else {
      plainLines.push({ time: -1, text: line });
    }
  }
  return [
    ...timedLines.sort((a, b) => a.time - b.time),
    ...plainLines,
  ].slice(0, 160);
}

function cleanLyricText(value) {
  return String(value || "")
    .replace(/\[\d{1,3}:\d{1,2}(?:\.\d{1,3})?\]/g, "")
    .replace(/<\d{1,3}:\d{1,2}(?:\.\d{1,3})?>/g, "")
    .trim();
}

function isFilteredLyricNoiseLine(value) {
  const line = String(value || "").trim().toLowerCase();
  return line.startsWith("[by:") || line.startsWith("by:");
}

function formatLyricMetadataLine(value) {
  const line = String(value || "").trim();
  const bracketMatch = line.match(/^\[([^\]:]+)\s*:\s*(.*?)\]$/);
  if (bracketMatch) {
    return `${bracketMatch[1].trim()}: ${bracketMatch[2].trim()}`;
  }

  const prefixMatch = line.match(/^([^:]+)\s*:\s*(.*)$/);
  if (prefixMatch) {
    return `${prefixMatch[1].trim()}: ${prefixMatch[2].trim()}`;
  }

  return line;
}

function isLyricMetadataLine(value) {
  const line = String(value || "").trim();
  if (!line) return true;
  return LYRIC_METADATA_BRACKET_RE.test(line) || LYRIC_METADATA_PREFIX_RE.test(line);
}

function isIntroCreditLine(value, existingCount) {
  const line = String(value || "").trim();
  if (existingCount > 3) return false;
  return /^\d+\s*[-:]\s*.+/.test(line) || /copyright/i.test(line);
}

async function readLyricText(resp) {
  const buffer = await resp.arrayBuffer();
  const utf8Text = new TextDecoder("utf-8").decode(buffer);
  if (!utf8Text.includes("\uFFFD")) return utf8Text;

  try {
    return new TextDecoder("gb18030").decode(buffer);
  } catch {
    return utf8Text;
  }
}

async function loadLyric(songData) {
  if (!songData) {
    lyricSource.value = "";
    return;
  }
  const geci = String(songData.geci || "").trim();
  if (geci && !/\.(txt|lrc|larc)$/i.test(geci)) {
    lyricSource.value = geci;
    return;
  }

  const directText = String(songData.jianjie || "").replace(/<[^>]*>/g, "").trim();
  lyricSource.value = directText || "";
  if (!geci || !/\.(txt|lrc|larc)$/i.test(geci)) return;

  try {
    const resp = await fetch(asset(geci), { method: "GET" });
    if (!resp.ok) return;
    const txt = await readLyricText(resp);
    if (txt && txt.trim()) {
      lyricSource.value = txt;
    }
  } catch {
    // ignore
  }
}

function readSongFromPayload(data) {
  if (data?.code !== 0) return null;
  const payload = data?.data;
  const candidate = payload?.song || payload?.detail || payload;
  if (!candidate || typeof candidate !== "object" || Array.isArray(candidate)) return null;
  if (!candidate.id && !candidate.yinlemingcheng && !candidate.yinleshipin) return null;
  return candidate;
}

function currentPlayerSongFallback() {
  const current = playerState.current;
  if (!current || Number(current.id || 0) !== Number(songId.value || 0)) return null;
  return current;
}

async function applySong(nextSong) {
  song.value = nextSong || null;
  await loadLyric(song.value);
  await nextTick();
  updateDiagonalLine();
}

async function fetchDetail() {
  if (!songId.value) return;
  detailLoading.value = true;
  const fallbackSong = currentPlayerSongFallback();
  if (!song.value && fallbackSong) {
    await applySong(fallbackSong);
  }
  try {
    const { data } = await http({ url: `/api/public/songs/${songId.value}`, method: "get" });
    await applySong(readSongFromPayload(data) || fallbackSong);
    if (song.value?.yinleshipin && Number(playerState.current?.id || 0) === Number(song.value.id || 0)) {
      syncCurrentTrack(song.value, buildPlaybackQueue(song.value, playerState.playlist), { autoplay: playerState.playing });
    }
    if (song.value?.yinleshipin && !playerState.playlist.length) {
      setPlaylist(buildPlaybackQueue(song.value, [song.value]), { keepCurrent: false });
    }
  } catch (error) {
    console.warn("Failed to load song detail.", error);
    await applySong(fallbackSong);
  } finally {
    detailLoading.value = false;
  }
}

async function fetchState() {
  if (!songId.value) return;
  if (!isFrontUserSession()) {
    favorited.value = false;
    liked.value = false;
    return;
  }
  try {
    const { data } = await http({ url: `/api/user/music/songs/${songId.value}/state`, method: "get" });
    favorited.value = !!data?.data?.favorited;
    liked.value = !!data?.data?.liked;
    if (song.value && data?.data?.likeCount != null) {
      song.value.thumbsupnum = Number(data.data.likeCount || 0);
    }
  } catch (error) {
    console.warn("Failed to load song user state.", error);
    favorited.value = false;
    liked.value = false;
  }
}

async function toggleFavorite() {
  if (!ensureLogin()) return;
  const { data } = await http({ url: `/api/user/music/songs/${songId.value}/favorite`, method: "post" });
  favorited.value = !!data?.data?.favorited;
  ElMessage.success(favorited.value ? T.msgFavorited : T.msgUnfavorited);
}

async function likeSong() {
  if (!ensureLogin()) return;
  const { data } = await http({ url: `/api/user/music/songs/${songId.value}/like`, method: "post" });
  liked.value = !!data?.data?.liked;
  if (song.value && data?.data?.likeCount != null) {
    song.value.thumbsupnum = Number(data.data.likeCount || 0);
  }
  ElMessage.success(T.msgLiked);
}

function openSongReportDialog() {
  if (!ensureLogin()) return;
  songReportReason.value = "";
  songReportVisible.value = true;
}

function closeSongReportDialog() {
  songReportVisible.value = false;
  songReportReason.value = "";
}

async function submitSongReport() {
  if (!ensureLogin()) return;
  if (!songReportReason.value) {
    ElMessage.warning(T.reportSongPlaceholder);
    return;
  }
  songReportSubmitting.value = true;
  try {
    const { data } = await http({
      url: `/api/user/music/songs/${songId.value}/report`,
      method: "post",
      data: { reason: songReportReason.value, detail: songReportReason.value },
    });
    if (data?.code !== 0) {
      ElMessage.error(data?.msg || T.submitFailed);
      return;
    }
    closeSongReportDialog();
    ElMessage.success("举报已提交");
  } finally {
    songReportSubmitting.value = false;
  }
}

async function initPage() {
  await fetchDetail();
  await fetchState();
}

async function syncLyricViewport(behavior = "auto") {
  if (isUserScrollingLyric()) return;
  await nextTick();
  measureLyricViewport();
  await nextTick();

  if (activeLyricIndex.value >= 0) {
    if (scrollActiveLyric(activeLyricIndex.value, behavior)) {
      lastScrolledLyricIndex.value = activeLyricIndex.value;
    }
  }
}

function handleLyricResize() {
  syncLyricViewport("auto");
}

function handleDetailResize() {
  handleLyricResize();
  updateDiagonalLine();
}

watch(
  activeLyricIndex,
  async (value, oldValue) => {
    if (isUserScrollingLyric()) return;
    if (value < 0) return;
    if (value === lastScrolledLyricIndex.value && isLyricAnchored(value)) return;
    await nextTick();
    measureLyricViewport();
    await nextTick();
    if (scrollActiveLyric(value, "auto")) {
      lastScrolledLyricIndex.value = value;
    }
  },
  { flush: "post" }
);

watch(
  () => playerState.currentTime,
  async (value, oldValue) => {
    if (isUserScrollingLyric()) return;
    if (!isCurrentPlaying.value || activeLyricIndex.value < 0) return;
    if (
      Math.abs(Number(value || 0) - Number(oldValue || 0)) < 2
      && isLyricAnchored(activeLyricIndex.value)
    ) {
      return;
    }
    await nextTick();
    measureLyricViewport();
    await nextTick();
    if (scrollActiveLyric(activeLyricIndex.value, "auto")) {
      lastScrolledLyricIndex.value = activeLyricIndex.value;
    }
  },
  { flush: "post" }
);

watch(
  lyrics,
  async (value) => {
    if (!value.length) {
      lyricTopSpacer.value = 0;
      lyricBottomSpacer.value = 0;
      lyricAnchorOffset.value = 0;
      return;
    }
    lastScrolledLyricIndex.value = -1;
    await syncLyricViewport("auto");
  },
  { flush: "post" }
);

watch(
  () => songId.value,
  async () => {
    lastScrolledLyricIndex.value = -1;
    lyricTopSpacer.value = 0;
    lyricBottomSpacer.value = 0;
    lyricAnchorOffset.value = 0;
    await nextTick();
    if (lyricBoxRef.value) {
      lyricBoxRef.value.scrollTo({ top: 0, behavior: "auto" });
    }
  }
);

watch(
  wideMode,
  async () => {
    syncLyricViewport("auto");
    await nextTick();
    updateDiagonalLine();
  },
  { flush: "post" }
);

watch(
  () => route.params.id,
  () => {
    initPage();
  }
);

onMounted(() => {
  window.addEventListener("resize", handleDetailResize);
  initPage();
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", handleDetailResize);
  if (lyricAutoReturnTimer.value) {
    window.clearTimeout(lyricAutoReturnTimer.value);
  }
});
</script>

<style scoped>
.detail-shell {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 0;
  height: calc(100vh - 96px);
  min-height: calc(100vh - 96px);
  padding: 10px 0 0;
  overflow: hidden;
}

.detail-empty {
  min-height: calc(100vh - 170px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
}

.empty-panel {
  width: min(460px, 100%);
  padding: 34px 32px;
  border-radius: 24px;
  text-align: center;
  color: #5c6b7a;
  background: rgba(255, 255, 255, 0.78);
  box-shadow: 0 18px 40px rgba(91, 130, 159, 0.18);
}

.empty-panel strong {
  display: block;
  font-size: 22px;
  color: #25415a;
}

.empty-panel p {
  margin: 12px 0 22px;
  line-height: 1.7;
}

.empty-panel button {
  height: 42px;
  padding: 0 22px;
  border: 0;
  border-radius: 999px;
  color: #fff;
  background: #225d84;
  cursor: pointer;
}

.detail-shell::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    linear-gradient(
      90deg,
      rgba(255, 255, 255, 0.18) 0%,
      rgba(216, 226, 235, 0.14) 8%,
      rgba(255, 255, 255, 0.1) 18%,
      rgba(255, 255, 255, 0.02) 40%,
      rgba(255, 255, 255, 0.02) 60%,
      rgba(255, 255, 255, 0.1) 82%,
      rgba(216, 226, 235, 0.14) 92%,
      rgba(255, 255, 255, 0.18) 100%
    );
  pointer-events: none;
}

.focus-exit {
  position: absolute;
  right: 32px;
  top: 22px;
  z-index: 4;
  height: 38px;
  padding: 0 18px;
  border: 1px solid rgba(150, 163, 174, 0.36);
  border-radius: 999px;
  color: #5d6872;
  background: rgba(255, 255, 255, 0.82);
  cursor: pointer;
}

.player-stage {
  position: relative;
  z-index: 1;
  height: 100%;
  min-height: 0;
  padding: 14px 52px 20px;
  display: grid;
  grid-template-columns: minmax(520px, 1.05fr) minmax(380px, 0.95fr);
  gap: 44px;
  color: #516170;
  background: transparent;
}

.turntable-zone {
  --turntable-line-color: rgba(184, 197, 209, 0.46);
  position: relative;
  align-self: center;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  min-height: 620px;
  margin-top: 0;
  padding-top: 75px;
  transform: translateX(33px) scale(0.82);
  transform-origin: center center;
}

.deck-frame {
  position: absolute;
  left: 36px;
  top: 46px;
  width: 420px;
  height: 455px;
  opacity: 0.76;
  pointer-events: none;
  z-index: 0;
}

.pivot-node {
  position: absolute;
  left: 36px;
  top: 75px;
  width: 58px;
  height: 58px;
  border-radius: 50%;
  background:
    radial-gradient(circle at 42% 38%, #ffffff 0 22%, #e9eef4 44%, #d9e2eb 100%);
  box-shadow:
    -12px -12px 22px rgba(255, 255, 255, 0.86),
    10px 10px 22px rgba(184, 197, 209, 0.54);
  overflow: visible;
  z-index: 2;
}

.pivot-line {
  position: absolute;
  z-index: 0;
  display: block;
  border-radius: 999px;
  pointer-events: none;
  background: var(--turntable-line-color);
  box-shadow: none;
}

.pivot-line.horizontal {
  left: 29px;
  top: -1px;
  width: 420px;
  height: 2px;
}

.pivot-line.diagonal {
  left: 45px;
  top: 124px;
  width: 2px;
  height: 280px;
  transform-origin: 50% 0;
  transform: rotate(-22deg);
  visibility: hidden;
  z-index: 0;
}

.pivot-node::before {
  content: "";
  position: absolute;
  inset: 8px;
  z-index: 2;
  border-radius: 50%;
  border: 1px solid var(--turntable-line-color);
  background: linear-gradient(145deg, rgba(250, 252, 254, 0.86), rgba(222, 230, 238, 0.76));
}

.pivot-node::after {
  content: "";
  position: absolute;
  inset: 18px;
  z-index: 3;
  border-radius: 50%;
  background: linear-gradient(145deg, #ffffff, #d8e1ea);
  box-shadow:
    inset 2px 2px 4px rgba(177, 190, 203, 0.32),
    inset -2px -2px 4px rgba(255, 255, 255, 0.82);
}

.tonearm {
  position: absolute;
  right: 55px;
  top: 54px;
  width: 120px;
  height: 420px;
  transform-origin: 54px 26px;
  transform: rotate(0deg);
  transition: transform 1.05s cubic-bezier(0.2, 0.72, 0.22, 1);
  z-index: 3;
}

.tonearm.on {
  transform: rotate(13deg);
}

.arm-body {
  position: relative;
  display: flex;
  width: 16px;
  height: 300px;
  margin: 0 auto;
  border-radius: 18px;
  background: linear-gradient(180deg, #fdfefe, #d4dde6 68%, #f7fafc);
  box-shadow:
    -8px -8px 18px rgba(255, 255, 255, 0.85),
    10px 10px 18px rgba(200, 209, 219, 0.72);
}

.arm-body::before,
.arm-body::after {
  content: "";
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  border-radius: 14px;
  background: linear-gradient(145deg, #f8fbfd, #dce4ec);
  box-shadow:
    -8px -8px 16px rgba(255, 255, 255, 0.8),
    8px 8px 14px rgba(200, 209, 219, 0.68);
}

.arm-body::before {
  top: 38px;
  width: 28px;
  height: 70px;
}

.arm-body::after {
  top: 2px;
  width: 24px;
  height: 34px;
}

.arm-head {
  position: absolute;
  left: 50%;
  bottom: 110px;
  width: 22px;
  height: 10px;
  transform: translateX(-50%);
  border-radius: 3px;
  background: linear-gradient(180deg, #d35a24 0%, #ad3a17 100%);
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.24),
    0 3px 6px rgba(174, 70, 30, 0.22);
}

.arm-head::before {
  content: "";
  position: absolute;
  left: 50%;
  top: 10px;
  width: 26px;
  height: 38px;
  border-radius: 4px 4px 7px 7px;
  background: linear-gradient(180deg, #fdfefe, #d4dde6 72%, #f7fafc);
  box-shadow:
    inset -2px -3px 6px rgba(184, 196, 208, 0.18),
    inset 2px 2px 6px rgba(255, 255, 255, 0.72),
    5px 5px 10px rgba(184, 196, 208, 0.5);
  transform: translateX(-50%);
}

.arm-head::after {
  content: none;
}

.platter {
  --inner-ring-color: #d3dbe0;
  --platter-line-color: #d8e1e9;
  --platter-visible-arc: 360;
  --platter-gap-arc: 0;
  --platter-dash-offset: 0;
  width: 420px;
  height: 420px;
  border-radius: 50%;
  border: 0;
  box-sizing: border-box;
  position: relative;
  z-index: 2;
  cursor: pointer;
  background:
    radial-gradient(circle at 50% 50%, transparent 0 122px, var(--inner-ring-color) 122px 136px, transparent 136px),
    linear-gradient(145deg, #fdfefe, #dfe6ee);
  box-shadow:
    -20px -20px 34px rgba(255, 255, 255, 0.95),
    18px 18px 34px rgba(196, 206, 217, 0.82);
  transition:
    filter 0.7s ease,
    box-shadow 0.7s ease;
}

.platter-outline {
  position: absolute;
  inset: 0;
  z-index: 4;
  width: 100%;
  height: 100%;
  overflow: visible;
  pointer-events: none;
}

.platter-outline circle {
  fill: none;
  stroke: var(--platter-line-color);
  stroke-width: 1.6;
  stroke-linecap: butt;
  stroke-dasharray: var(--platter-visible-arc, 360) var(--platter-gap-arc, 0);
  stroke-dashoffset: var(--platter-dash-offset, 0);
  transform: rotate(-90deg);
  transform-origin: 50% 50%;
}

.ring {
  position: absolute;
  z-index: 3;
  border-radius: 50%;
  border: 1px solid var(--platter-line-color);
}

.ring.outer {
  inset: 26px;
}

.ring.outer-mid {
  inset: 49px;
}

.ring.mid {
  inset: 74px;
}

.label-disc {
  --label-size: 244px;
  position: absolute;
  left: 50%;
  top: 50%;
  width: var(--label-size);
  height: var(--label-size);
  margin-left: calc(var(--label-size) / -2);
  margin-top: calc(var(--label-size) / -2);
  border-radius: calc(var(--label-size) / 2);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: linear-gradient(145deg, #dce3ea, #f8fafc);
  box-shadow:
    inset -8px -8px 16px rgba(255, 255, 255, 0.48),
    inset 8px 8px 16px rgba(112, 131, 146, 0.18);
  clip-path: circle(50% at 50% 50%);
  isolation: isolate;
  transform-origin: center;
  will-change: transform;
  z-index: 5;
}

.label-disc img {
  display: block;
  width: 112%;
  height: 112%;
  object-fit: cover;
  object-position: center;
  border-radius: calc(var(--label-size) / 2);
  clip-path: circle(50% at 50% 50%);
  box-shadow: none;
  transform: translateZ(0);
  transform-origin: center;
  backface-visibility: hidden;
}

.platter.spin {
  filter: saturate(1.03);
  box-shadow:
    -18px -18px 32px rgba(255, 255, 255, 0.92),
    18px 18px 34px rgba(188, 199, 210, 0.86);
}

.platter.spin .label-disc {
  animation: turn 35s linear 0.25s infinite;
}

@keyframes turn {
  from { transform: rotate(0); }
  to { transform: rotate(360deg); }
}

.content-zone {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-width: 0;
  min-height: 0;
  padding-top: 8px;
  overflow: hidden;
}

.title-line {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.title-line h1 {
  margin: 0;
  font-size: 54px;
  line-height: 1.08;
  color: #44515b;
}

.badge {
  height: 22px;
  padding: 0 8px;
  border-radius: 999px;
  border: 1px solid rgba(150, 163, 174, 0.48);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #5c6973;
}

.badge.subtle {
  color: #6f7b84;
  background: rgba(255, 255, 255, 0.55);
}

.meta {
  margin-top: 16px;
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
  color: rgba(93, 106, 117, 0.88);
  font-size: 17px;
}

.tab-bar {
  margin-top: 26px;
  display: block;
}

.tab-label {
  color: #505b65;
  font-size: 20px;
  font-weight: 600;
}

.action-row {
  margin-top: 20px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.action-row button {
  height: 38px;
  border-radius: 999px;
  border: 0;
  color: #5d6872;
  background: rgba(255, 255, 255, 0.75);
  padding: 0 18px;
  cursor: pointer;
  box-shadow: 0 8px 16px rgba(188, 198, 208, 0.18);
}

.report-dialog-mask {
  position: fixed;
  inset: 0;
  z-index: 60;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(11, 22, 33, 0.42);
}

.report-dialog {
  width: min(520px, calc(100vw - 32px));
  padding: 18px;
  border-radius: 22px;
  background: rgba(248, 252, 255, 0.98);
  box-shadow: 0 18px 40px rgba(35, 61, 84, 0.2);
}

.report-dialog-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #35556e;
}

.report-dialog-close {
  width: 30px;
  height: 30px;
  border: 0;
  border-radius: 50%;
  background: #e8f0f5;
  color: #56728a;
  cursor: pointer;
}

.report-dialog-textarea {
  width: 100%;
  min-height: 120px;
  margin-top: 14px;
  padding: 14px 16px;
  box-sizing: border-box;
  border: 1px solid #d5e3ec;
  border-radius: 18px;
  resize: vertical;
  outline: none;
  font: inherit;
  color: #274257;
  background: #fff;
}

.report-dialog-actions {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.report-dialog-btn {
  min-width: 96px;
  height: 38px;
  border: 0;
  border-radius: 999px;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
  color: #fff;
  cursor: pointer;
}

.report-dialog-btn.ghost {
  background: #edf4f8;
  color: #4b667d;
}

.song-head {
  flex: 0 0 auto;
}

.lyric-block {
  margin-top: 12px;
  flex: 1 1 0;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.lyric-pane {
  flex: 1 1 0;
  height: auto;
  min-height: 0;
  max-height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
  overscroll-behavior: contain;
  touch-action: pan-y;
  padding: 2px 8px 18px 0;
  scroll-behavior: auto;
  scrollbar-width: thin;
  scrollbar-color: rgba(126, 142, 156, 0.38) transparent;
  text-align: left;
  border-radius: 0;
  background: transparent;
  box-shadow: none;
}

.lyric-pane::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

.lyric-pane::-webkit-scrollbar-thumb {
  border-radius: 999px;
  background: rgba(126, 142, 156, 0.34);
}

.lyric-pane::-webkit-scrollbar-track {
  background: transparent;
}

.lyric-spacer {
  width: 100%;
  flex: none;
  pointer-events: none;
}

.lyric-pane p {
  width: 100%;
  min-height: 32px;
  margin: 0 0 22px;
  font-size: 24px;
  line-height: 1.42;
  color: rgba(80, 91, 100, 0.36);
  font-weight: 600;
  letter-spacing: 0;
  overflow-wrap: break-word;
  transition: color 0.25s ease, transform 0.25s ease, opacity 0.25s ease;
  opacity: 0.5;
}

.lyric-pane p.active {
  color: #2f3b46;
  font-weight: 800;
  opacity: 1;
  transform: none;
  text-shadow: none;
}

.lyric-pane p.near {
  color: rgba(80, 91, 100, 0.5);
  opacity: 0.72;
}

.lyric-pane p.soft {
  color: rgba(80, 91, 100, 0.42);
  opacity: 0.58;
}

.lyric-pane p.far {
  opacity: 0.3;
}

.empty-lyric {
  color: rgba(102, 114, 125, 0.72);
}

.detail-shell.focus-mode {
  padding: 0;
}

.detail-shell.focus-mode::before {
  background:
    linear-gradient(
      90deg,
      rgba(255, 255, 255, 0.18) 0%,
      rgba(216, 226, 235, 0.14) 8%,
      rgba(255, 255, 255, 0.1) 18%,
      rgba(255, 255, 255, 0.02) 40%,
      rgba(255, 255, 255, 0.02) 60%,
      rgba(255, 255, 255, 0.1) 82%,
      rgba(216, 226, 235, 0.14) 92%,
      rgba(255, 255, 255, 0.18) 100%
    );
}

.detail-shell.focus-mode .player-stage {
  grid-template-columns: 1fr;
  gap: 0;
  padding: 0;
}

.detail-shell.focus-mode .turntable-zone,
.detail-shell.focus-mode .song-head {
  display: none;
}

.detail-shell.focus-mode .content-zone,
.detail-shell.focus-mode .lyric-block {
  padding-top: 0;
  margin-top: 0;
}

.detail-shell.focus-mode .lyric-pane {
  min-height: 100%;
  border-radius: 0;
  box-shadow: none;
  padding: 0 48px;
  overflow-y: auto;
}

.detail-shell.focus-mode .lyric-pane p {
  min-height: 40px;
  margin-bottom: 30px;
  font-size: 28px;
}

@media (max-width: 1200px) {
  .player-stage {
    grid-template-columns: 1fr;
    min-height: auto;
    padding: 32px 24px;
  }

  .turntable-zone {
    min-height: 520px;
  }
}

@media (max-width: 760px) {
  .detail-shell {
    height: calc(100vh - 84px);
    min-height: calc(100vh - 84px);
    padding-top: 0;
  }

  .player-stage {
    padding: 22px 18px 12px;
  }

  .turntable-zone {
    min-height: 360px;
    padding-top: 92px;
  }

  .platter {
    --inner-ring-color: #d3dbe0;
    width: 280px;
    height: 280px;
    background:
      radial-gradient(circle at 50% 50%, transparent 0 84px, var(--inner-ring-color) 84px 93px, transparent 93px),
      linear-gradient(145deg, #fdfefe, #dfe6ee);
  }

  .label-disc {
    --label-size: 168px;
  }

  .label-disc img {
    width: 112%;
    height: 112%;
  }

  .tonearm,
  .deck-frame,
  .pivot-node,
  .pivot-line.diagonal {
    display: none;
  }

  .title-line h1 {
    font-size: 34px;
  }

  .meta {
    font-size: 15px;
  }

  .lyric-pane {
    min-height: 0;
    max-height: none;
    padding: 0 8px 0 0;
  }

  .lyric-pane p {
    min-height: 34px;
    margin-bottom: 30px;
    font-size: 22px;
  }

  .detail-shell.focus-mode .lyric-pane {
    padding: 0 18px;
  }

  .detail-shell.focus-mode .lyric-pane p {
    min-height: 38px;
    margin-bottom: 38px;
    font-size: 24px;
  }

  .focus-exit {
    right: 16px;
    top: 14px;
  }
}
</style>
