<template>
  <section class="discover">
    <section class="hero" @mouseenter="stopTimer" @mouseleave="startTimer">
      <button class="arrow left" @click="prevBanner">&lt;</button>
      <div class="hero-main">
        <div class="banner-card" :style="heroStyle" @click="openBanner">
          <div class="banner-mask">
            <p class="mini">{{ bannerTitle }}</p>
            <h2>{{ bannerSubtitle }}</h2>
            <p class="desc">{{ bannerDesc }}</p>
            <button class="play-btn" @click.stop="playFromBanner">{{ bannerActionText }}</button>
          </div>
        </div>
      </div>
      <button class="arrow right" @click="nextBanner">&gt;</button>
      <div class="dots">
        <button
          v-for="(item, index) in banners"
          :key="item.id || item.name || index"
          :class="{ active: bannerIndex === index }"
          @click="bannerIndex = index"
        />
      </div>
    </section>

    <section class="content">
      <div class="left">
        <header class="hot-head">
          <h3>{{ T.hotRecommend }}</h3>
          <div class="tabs">
            <button :class="{ active: !query.category }" @click="switchCategory('')">{{ T.all }}</button>
            <button
              v-for="item in categories"
              :key="item.name"
              :class="{ active: query.category === item.name }"
              @click="switchCategory(item.name)"
            >
              {{ item.name }}
            </button>
          </div>
          <select v-model="query.sort" @change="reloadData(1)">
            <option value="hot">{{ T.sortHot }}</option>
            <option value="recommend">{{ T.sortRecommend }}</option>
            <option value="latest">{{ T.sortLatest }}</option>
          </select>
        </header>

        <div class="song-grid">
          <article
            v-for="song in songs"
            :key="song.id"
            class="song-card"
            :class="{ active: Number(song.id) === linkedSongId }"
          >
            <div class="pic-wrap" @click="goDetail(song)">
              <img :src="coverUrl(song.shipinfengmian)" alt="cover" />
              <span class="plays">{{ T.heatCount }} {{ heatValue(song) }}</span>
            </div>
            <h4 @click="goDetail(song)">{{ song.yinlemingcheng }}</h4>
            <p>{{ song.yonghuxingming || T.unknownArtist }}</p>
            <div class="ops">
              <button @click="play(song)">{{ T.play }}</button>
              <button class="ghost" @click="goDetail(song)">{{ T.detail }}</button>
              <button
                class="queue-icon"
                type="button"
                :title="T.queueNext"
                :aria-label="T.queueNext"
                :disabled="!song.yinleshipin"
                @click.stop="queueNext(song)"
              >
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M4 6h10M4 12h10M4 18h7" />
                  <path d="M18 15v6M15 18h6" />
                </svg>
              </button>
            </div>
          </article>
        </div>

        <div class="pager">
          <button :disabled="page <= 1" @click="reloadData(page - 1)">{{ T.prevPage }}</button>
          <span>{{ T.pagePrefix }} {{ page }} / {{ totalPage || 1 }} {{ T.pageSuffix }}</span>
          <button :disabled="page >= totalPage" @click="reloadData(page + 1)">{{ T.nextPage }}</button>
        </div>

        <section class="article-section" v-if="articleList.length">
          <div class="article-head">
            <div>
              <span class="section-kicker">Music News</span>
              <h3>{{ T.articleTitle }}</h3>
            </div>
            <p>精选平台动态、原创音乐资讯与创作故事</p>
          </div>
          <div class="article-grid">
            <article
              v-for="item in articleList"
              :key="item.id"
              class="article-card"
              role="button"
              tabindex="0"
              @click="goArticle(item.id)"
              @keydown.enter.prevent="goArticle(item.id)"
              @keydown.space.prevent="goArticle(item.id)"
            >
              <div class="article-cover">
                <img v-if="item.picture" :src="articleCoverUrl(item.picture)" alt="音乐资讯封面" />
                <span v-else>资讯</span>
              </div>
              <div class="article-body">
                <div class="article-meta">
                  <span>音乐资讯</span>
                  <time>{{ formatArticleDate(item.addtime) }}</time>
                </div>
                <strong>{{ item.title || "未命名资讯" }}</strong>
                <p>{{ articleSummary(item) }}</p>
                <span class="read-more">阅读全文</span>
              </div>
            </article>
          </div>
        </section>
      </div>

      <aside class="right">
        <div class="login-box" :class="{ logged: isLoggedIn }">
          <div class="login-status">
            <span class="status-dot" :class="{ online: isLoggedIn }"></span>
            <span>{{ loginPanelStatus }}</span>
          </div>
          <strong class="login-title">{{ loginPanelTitle }}</strong>
          <p>{{ loginPanelDesc }}</p>
          <button @click="handleLoginBoxAction">{{ loginPanelActionText }}</button>
        </div>
        <div class="singer-box" :class="{ hoverable: singerPool.length > singerList.length }">
          <div class="line">
            <h4>{{ T.signedSinger }}</h4>
            <button
              class="refresh-singers"
              type="button"
              :aria-label="T.refreshSinger"
              :title="T.refreshSinger"
              :disabled="refreshingSingers || singerPool.length <= singerList.length"
              @click="refreshSingers"
            >
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M20.5 5.5v5.8h-5.8l2.23-2.23a6.8 6.8 0 1 0 1.6 7.1l2.06.93a9 9 0 1 1-2.12-9.66z"
                  fill="currentColor"
                />
              </svg>
            </button>
          </div>
          <div class="singer-list">
            <article
              v-for="item in singerList"
              :key="item.name + item.cover"
              class="singer-item"
              role="button"
              tabindex="0"
              @click="goSinger(item)"
              @keydown.enter.prevent="goSinger(item)"
              @keydown.space.prevent="goSinger(item)"
            >
              <img :src="coverUrl(item.cover)" alt="singer" />
              <div>
                <strong>{{ item.name }}</strong>
              </div>
            </article>
          </div>
        </div>
      </aside>
    </section>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage } from "element-plus";

