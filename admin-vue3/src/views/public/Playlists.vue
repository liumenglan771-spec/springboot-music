<template>
  <section class="playlist-page" v-loading="loading">
    <section class="playlist-grid">
      <article
        v-for="item in playlists"
        :key="item.id"
        class="playlist-card"
        :class="{ active: item.id === activePlaylistId }"
        @click="activePlaylistId = item.id"
      >
        <div class="cover-shell" :class="{ empty: !item.cover }">
          <img v-if="item.cover" :src="coverUrl(item.cover)" :alt="item.name" />
          <div v-else class="cover-placeholder">{{ playlistInitial(item.name) }}</div>
          <span>{{ item.songCount }} 首</span>
        </div>
        <div class="card-body">
          <strong>{{ item.name }}</strong>
          <p>{{ item.description }}</p>
        </div>
      </article>
    </section>

    <section class="playlist-detail" v-if="selectedPlaylist">
      <div class="section-head">
        <div>
          <span class="detail-kicker">{{ selectedPlaylist.badge }} / {{ selectedPlaylist.songCount }} 首</span>
          <h3>{{ selectedPlaylist.name }}</h3>
          <p>{{ selectedPlaylist.description }}</p>
        </div>
        <div class="section-actions">
          <button type="button" class="primary" :disabled="!selectedPlaylist.songs.length" @click="playPlaylist(selectedPlaylist)">{{ T.playAll }}</button>
          <button type="button" class="ghost" :disabled="!selectedPlaylist.songs.length" @click="shufflePlaylist(selectedPlaylist)">{{ T.shufflePlay }}</button>
        </div>
      </div>

      <div v-if="selectedPlaylist.songs.length" class="track-list">
        <article v-for="(song, index) in selectedPlaylist.songs" :key="song.id" class="track-row">
          <div class="track-index">{{ String(index + 1).padStart(2, "0") }}</div>
          <div class="track-main" @click="goSong(song.id)">
            <img :src="coverUrl(song.shipinfengmian)" alt="cover" />
            <div>
              <strong>{{ song.yinlemingcheng }}</strong>
              <p>{{ song.yonghuxingming || T.unknownSinger }}</p>
            </div>
          </div>
          <div class="track-tag">{{ song.categories || T.randomPlaylist }}</div>
          <div class="track-value">{{ song.clicknum || 0 }} {{ T.playUnit }}</div>
          <div class="track-actions">
            <button type="button" class="ghost" @click="playSong(song, selectedPlaylist.songs)">{{ T.play }}</button>
            <button type="button" class="ghost" @click="goSong(song.id)">{{ T.detail }}</button>
          </div>
        </article>
      </div>
      <div v-else class="playlist-empty">{{ T.emptyPlaylist }}</div>
    </section>
  </section>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import base from "@/utils/base";
import http from "@/utils/http";
import { playTrack, setPlaylist, syncCurrentTrack } from "@/store/playerStore";

const T = {
  playAll: "播放全部",
  shufflePlay: "随机播放",
  unknownSinger: "未知歌手",
  randomPlaylist: "随机歌单",
  playUnit: "次播放",
  play: "播放",
  detail: "详情",
  emptyPlaylist: "该歌单暂时还没有歌曲。",
};
const HIDDEN_PLAYLIST_CATEGORIES = new Set(["任意添加"]);

const route = useRoute();
const router = useRouter();
const baseUrl = base.get().url;

const loading = ref(false);
const songs = ref([]);
const categories = ref([]);
const playlists = ref([]);
const activePlaylistId = ref("");
const keyword = computed(() => String(route.query.keyword || "").trim().toLowerCase());

const selectedPlaylist = computed(() => {
  if (!playlists.value.length) return null;
  return playlists.value.find((item) => item.id === activePlaylistId.value) || playlists.value[0];
});

function coverUrl(value) {
  return value ? `${baseUrl}${value}` : "data:image/gif;base64,R0lGODlhAQABAAAAACw=";
}

function normalizeCategoryName(value) {
  return String(value || "").trim();
}

function isHiddenCategory(name) {
  return HIDDEN_PLAYLIST_CATEGORIES.has(normalizeCategoryName(name));
}

function playlistInitial(name) {
  return String(name || "M").trim().slice(0, 1) || "M";
}

function shuffle(list) {
  const result = [...list];
  for (let i = result.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }
  return result;
}

function sampleSongs(list, maxCount = 10) {
  return shuffle(list).slice(0, Math.min(maxCount, list.length));
}

