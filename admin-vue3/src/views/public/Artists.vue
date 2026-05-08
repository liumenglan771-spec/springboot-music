<template>
  <section class="artists-page" v-loading="loading">
    <section class="hero-panel" :class="{ 'detail-hero': isSingerDetail }" v-if="featuredSinger">
      <div class="hero-main">
        <span class="eyebrow">{{ isSingerDetail ? T.singerProfile : T.singerHot }}</span>
        <h1>{{ featuredSinger.name }}</h1>
        <p class="summary">{{ featuredSinger.description }}</p>
        <div class="hero-stats">
          <div>
            <strong>{{ featuredSinger.songCount }}</strong>
            <span>{{ T.songCount }}</span>
          </div>
          <div>
            <strong>{{ featuredSinger.totalPlay }}</strong>
            <span>{{ T.playCount }}</span>
          </div>
          <div>
            <strong>{{ featuredSinger.styles.length }}</strong>
            <span>{{ T.styleCount }}</span>
          </div>
        </div>
        <div class="hero-actions">
          <button class="primary" @click="playSinger(featuredSinger)">{{ T.playHotSongs }}</button>
          <button v-if="!isSingerDetail" @click="selectSinger(featuredSinger.id, { scroll: true })">{{ T.viewWorks }}</button>
          <button v-else @click="goArtists">{{ T.backArtists }}</button>
        </div>
      </div>
      <div class="hero-cover">
        <img :src="coverUrl(featuredSinger.cover)" :alt="featuredSinger.name" />
      </div>
    </section>

    <section v-if="!isSingerDetail" class="filter-bar">
      <button class="chip" :class="{ active: !activeStyle }" @click="activeStyle = ''">{{ T.all }}</button>
      <button
        v-for="style in styleTags"
        :key="style"
        class="chip"
        :class="{ active: activeStyle === style }"
        @click="activeStyle = style"
      >
        {{ style }}
      </button>
    </section>

    <section v-if="!isSingerDetail" class="layout-grid">
      <div class="singer-grid">
        <article
          v-for="item in filteredSingers"
          :key="item.id"
          class="singer-card"
          :class="{ active: item.id === activeSingerId }"
          @click="selectSinger(item.id, { scroll: true })"
        >
          <img :src="coverUrl(item.cover)" :alt="item.name" />
          <div class="card-body">
            <strong>{{ item.name }}</strong>
            <p>{{ item.styles.slice(0, 3).join(" / ") || T.indieSinger }}</p>
            <span>{{ item.songCount }} {{ T.songCountUnit }}</span>
          </div>
        </article>
      </div>

      <aside class="rank-panel">
        <div class="section-head">
          <h3>{{ T.rankTitle }}</h3>
          <p>{{ T.rankDesc }}</p>
        </div>
        <div class="rank-list">
          <article v-for="(item, index) in topSingers" :key="item.id" class="rank-row" @click="selectSinger(item.id, { scroll: true })">
            <span class="index">{{ index + 1 }}</span>
            <div class="rank-main">
              <strong>{{ item.name }}</strong>
              <p>{{ item.totalPlay }} {{ T.playUnit }}</p>
            </div>
          </article>
        </div>
      </aside>
    </section>

    <section ref="worksPanelRef" class="works-panel" :class="{ 'detail-works': isSingerDetail }" v-if="selectedSinger">
      <div class="section-head">
        <div>
          <h3>{{ selectedSinger.name }} {{ T.workTitleSuffix }}</h3>
          <p>{{ selectedSinger.styles.join(" / ") || T.indieSinger }}</p>
        </div>
      </div>

      <div class="work-list">
        <article v-for="song in selectedSinger.songs" :key="song.id" class="work-row">
          <div class="work-main" @click="goSong(song.id)">
            <img :src="coverUrl(song.shipinfengmian)" alt="cover" />
            <div>
              <strong>{{ song.yinlemingcheng }}</strong>
              <p>{{ song.categories || T.indieSinger }}</p>
            </div>
          </div>
          <div class="work-metric">{{ song.clicknum || 0 }} {{ T.playUnit }}</div>
          <div class="work-actions">
            <button class="ghost" @click="playSong(song, selectedSinger.songs)">{{ T.play }}</button>
            <button class="ghost" @click="goSong(song.id)">{{ T.detail }}</button>
          </div>
        </article>
      </div>
    </section>

    <section v-else-if="isSingerDetail && !loading" class="empty-panel">
      <h3>{{ T.noSingerTitle }}</h3>
      <p>{{ T.noSingerDescPrefix }}{{ targetSingerName }}</p>
      <button @click="goArtists">{{ T.backArtists }}</button>
    </section>
  </section>