import base from "@/utils/base";
import http from "@/utils/http";
import storage from "@/utils/storage";
import { clearAuthStorage, isFrontGuestMode, readAuthState } from "@/utils/auth";
import { buildPlaybackQueue, playTrack, playerState, queueNextTrack, syncCurrentTrack } from "@/store/playerStore";

const T = {
  hotRecommend: "热门推荐",
  all: "全部",
  sortHot: "最热",
  sortRecommend: "推荐",
  sortLatest: "最新",
  heatCount: "热度",
  unknownArtist: "未知歌手",
  play: "播放",
  detail: "详情",
  prevPage: "上一页",
  nextPage: "下一页",
  pagePrefix: "第",
  pageSuffix: "页",
  loginDesc: "登录后可收藏你喜欢的歌曲、发表评论并进入创作者中心。",
  openMyMusic: "进入我的音乐",
  loginNow: "立即登录",
  signedSinger: "入驻歌手",
  refreshSinger: "刷新歌手",
  bannerFallbackTitle: "首页轮播",
  bannerFallbackSubtitle: "原创音乐分享平台",
  bannerFallbackDesc: "展示优秀原创作品，支持浏览、收藏、点赞与发布。",
  bannerPlay: "立即播放",
  bannerOpen: "查看内容",
  originalArtist: "原创音乐人",
  articleTitle: "音乐资讯",
  articleEmpty: "暂无简介",
  bannerOpenSong: "进入歌曲",
};
T.guestStatus = "未登录";
T.userStatus = "已登录用户";
T.adminStatus = "已登录管理员";
T.guestTitle = "登录后解锁更多互动";
T.userGreeting = "欢迎回来，";
T.adminGreeting = "当前已使用管理员账号：";
T.userDesc = "你已登录，可以继续收藏歌曲、发表评论，并进入创作者中心管理作品。";
T.adminDesc = "你当前使用的是管理员账号，可以继续浏览前台内容，或直接返回后台工作台。";
T.openWorkbench = "进入后台工作台";
T.adminIdentity = "管理员";
T.userIdentity = "用户";
T.queueNext = "\u4e0b\u4e00\u9996\u64ad\u653e";
T.queuedNext = "\u5df2\u6dfb\u52a0\u5230\u4e0b\u4e00\u9996";
T.queueNeedAudio = "\u8be5\u4f5c\u54c1\u6682\u65e0\u53ef\u64ad\u653e\u6587\u4ef6";
T.articleTitle = "音乐资讯";
T.articleEmpty = "暂无简介";