function buildPlaylists() {
  const sourceSongs = songs.value.filter((song) => {
    if (!keyword.value) return true;
    const title = String(song.yinlemingcheng || "").toLowerCase();
    const singer = String(song.yonghuxingming || "").toLowerCase();
    const category = String(song.categories || "").toLowerCase();
    return title.includes(keyword.value) || singer.includes(keyword.value) || category.includes(keyword.value);
  });
  const categoryMap = new Map();
  sourceSongs.forEach((song) => {
    const name = normalizeCategoryName(song.categories) || "未分类";
    if (isHiddenCategory(name)) return;
    if (!categoryMap.has(name)) {
      categoryMap.set(name, []);
    }
    categoryMap.get(name).push(song);
  });

  const nextPlaylists = [];
  const randomSongs = sourceSongs.length ? sampleSongs(sourceSongs, 12) : [];
  nextPlaylists.push({
    id: "random-all",
    name: "随机歌单",
    badge: "平台精选",
    styleLabel: "全风格混合",
    description: randomSongs.length
      ? "从平台全部作品中随机抽取，适合第一次进入时快速开播。"
      : "当前还没有可随机播放的作品，等待更多歌曲加入。",
    cover: randomSongs[0]?.shipinfengmian || sourceSongs[0]?.shipinfengmian || "",
    songCount: randomSongs.length,
    songs: randomSongs,
  });

  const categoryNames = [];
  const seenCategoryNames = new Set();
  const addCategoryName = (value) => {
    const name = normalizeCategoryName(value);
    if (!name || isHiddenCategory(name) || seenCategoryNames.has(name)) return;
    seenCategoryNames.add(name);
    categoryNames.push(name);
  };

  categories.value.forEach((item) => addCategoryName(item?.name || item?.categories));

  categoryNames.forEach((categoryName) => {
    const list = categoryMap.get(categoryName) || [];
    const pickedSongs = sampleSongs(list, 10);
    nextPlaylists.push({
      id: `category-${categoryName}`,
      name: `${categoryName}歌单`,
      badge: "风格歌单",
      styleLabel: `${categoryName} / 随机整理`,
      description: `从 ${categoryName} 分类中精选歌曲。`,
      cover: pickedSongs[0]?.shipinfengmian || list[0]?.shipinfengmian || "",
      songCount: pickedSongs.length,
      songs: pickedSongs,
    });
  });

  playlists.value = nextPlaylists;
  if (!nextPlaylists.find((item) => item.id === activePlaylistId.value)) {
    activePlaylistId.value = nextPlaylists[0]?.id || "";
  }
}

async function fetchSongs() {
  loading.value = true;
  try {
    const [songResponse, categoryResponse] = await Promise.all([
      http({
        url: "/api/public/songs",
        method: "get",
        params: {
          page: 1,
          limit: 500,
          sort: "recommend",
        },
      }),
      http({
        url: "/api/public/categories",
        method: "get",
      }),
    ]);
    songs.value = songResponse?.data?.data?.list || [];
    categories.value = categoryResponse?.data?.data || [];
    buildPlaylists();
    if (!activePlaylistId.value && playlists.value.length) {
      activePlaylistId.value = playlists.value[0].id;
    }
  } finally {
    loading.value = false;
  }
}

function playPlaylist(playlist) {
  if (!playlist?.songs?.length) return;
  setPlaylist(playlist.songs, { keepCurrent: false });
  playTrack(playlist.songs[0], playlist.songs);
}

function shufflePlaylist(playlist) {
  if (!playlist?.songs?.length) return;
  const shuffled = shuffle(playlist.songs);
  setPlaylist(shuffled, { keepCurrent: false });
  playTrack(shuffled[0], shuffled);
}

function playSong(song, list) {
  playTrack(song, list);
}

function goSong(id) {
  const song = selectedPlaylist.value?.songs?.find((item) => Number(item?.id || 0) === Number(id || 0));
  if (song?.yinleshipin) {
    syncCurrentTrack(song, selectedPlaylist.value?.songs || [], { autoplay: false });
  }
  router.push(`/song/${id}`);
}

watch(
  () => route.query.keyword,
  () => {
    if (songs.value.length || categories.value.length) {
      buildPlaylists();
      return;
    }
    fetchSongs();
  },
  { immediate: true }
);
</script>