</template>

<script setup>
import { computed, nextTick, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import base from "@/utils/base";
import http from "@/utils/http";
import { playTrack, setPlaylist, syncCurrentTrack } from "@/store/playerStore";

const T = {
  singerHot: "热门歌手",
  songCount: "作品数",
  playCount: "总播放",
  playUnit: "次播放",
  styleCount: "风格数",
  playHotSongs: "播放热门",
  viewWorks: "查看作品",
  all: "全部",
  indieSinger: "独立音乐人",
  songCountUnit: "首作品",
  rankTitle: "歌手热榜",
  rankDesc: "按播放量和作品数综合排序",
  workTitleSuffix: "的作品",
  play: "播放",
  detail: "详情",
  singerProfile: "歌手主页",
  backArtists: "返回歌手广场",
  noSingerTitle: "暂未找到该歌手",
  noSingerDescPrefix: "当前没有匹配到入驻歌手：",
};

const route = useRoute();
const router = useRouter();
const baseUrl = base.get().url;

const loading = ref(false);
const singers = ref([]);
const activeSingerId = ref("");
const activeStyle = ref("");
const worksPanelRef = ref(null);
const keyword = computed(() => String(route.query.keyword || "").trim().toLowerCase());
const targetSingerName = computed(() => String(route.params.name || route.query.singer || "").trim());
const isSingerDetail = computed(() => !!targetSingerName.value);

const filteredSingers = computed(() => {
  return singers.value.filter((item) => {
    const styleMatch = !activeStyle.value || item.styles.includes(activeStyle.value);
    if (!styleMatch) return false;
    if (!keyword.value) return true;
    const name = item.name.toLowerCase();
    const styleText = item.styles.join(" ").toLowerCase();
    const songText = item.songs.map((song) => song.yinlemingcheng || "").join(" ").toLowerCase();
    return name.includes(keyword.value) || styleText.includes(keyword.value) || songText.includes(keyword.value);
  });
});

const routeSinger = computed(() => {
  if (!targetSingerName.value) return null;
  return (
    singers.value.find((item) => item.name === targetSingerName.value) ||
    singers.value.find((item) => item.name.includes(targetSingerName.value) || targetSingerName.value.includes(item.name)) ||
    null
  );
});
const featuredSinger = computed(() => {
  if (isSingerDetail.value) return routeSinger.value;
  return filteredSingers.value[0] || singers.value[0] || null;
});
const selectedSinger = computed(() => {
  if (isSingerDetail.value) return routeSinger.value;
  if (!filteredSingers.value.length) return singers.value.find((item) => item.id === activeSingerId.value) || null;
  return filteredSingers.value.find((item) => item.id === activeSingerId.value) || filteredSingers.value[0];
});
const styleTags = computed(() => {
  const set = new Set();
  singers.value.forEach((item) => item.styles.forEach((style) => set.add(style)));
  return Array.from(set).slice(0, 12);
});
const topSingers = computed(() => singers.value.slice(0, 8));

function coverUrl(value) {
  return value ? `${baseUrl}${value}` : "data:image/gif;base64,R0lGODlhAQABAAAAACw=";
}

function buildSingers(list) {
  const grouped = new Map();
  list.forEach((song) => {
    const name = String(song.yonghuxingming || song.yonghuzhanghao || "").trim() || "匿名音乐人";
    if (!grouped.has(name)) {
      grouped.set(name, {
        id: `singer-${name}`,
        name,
        cover: song.shipinfengmian || "",
        totalPlay: 0,
        totalLike: 0,
        styles: new Set(),
        songs: [],
      });
    }
    const singer = grouped.get(name);
    if (!singer.cover && song.shipinfengmian) {
      singer.cover = song.shipinfengmian;
    }
    singer.totalPlay += Number(song.clicknum || 0);
    singer.totalLike += Number(song.thumbsupnum || 0);
    if (song.categories) {
      singer.styles.add(song.categories);
    }
    singer.songs.push(song);
  });

  singers.value = Array.from(grouped.values())
    .map((item) => {
      const songs = [...item.songs].sort((a, b) => Number(b.clicknum || 0) - Number(a.clicknum || 0));
      const styles = Array.from(item.styles);
      return {
        id: item.id,
        name: item.name,
        cover: item.cover || songs[0]?.shipinfengmian || "",
        songCount: songs.length,
        totalPlay: item.totalPlay,
        totalLike: item.totalLike,
        styles,
        songs,
        description: `${item.name} 共有 ${songs.length} 首作品，风格包括 ${styles.join(" / ") || "多种类型"}。`,
      };
    })
    .sort((a, b) => {
      const scoreA = a.totalPlay + a.totalLike * 3 + a.songCount * 50;
      const scoreB = b.totalPlay + b.totalLike * 3 + b.songCount * 50;
      return scoreB - scoreA;
    });

  applyRouteSingerSelection();
}

function applyRouteSingerSelection() {
  if (isSingerDetail.value) {
    if (routeSinger.value) {
      activeSingerId.value = routeSinger.value.id;
      return;
    }
    activeSingerId.value = "";
    return;
  }

  if (!singers.value.find((item) => item.id === activeSingerId.value)) {
    activeSingerId.value = singers.value[0]?.id || "";
  }
}

async function fetchSongs() {
  loading.value = true;
  try {
    const { data } = await http({
      url: "/api/public/songs",
      method: "get",
      params: {
        page: 1,
        limit: 150,
        keyword: isSingerDetail.value ? targetSingerName.value : undefined,
        sort: "hot",
      },
    });
    buildSingers(data?.data?.list || []);
  } finally {
    loading.value = false;
  }
}

async function selectSinger(id, options = {}) {
  activeSingerId.value = id;
  if (options.scroll) {
    await nextTick();
    worksPanelRef.value?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

function playSinger(singer) {
  if (!singer?.songs?.length) return;
  setPlaylist(singer.songs, { keepCurrent: false });
  playTrack(singer.songs[0], singer.songs);
}

function playSong(song, list) {
  playTrack(song, list);
}

function goArtists() {
  router.push("/artists");
}

function goSong(id) {
  const song = selectedSinger.value?.songs?.find((item) => Number(item?.id || 0) === Number(id || 0));
  if (song?.yinleshipin) {
    syncCurrentTrack(song, selectedSinger.value?.songs || [], { autoplay: false });
  }
  router.push(`/song/${id}`);
}

watch([keyword, targetSingerName], async () => {
  await fetchSongs();
  await nextTick();
  if (isSingerDetail.value) {
    worksPanelRef.value?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}, { immediate: true });

watch(activeStyle, () => {
  if (isSingerDetail.value) return;
  if (!filteredSingers.value.find((item) => item.id === activeSingerId.value)) {
    activeSingerId.value = filteredSingers.value[0]?.id || singers.value[0]?.id || "";
  }
});
</script>

<style scoped>
.artists-page {
  padding: 22px 0 28px;
  display: grid;
  gap: 22px;
}

.hero-panel,
.rank-panel,
.works-panel,
.singer-card {
  border: 1px solid rgba(190, 214, 229, 0.8);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 16px 36px rgba(29, 71, 105, 0.08);
}

.hero-panel {
  padding: 28px;
  display: grid;
  grid-template-columns: 1.2fr 340px;
  gap: 24px;
  background:
    radial-gradient(circle at right top, rgba(79, 180, 255, 0.16), transparent 34%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.98), rgba(243, 250, 255, 0.96));
}

.detail-hero {
  grid-template-columns: 1fr 300px;
}

.eyebrow {
  display: inline-flex;
  height: 28px;
  padding: 0 14px;
  border-radius: 999px;
  align-items: center;
  color: #0f5e8b;
  background: rgba(79, 180, 255, 0.14);
  font-size: 13px;
  font-weight: 700;
}

.hero-main h1 {
  margin: 16px 0 12px;
  color: #11324a;
  font-size: 44px;
}

.summary {
  max-width: 680px;
  color: #5d7282;
  line-height: 1.8;
}

.hero-stats {
  margin-top: 20px;
  display: flex;
  gap: 18px;
  flex-wrap: wrap;
}

.hero-stats div {
  min-width: 110px;
  padding: 14px 16px;
  border-radius: 18px;
  background: #eef7fb;
}

.hero-stats strong {
  display: block;
  color: #17374f;
  font-size: 26px;
}

.hero-stats span {
  margin-top: 6px;
  display: block;
  color: #6f8393;
  font-size: 13px;
}

.hero-actions {
  margin-top: 22px;
  display: flex;
  gap: 12px;
}

.hero-actions button,
.ghost {
  height: 40px;
  border: 0;
  border-radius: 999px;
  padding: 0 18px;
  cursor: pointer;
}

.hero-actions .primary {
  color: #fff;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
}

.hero-actions button:not(.primary),
.ghost {
  color: #244055;
  background: #edf5fa;
}

.hero-cover img {
  width: 100%;
  aspect-ratio: 1 / 1;
  object-fit: cover;
  border-radius: 26px;
  box-shadow: 0 22px 42px rgba(40, 87, 120, 0.18);
}

.filter-bar {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.chip {
  height: 34px;
  border: 0;
  border-radius: 999px;
  padding: 0 14px;
  cursor: pointer;
  color: #476071;
  background: rgba(255, 255, 255, 0.8);
}

.chip.active {
  color: #fff;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
}

.layout-grid {
  display: grid;
  grid-template-columns: 1fr 280px;
  gap: 18px;
}

.singer-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.singer-card {
  padding: 14px;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.singer-card.active,
.singer-card:hover {
  transform: translateY(-3px);
  border-color: #6cbcf3;
  box-shadow: 0 18px 34px rgba(41, 103, 145, 0.14);
}

.singer-card img {
  width: 100%;
  aspect-ratio: 1 / 1;
  object-fit: cover;
  border-radius: 18px;
}

.card-body {
  margin-top: 12px;
}

.card-body strong {
  color: #17374f;
  font-size: 18px;
}

.card-body p {
  margin-top: 6px;
  color: #6f8393;
  font-size: 13px;
}

.card-body span {
  margin-top: 8px;
  display: inline-flex;
  color: #0f5e8b;
  font-size: 12px;
}

.rank-panel,
.works-panel {
  padding: 20px 22px;
}

.detail-works {
  padding: 24px 28px;
}

.section-head h3 {
  margin: 0;
  color: #163850;
  font-size: 24px;
}

.section-head p {
  margin: 8px 0 0;
  color: #6c8090;
}

.rank-list,
.work-list {
  margin-top: 18px;
  display: grid;
  gap: 12px;
}

.rank-row {
  display: grid;
  grid-template-columns: 34px 1fr;
  gap: 12px;
  align-items: center;
  padding: 12px;
  border-radius: 18px;
  background: #f6fbfe;
  cursor: pointer;
}

.index {
  width: 34px;
  height: 34px;
  border-radius: 12px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
  font-weight: 700;
}

.rank-main strong,
.work-main strong {
  color: #17374f;
}

.rank-main p,
.work-main p {
  margin-top: 6px;
  color: #7a8e9e;
  font-size: 13px;
}

.work-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 120px 160px;
  gap: 16px;
  align-items: center;
  padding: 14px 0;
  border-bottom: 1px solid #e7f0f5;
}

.work-row:last-child {
  border-bottom: 0;
}

.work-main {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
}

.work-main img {
  width: 56px;
  height: 56px;
  object-fit: cover;
  border-radius: 14px;
}

.work-metric {
  color: #6c8090;
  font-size: 13px;
}

.work-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.empty-panel {
  padding: 36px;
  border: 1px solid rgba(190, 214, 229, 0.8);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.94);
  text-align: center;
}

.empty-panel h3 {
  margin: 0;
  color: #163850;
  font-size: 24px;
}

.empty-panel p {
  margin: 12px 0 20px;
  color: #6c8090;
}

.empty-panel button {
  height: 40px;
  border: 0;
  border-radius: 999px;
  padding: 0 18px;
  color: #fff;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
  cursor: pointer;
}

@media (max-width: 1100px) {
  .hero-panel,
  .layout-grid {
    grid-template-columns: 1fr;
  }

  .singer-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .hero-main h1 {
    font-size: 34px;
  }

  .singer-grid {
    grid-template-columns: 1fr;
  }

  .work-row {
    grid-template-columns: 1fr;
  }

  .work-actions {
    justify-content: flex-start;
  }
}
</style>