const route = useRoute();
const router = useRouter();
const baseUrl = base.get().url;

const categories = ref([]);
const songs = ref([]);
const banners = ref([]);
const singerList = ref([]);
const singerPool = ref([]);
const articleList = ref([]);
const bannerIndex = ref(0);
const page = ref(1);
const totalPage = ref(1);
const refreshingSingers = ref(false);
const authState = reactive({
  token: "",
  sessionTable: "",
  adminName: "",
});

const query = reactive({
  keyword: "",
  category: "",
  sort: "hot",
});

let timer = null;
let singerOffset = 0;

const token = computed(() => authState.token);
const isLoggedIn = computed(() => !isFrontGuestMode() && !!authState.token && !!authState.sessionTable);
const isAdminLoggedIn = computed(() => authState.sessionTable === "admins");
const currentIdentityName = computed(() => authState.adminName || (isAdminLoggedIn.value ? T.adminIdentity : T.userIdentity));
const loginPanelStatus = computed(() => {
  if (!isLoggedIn.value) return T.guestStatus;
  return isAdminLoggedIn.value ? T.adminStatus : T.userStatus;
});
const loginPanelTitle = computed(() => {
  if (!isLoggedIn.value) return T.guestTitle;
  return isAdminLoggedIn.value
    ? `${T.adminGreeting}${currentIdentityName.value}`
    : `${T.userGreeting}${currentIdentityName.value}`;
});
const loginPanelDesc = computed(() => {
  if (!isLoggedIn.value) return T.loginDesc;
  return isAdminLoggedIn.value ? T.adminDesc : T.userDesc;
});
const loginPanelActionText = computed(() => {
  if (!isLoggedIn.value) return T.loginNow;
  return isAdminLoggedIn.value ? T.openWorkbench : T.openMyMusic;
});
const currentBanner = computed(() => banners.value[bannerIndex.value] || null);
const fallbackBannerSong = computed(() => songs.value.length ? songs.value[bannerIndex.value % songs.value.length] : null);
const currentBannerSong = computed(() =>
  currentBanner.value?.yinleshipin ? currentBanner.value : fallbackBannerSong.value
);
const linkedSongId = computed(() => Number(currentBannerSong.value?.id || -1));
const heroStyle = computed(() => {
  const cover = bannerImage(currentBanner.value);
  return {
    backgroundImage: cover
      ? `linear-gradient(90deg, rgba(35,0,0,.55), rgba(35,0,0,.22)), url(${cover})`
      : "linear-gradient(120deg,#952020,#3f0909)",
  };
});
const bannerTitle = computed(() => currentBanner.value?.yonghuxingming || currentBanner.value?.name || T.bannerFallbackTitle);
const bannerSubtitle = computed(() => currentBanner.value?.yinlemingcheng || currentBanner.value?.name || T.bannerFallbackSubtitle);
const bannerDesc = computed(() => currentBanner.value?.jianjie || T.bannerFallbackDesc);
const bannerActionText = computed(() => (currentBannerSong.value?.yinleshipin ? T.bannerPlay : T.bannerOpenSong));

function coverUrl(value) {
  return `${baseUrl}${value || ""}`;
}

function heatValue(song) {
  return Number(song?.heatScore ?? song?.clicknum ?? 0);
}

function articleCoverUrl(value) {
  const [first] = String(value || "").split(",").filter(Boolean);
  if (!first) return "";
  return first.startsWith("http") ? first : `${baseUrl}${first}`;
}