<style scoped>
.playlist-page {
  padding: 18px 0 28px;
  display: grid;
  gap: 18px;
}

.playlist-detail,
.playlist-card {
  border: 1px solid rgba(190, 214, 229, 0.8);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 16px 36px rgba(29, 71, 105, 0.08);
}

.playlist-grid {
  width: 100%;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 14px;
}

.playlist-card {
  min-width: 0;
  padding: 12px;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.playlist-card.active,
.playlist-card:hover {
  transform: translateY(-3px);
  border-color: #6cbcf3;
  box-shadow: 0 18px 34px rgba(41, 103, 145, 0.14);
}

.cover-shell {
  position: relative;
}

.cover-shell img,
.cover-placeholder {
  width: 100%;
  aspect-ratio: 1 / 1;
  border-radius: 14px;
}

.cover-shell img {
  object-fit: cover;
}

.cover-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #2f86d1;
  font-size: 42px;
  font-weight: 800;
  background: linear-gradient(135deg, #eff8ff, #eaf3f7);
}

.cover-shell span {
  position: absolute;
  right: 10px;
  bottom: 10px;
  height: 26px;
  padding: 0 10px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  color: #fff;
  background: rgba(17, 50, 74, 0.74);
  font-size: 12px;
}

.card-body {
  margin-top: 12px;
}

.card-body strong {
  display: block;
  overflow: hidden;
  color: #163850;
  font-size: 16px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-body p {
  display: -webkit-box;
  min-height: 42px;
  margin-top: 6px;
  overflow: hidden;
  color: #6c8090;
  line-height: 1.6;
  font-size: 13px;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.playlist-detail {
  padding: 20px 22px 22px;
  width: 100%;
}

.section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.detail-kicker {
  color: #2f86d1;
  font-size: 13px;
  font-weight: 700;
}

.section-head h3 {
  margin: 6px 0 0;
  color: #163850;
  font-size: 22px;
}

.section-head p {
  margin: 8px 0 0;
  max-width: 680px;
  color: #6c8090;
  line-height: 1.7;
}

.section-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 10px;
}

.section-actions button,
.ghost {
  height: 34px;
  border: 0;
  border-radius: 999px;
  padding: 0 14px;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease, transform 0.2s ease;
}

.section-actions .primary {
  color: #fff;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
}

.ghost {
  color: #244055;
  background: #edf5fa;
}

.section-actions button:hover,
.ghost:hover {
  transform: translateY(-1px);
}

.section-actions button:disabled {
  cursor: not-allowed;
  opacity: 0.48;
  transform: none;
}

.track-list {
  margin-top: 18px;
  display: grid;
  max-height: min(560px, calc(100vh - 350px));
  overflow-y: auto;
  overflow-x: hidden;
  padding-right: 6px;
}

.track-row {
  display: grid;
  grid-template-columns: 44px minmax(0, 1.8fr) 140px 110px 160px;
  align-items: center;
  gap: 14px;
  padding: 14px 0;
  border-bottom: 1px solid #e7f0f5;
}

.track-row:last-child {
  border-bottom: 0;
}

.track-index,
.track-tag,
.track-value {
  color: #6c8090;
  font-size: 13px;
}

.track-main {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
}

.track-main img {
  width: 52px;
  height: 52px;
  object-fit: cover;
  border-radius: 12px;
}

.track-main strong {
  color: #17374f;
  font-size: 15px;
}

.track-main p {
  margin-top: 5px;
  color: #7990a0;
  font-size: 12px;
}

.track-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.playlist-empty {
  margin-top: 18px;
  padding: 34px 18px;
  border-radius: 16px;
  color: #7a8b9a;
  text-align: center;
  background: #f5f9fc;
}

@media (max-width: 1100px) {
  .playlist-grid,
  .playlist-detail {
    max-width: none;
    justify-self: stretch;
  }

  .playlist-grid {
    grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
  }

  .track-row {
    grid-template-columns: 44px minmax(0, 1fr) 100px;
  }

  .track-tag,
  .track-value {
    display: none;
  }
}

@media (max-width: 760px) {
  .playlist-grid {
    grid-template-columns: 1fr;
  }

  .section-head {
    display: grid;
  }

  .section-actions {
    justify-content: flex-start;
  }

  .track-row {
    grid-template-columns: 36px minmax(0, 1fr);
  }

  .track-actions {
    grid-column: 2;
    justify-content: flex-start;
  }

  .track-list {
    max-height: none;
  }
}
</style>