function stripHtml(value) {
  return String(value || "")
    .replace(/<[^>]*>/g, "")
    .replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function articleSummary(item) {
  const text = stripHtml(item?.introduction || item?.content || T.articleEmpty);
  return text.length > 86 ? `${text.slice(0, 86)}...` : text;
}

function formatArticleDate(value) {
  if (!value) return "最新发布";
  return String(value).slice(0, 10);
}

function bannerImage(item) {
  if (!item) return "";
  if (item.shipinfengmian) return `${baseUrl}${item.shipinfengmian}`;
  if (item.value) return `${baseUrl}${String(item.value).split(",").filter(Boolean)[0] || ""}`;
  return "";
}

function uniqueSingers(list = []) {
  const seen = new Set();
  return (list || []).filter((item) => {
    const key = `${item?.name || ""}|${item?.cover || ""}|${item?.category || ""}`;
    if (!key.trim() || seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function pickSingerWindow(pool, offset = 0, size = 6) {
  const list = uniqueSingers(pool);
  if (list.length <= size) return list.slice(0, size);
  const start = ((offset % list.length) + list.length) % list.length;
  const result = [];
  for (let i = 0; i < Math.min(size, list.length); i += 1) {
    result.push(list[(start + i) % list.length]);
  }
  return result;
}

function goDetail(songOrId) {
  const nextSong = typeof songOrId === "object" ? songOrId : null;
  const nextId = Number(nextSong?.id || songOrId || 0);
  if (!nextId) return;

  try {
    if (nextSong?.yinleshipin) {
      syncCurrentTrack(nextSong, buildLinkedPlaylist(nextSong), { autoplay: playerState.playing });
    }
  } catch (error) {
    console.warn("Failed to sync player before opening song detail.", error);
  }

  router.push(`/song/${nextId}`);
}

function goArticle(id) {
  if (!id) return;
  router.push({ name: "articleDetail", params: { id } });
}

function goSinger(item) {
  const singerName = String(item?.name || "").trim();
  if (!singerName) {
    router.push("/artists");
    return;
  }
  router.push({ name: "artistDetail", params: { name: singerName } });
}

function goCreator() {
  if (!token.value) {
    router.push({ path: "/login", query: { redirect: "/creator" } });
    return;
  }
  router.push("/creator");
}

function refreshAuthState() {
  if (isFrontGuestMode()) {
    clearAuthStorage();
  }
  const nextAuthState = readAuthState();
  authState.token = nextAuthState.token;
  authState.sessionTable = nextAuthState.sessionTable;
  authState.adminName = nextAuthState.adminName;
}

function handleLoginBoxAction() {
  refreshAuthState();
  if (!isLoggedIn.value) {
    router.push({ path: "/login", query: { redirect: "/creator" } });
    return;
  }
  if (isAdminLoggedIn.value) {
    router.push("/index");
    return;
  }
  goCreator();
}

function buildLinkedPlaylist(firstSong) {
  return buildPlaybackQueue(firstSong, [...banners.value, ...songs.value]);
}

function play(song) {
  playTrack(song, buildLinkedPlaylist(song));
}

function queueNext(song) {
  if (!song?.yinleshipin) {
    ElMessage.warning(T.queueNeedAudio);
    return;
  }
  queueNextTrack(song);
  ElMessage.success(T.queuedNext);
}

function playFromBanner() {
  if (!currentBannerSong.value) return;
  if (currentBannerSong.value.yinleshipin) {
    playTrack(currentBannerSong.value, buildLinkedPlaylist(currentBannerSong.value));
    return;
  }
}

function openBanner() {
  if (currentBannerSong.value?.id) {
    goDetail(currentBannerSong.value);
  }
}

function switchCategory(name) {
  query.category = name;
  reloadData(1);
}

function nextBanner() {
  if (!banners.value.length) return;
  bannerIndex.value = (bannerIndex.value + 1) % banners.value.length;
}

function prevBanner() {
  if (!banners.value.length) return;
  bannerIndex.value = (bannerIndex.value + banners.value.length - 1) % banners.value.length;
}

function startTimer() {
  stopTimer();
  timer = window.setInterval(() => {
    nextBanner();
  }, 4500);
}

function stopTimer() {
  if (!timer) return;
  window.clearInterval(timer);
  timer = null;
}

async function fetchHomePanel() {
  const { data } = await http({
    url: "/api/public/home",
    method: "get",
    params: {
      keyword: query.keyword || undefined,
      category: query.category || undefined,
      sort: query.sort,
    },
  });
  const homeData = data?.data || {};
  categories.value = homeData.categories || [];
  banners.value = homeData.banners || [];
  singerPool.value = uniqueSingers(homeData.singers || []);
  singerOffset = 0;
  singerList.value = pickSingerWindow(singerPool.value, singerOffset);
  articleList.value = homeData.articleList || [];
  if (bannerIndex.value >= banners.value.length) {
    bannerIndex.value = 0;
  }
}

async function refreshSingers() {
  if (refreshingSingers.value || singerPool.value.length <= singerList.value.length) return;
  refreshingSingers.value = true;
  try {
    singerOffset += singerList.value.length || 6;
    singerList.value = pickSingerWindow(singerPool.value, singerOffset);
  } finally {
    window.setTimeout(() => {
      refreshingSingers.value = false;
    }, 180);
  }
}

async function fetchSongPage(nextPage = 1) {
  const { data } = await http({
    url: "/api/public/songs",
    method: "get",
    params: {
      page: nextPage,
      limit: 8,
      keyword: query.keyword || undefined,
      category: query.category || undefined,
      sort: query.sort,
    },
  });
  const pageData = data?.data || {};
  songs.value = pageData.list || [];
  page.value = Number(pageData.currPage || nextPage || 1);
  totalPage.value = Number(pageData.totalPage || 1);
}

async function reloadData(nextPage = 1) {
  await Promise.all([fetchHomePanel(), fetchSongPage(nextPage)]);
}

watch(
  () => route.query.keyword,
  (value) => {
    refreshAuthState();
    query.keyword = value ? String(value) : "";
    reloadData(1);
  },
  { immediate: true }
);

onMounted(() => {
  refreshAuthState();
  startTimer();
  window.addEventListener("storage", refreshAuthState);
  window.addEventListener("focus", refreshAuthState);
  window.addEventListener("auth-changed", refreshAuthState);
});

onUnmounted(() => {
  stopTimer();
  window.removeEventListener("storage", refreshAuthState);
  window.removeEventListener("focus", refreshAuthState);
  window.removeEventListener("auth-changed", refreshAuthState);
});
</script>

<style scoped>
.discover {
  padding-bottom: 20px;
}

.hero {
  position: relative;
  margin-top: 2px;
}

.hero-main {
  height: 284px;
  background: linear-gradient(120deg, #7bc4f2, #4f95ce);
  display: flex;
  align-items: center;
  justify-content: center;
  border-left: 1px solid #d3d3d3;
  border-right: 1px solid #d3d3d3;
}

.banner-card {
  margin: 22px auto;
  width: min(980px, calc(100% - 120px));
  height: 240px;
  position: relative;
  cursor: pointer;
  border-radius: 4px;
  overflow: hidden;
  box-shadow: 0 16px 34px rgba(0, 0, 0, 0.35);
  background-size: cover;
  background-position: center;
}

.banner-mask {
  position: absolute;
  inset: 0;
  padding: 24px 26px;
  color: #fff;
  background: linear-gradient(90deg, rgba(14, 66, 103, 0.58), rgba(14, 66, 103, 0.08) 68%);
}

.mini {
  font-size: 14px;
  opacity: 0.85;
}

.banner-mask h2 {
  margin-top: 10px;
  font-size: 42px;
  line-height: 1.12;
}

.desc {
  margin-top: 10px;
  width: min(420px, 92%);
  line-height: 1.6;
  opacity: 0.9;
}

.play-btn {
  margin-top: 18px;
  height: 38px;
  border: 0;
  border-radius: 19px;
  background: linear-gradient(90deg, #66c2ff, #2f86d1);
  color: #fff;
  font-size: 14px;
  padding: 0 20px;
  cursor: pointer;
}

.arrow {
  position: absolute;
  top: 50%;
  width: 54px;
  height: 90px;
  margin-top: -45px;
  border: 0;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.72);
  background: transparent;
  font-size: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
  transition: all 0.2s ease;
}

.arrow:hover {
  color: #fff;
  background: rgba(0, 0, 0, 0.12);
}

.arrow.left {
  left: 10px;
}

.arrow.right {
  right: 10px;
}

.dots {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 10px;
  display: flex;
  justify-content: center;
  gap: 8px;
}

.dots button {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  border: 0;
  background: rgba(255, 255, 255, 0.54);
  cursor: pointer;
}

.dots button.active {
  background: #4fb4ff;
}

.content {
  border: 1px solid #d3d3d3;
  border-top: 0;
  background: #fff;
  display: grid;
  grid-template-columns: 1fr 254px;
}

.left {
  padding: 20px 26px 24px;
}

.hot-head,
.article-head {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 16px;
  border-bottom: 2px solid #5aa7de;
  padding-bottom: 8px;
}

.hot-head h3,
.article-head h3 {
  font-size: 30px;
  color: #333;
}

.tabs {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  white-space: nowrap;
}

.tabs button {
  border: 0;
  background: transparent;
  color: #666;
  cursor: pointer;
}

.tabs button.active {
  color: #2f86d1;
  font-weight: 700;
}

select {
  height: 30px;
  border: 1px solid #d2d2d2;
  border-radius: 3px;
  padding: 0 8px;
  color: #555;
}

.song-grid {
  margin-top: 16px;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.song-card {
  border: 1px solid #ececec;
  border-radius: 6px;
  padding: 9px;
}

.song-card.active {
  border-color: #5aa7de;
  box-shadow: 0 0 0 1px rgba(90, 167, 222, 0.24);
}

.pic-wrap {
  position: relative;
  cursor: pointer;
}

.pic-wrap img {
  width: 100%;
  height: 150px;
  border-radius: 4px;
  object-fit: cover;
}

.plays {
  position: absolute;
  right: 8px;
  bottom: 8px;
  font-size: 12px;
  color: #fff;
  background: rgba(0, 0, 0, 0.6);
  border-radius: 12px;
  padding: 2px 8px;
}

.song-card h4 {
  margin-top: 8px;
  font-size: 15px;
  color: #111;
  cursor: pointer;
}

.song-card p {
  margin-top: 4px;
  font-size: 13px;
  color: #666;
}

.ops {
  margin-top: 8px;
  position: relative;
  display: flex;
  gap: 6px;
}

.ops button {
  flex: 1;
  height: 28px;
  border: 0;
  border-radius: 14px;
  background: linear-gradient(120deg, #66c2ff, #2f86d1);
  color: #fff;
  cursor: pointer;
}

.ops .queue-icon {
  position: absolute;
  right: calc(25% - 16px);
  bottom: 34px;
  width: 32px;
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #2f86d1;
  background: #edf7fd;
  border: 1px solid rgba(90, 167, 222, 0.32);
  box-shadow: 0 8px 18px rgba(47, 134, 209, 0.18);
  opacity: 0;
  pointer-events: none;
  transform: translateY(4px);
  transition: opacity 0.18s ease, transform 0.18s ease, background 0.18s ease;
}

.song-card:hover .queue-icon,
.song-card:focus-within .queue-icon {
  opacity: 1;
  pointer-events: auto;
  transform: translateY(0);
}

.queue-icon svg {
  width: 17px;
  height: 17px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.queue-icon:disabled {
  cursor: not-allowed;
  opacity: 0.45;
}

.song-card:hover .queue-icon:disabled,
.song-card:focus-within .queue-icon:disabled {
  opacity: 0.45;
}

.ops button.ghost {
  background: #f2f2f2;
  color: #444;
}

.pager {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-top: 20px;
}

.pager button {
  height: 30px;
  padding: 0 12px;
  border: 0;
  border-radius: 15px;
  background: #f2f2f2;
  color: #333;
  cursor: pointer;
}

.pager button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pager span {
  color: #666;
  font-size: 13px;
}

.article-section {
  margin-top: 26px;
  padding-top: 16px;
  border-top: 1px solid #e6edf5;
  border-right: 0;
  border-bottom: 0;
  border-left: 0;
  border-radius: 8px;
  background: transparent;
}

.article-head {
  grid-template-columns: minmax(0, 1fr) auto;
  border-bottom: 0;
  padding-bottom: 0;
}

.section-kicker {
  display: inline-flex;
  margin-bottom: 2px;
  color: #2563eb;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0;
}

.article-head p {
  margin: 0;
  color: #64748b;
  font-size: 13px;
  line-height: 1.5;
}

.article-grid {
  margin-top: 12px;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.article-card {
  display: grid;
  grid-template-columns: 96px minmax(0, 1fr);
  min-height: 96px;
  border: 1px solid #ececec;
  border-radius: 6px;
  overflow: hidden;
  background: #fff;
  cursor: pointer;
  transition: border-color 0.18s ease, background 0.18s ease, transform 0.18s ease;
}

.article-card:hover,
.article-card:focus-visible {
  border-color: #9dcced;
  background: #f8fbff;
  outline: none;
  transform: translateY(-1px);
}

.article-cover {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 96px;
  color: #94a3b8;
  font-size: 14px;
  font-weight: 700;
  background: #eaf3fb;
}

.article-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.article-body {
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 10px 12px;
}

.article-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 5px;
  color: #64748b;
  font-size: 11px;
}

.article-meta span {
  color: #2563eb;
  font-weight: 700;
}

.article-body strong {
  display: block;
  overflow: hidden;
  color: #172033;
  font-size: 14px;
  line-height: 1.35;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.article-body p {
  display: -webkit-box;
  margin-top: 5px;
  overflow: hidden;
  color: #64748b;
  font-size: 12px;
  line-height: 1.45;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 1;
}

.read-more {
  margin-top: auto;
  padding-top: 6px;
  color: #2563eb;
  font-size: 12px;
  font-weight: 700;
}

.right {
  border-left: 1px solid #e5e5e5;
}

.login-box {
  padding: 22px 18px;
  border-bottom: 1px solid #e5e5e5;
  background: #fafafa;
}

.login-box.logged {
  background: linear-gradient(180deg, #f7fbff, #eff6ff);
}

.login-status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: #6b7a8d;
  font-size: 12px;
  font-weight: 600;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #cbd5e1;
}

.status-dot.online {
  background: #34c38f;
  box-shadow: 0 0 0 5px rgba(52, 195, 143, 0.16);
}

.login-title {
  display: block;
  margin-top: 10px;
  color: #223247;
  font-size: 18px;
}

.login-box p {
  margin-top: 8px;
  color: #555;
  line-height: 1.7;
  font-size: 13px;
}

.login-box button {
  margin-top: 12px;
  width: 100%;
  height: 34px;
  border-radius: 4px;
  border: 0;
  color: #fff;
  background: linear-gradient(180deg, #66c2ff, #2f86d1);
  cursor: pointer;
}

.singer-box {
  padding: 16px;
}

.line {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.line h4 {
  font-size: 16px;
  color: #333;
}

.refresh-singers {
  width: 32px;
  height: 32px;
  border: 0;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #5b6f83;
  background: rgba(79, 180, 255, 0.12);
  cursor: pointer;
  opacity: 0;
  pointer-events: none;
  transform: translateY(-2px);
  transition: opacity 0.18s ease, transform 0.18s ease, background 0.18s ease, color 0.18s ease;
}

.singer-box:hover .refresh-singers,
.singer-box:focus-within .refresh-singers {
  opacity: 1;
  pointer-events: auto;
  transform: translateY(0);
}

.refresh-singers svg {
  width: 18px;
  height: 18px;
  display: block;
  fill: currentColor;
}

.refresh-singers:hover:not(:disabled) {
  color: #2f86d1;
  background: rgba(79, 180, 255, 0.2);
}

.refresh-singers:disabled {
  cursor: not-allowed;
  opacity: 0;
  pointer-events: none;
}

.singer-box:not(.hoverable) .refresh-singers {
  display: none;
}

.singer-list {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.singer-list article {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  border-radius: 6px;
  background: #fafafa;
}

.singer-item {
  cursor: pointer;
  transition: background 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease;
}

.singer-item:hover,
.singer-item:focus-visible {
  background: #eef7fb;
  box-shadow: 0 8px 18px rgba(47, 134, 209, 0.12);
  outline: none;
  transform: translateX(2px);
}

.singer-list img {
  width: 56px;
  height: 56px;
  border-radius: 4px;
  object-fit: cover;
}

.singer-list strong {
  display: block;
  font-size: 14px;
  line-height: 1.4;
  color: #222;
}

@media (max-width: 1200px) {
  .hero-main {
    height: auto;
    min-height: 280px;
  }

  .content {
    grid-template-columns: 1fr;
  }

  .right {
    border-left: 0;
    border-top: 1px solid #e5e5e5;
  }
}

@media (max-width: 860px) {
  .song-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .article-grid,
  .article-card {
    grid-template-columns: 1fr;
  }

  .hot-head,
  .article-head {
    grid-template-columns: 1fr;
    gap: 10px;
  }
}

@media (max-width: 560px) {
  .banner-mask h2 {
    font-size: 28px;
  }

  .song-grid,
  .article-grid {
    grid-template-columns: 1fr;
  }

  .article-cover {
    width: 100%;
    height: 128px;
  }
}
</style>
