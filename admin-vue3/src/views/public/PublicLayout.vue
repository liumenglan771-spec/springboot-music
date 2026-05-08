<template>
  <div class="public-shell" :class="{ immersive: isSongDetail, 'login-modal-open': showLoginModal }">
    <header v-if="!isSongDetail" class="header-wrap">
      <div class="topbar">
        <div class="left">
          <div class="brand">
            <span class="logo">{{ T.logo }}</span>
            <span class="title">{{ T.brand }}</span>
          </div>
          <nav class="main-nav">
            <RouterLink to="/discover">{{ T.navDiscover }}</RouterLink>
            <RouterLink class="my-music-link" :class="{ 'has-notify': notificationCount }" to="/creator">
              <span>{{ T.navMyMusic }}</span>
              <span v-if="notificationCount" class="nav-notify-badge">{{ notificationCountText }}</span>
            </RouterLink>
          </nav>
        </div>
        <div class="right">
          <input
            v-model.trim="keyword"
            class="search"
            type="text"
            :placeholder="T.searchPlaceholder"
            @keyup.enter="doSearch"
          />
          <button class="pill" @click="doSearch">{{ T.search }}</button>
          <button v-if="!isLoggedIn" class="pill strong" @click="goLogin">{{ T.login }}</button>
          <button v-else-if="isAdminLoggedIn" class="pill strong" @click="goAdminWorkbench">{{ T.workbench }}</button>
          <button v-else class="pill" @click="logout">{{ T.logout }}</button>
        </div>
      </div>
      <div class="subbar">
        <div class="sub-content">
          <RouterLink to="/discover">{{ T.subRecommend }}</RouterLink>
          <RouterLink to="/playlists">{{ T.subPlaylist }}</RouterLink>
          <RouterLink to="/artists">{{ T.subSinger }}</RouterLink>
        </div>
      </div>
    </header>

    <header v-else class="detail-head">
      <div class="detail-actions">
        <button class="glass icon-btn" :aria-label="T.backDiscover" @click="goBackFromDetail">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M7 10l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
        </button>
        <button class="glass icon-btn" :aria-label="T.expand" @click="toggleFullscreen">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M8 4H4v4M16 4h4v4M8 20H4v-4M20 20h-4v-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
        </button>
      </div>
    </header>

    <main class="main-wrap" :class="{ detail: isSongDetail }">
      <RouterView />
    </main>

    <Teleport to="body">
      <section v-if="showLoginModal" class="front-login-overlay" @click.self="closeLoginModal">
        <LoginPanel
          embedded
          show-close
          :redirect="route.fullPath"
          @success="handleLoginSuccess"
          @register="handleLoginRegister"
          @close="closeLoginModal"
        />
      </section>
    </Teleport>

    <section v-if="showCommentOverlay" class="comment-overlay" @click.self="closeCommentOverlay">
      <div class="comment-sheet">
        <button class="comment-back-btn" type="button" :aria-label="T.backComment" @click="closeCommentOverlay">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M7 10l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
        </button>

        <header class="comment-header">
          <strong>{{ T.allComments }}</strong>
          <span>{{ commentTotal }}</span>
        </header>

        <div class="comment-list" v-loading="commentLoading">
          <article v-for="item in commentItems" :key="item.id" class="comment-row">
            <img class="comment-avatar" :src="item.avatar" alt="avatar" />
            <div class="comment-main">
              <div class="comment-user">{{ item.nickname }}</div>
              <p class="comment-content">{{ item.content }}</p>
              <blockquote v-if="item.reply" class="comment-reply">@{{ item.nickname }}: {{ item.reply }}</blockquote>
              <div v-if="item.replies?.length" class="reply-list">
                <div v-for="reply in item.replies" :key="reply.id" class="reply-item">
                  <strong>{{ reply.nickname }}</strong>
                  <span>{{ reply.content }}</span>
                </div>
              </div>
              <div class="comment-time">{{ item.addtime }}</div>
            </div>
            <div class="comment-actions">
              <button
                v-if="item.deletable"
                class="comment-meta-btn"
                type="button"
                @click.stop="deleteOwnComment(item)"
              >
                {{ T.commentDelete }}
              </button>
              <button
                v-else
                class="comment-meta-btn"
                type="button"
                @click.stop="openReportComposer(item)"
              >
                {{ T.commentReport }}
              </button>
              <span class="comment-like-count">{{ item.likeCount }}</span>
              <button class="comment-action" :class="{ active: item.liked }" type="button" :aria-label="T.commentLike" @click.stop="toggleCommentLike(item)">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M8.7 10.5V20H6a2 2 0 0 1-2-2v-5.5a2 2 0 0 1 2-2zm2 9.5V10.9l4.1-5.4a1.4 1.4 0 0 1 2.5 1.1l-.8 3.9h3.2A1.8 1.8 0 0 1 21.5 12l-1.3 6a2.4 2.4 0 0 1-2.3 2z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" />
                </svg>
              </button>
              <button class="comment-action" type="button" :aria-label="T.commentReply" @click.stop="openCommentComposer(item)">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M6 6.5h12a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H10l-4 3v-3H6a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" />
                </svg>
              </button>
            </div>
          </article>
        </div>

        <button class="publish-comment-btn" type="button" @click="openCommentComposer()">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M5.5 12.5v5a1 1 0 0 0 1 1h11a1 1 0 0 0 1-1v-11a1 1 0 0 0-1-1h-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" />
            <path d="M14 5l5 5M10 14l9-9M9 15l-1 4 4-1" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          <span>{{ T.publishComment }}</span>
        </button>

        <div v-if="showCommentComposer" class="comment-composer">
          <div class="composer-head">
            <strong>{{ replyTarget ? `${T.replyTo}${replyTarget.nickname}` : T.publishComment }}</strong>
            <button class="composer-close" type="button" @click="closeCommentComposer">×</button>
          </div>
          <textarea v-model.trim="commentDraft" :placeholder="replyTarget ? T.replyPlaceholder : T.commentPlaceholder" />
          <div class="composer-actions">
            <button type="button" class="composer-btn ghost" @click="closeCommentComposer">{{ T.cancel }}</button>
            <button type="button" class="composer-btn" :disabled="commentSubmitting" @click="submitCommentComposer">
              {{ commentSubmitting ? T.submitting : T.submitNow }}
            </button>
          </div>
        </div>

        <div v-if="showReportComposer" class="comment-composer report-composer">
          <div class="composer-head">
            <strong>{{ T.reportCommentTitle }}</strong>
            <button class="composer-close" type="button" @click="closeReportComposer">×</button>
          </div>
          <textarea v-model.trim="reportDraft" :placeholder="T.reportCommentPlaceholder" />
          <div class="composer-actions">
            <button type="button" class="composer-btn ghost" @click="closeReportComposer">{{ T.cancel }}</button>
            <button type="button" class="composer-btn" :disabled="reportSubmitting" @click="submitReportComposer">
              {{ reportSubmitting ? T.submitting : T.submitNow }}
            </button>
          </div>
        </div>
      </div>
    </section>

    <footer
      ref="playerBarRef"
      class="player-bar"
      :class="{
        clickable: !!playerState.current,
        'detail-player': isSongDetail,
        'detail-player-idle': isSongDetail && detailPlayerHidden,
      }"
      @click="goCurrentSong"
    >
      <div class="player-left" @click.stop="goCurrentSong">
        <img v-if="currentCover" :src="currentCover" class="cover" alt="cover" />
        <div v-else class="cover empty">{{ T.logo }}</div>
        <div class="meta">
          <div class="track-line">
            <span class="name">{{ playerState.current?.yinlemingcheng || T.pickSong }}</span>
            <span v-if="playerState.current?.yonghuxingming" class="separator">-</span>
            <span v-if="playerState.current?.yonghuxingming" class="artist-inline">{{ playerState.current?.yonghuxingming }}</span>
          </div>
          <div v-if="playerState.current" class="track-tools">
            <button class="track-tool" type="button" :aria-label="T.playerComment" @click.stop="openCommentOverlay">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M6 6.5h12a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H10l-4 3v-3H6a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" />
                <path d="M8 10.5h8M8 13.5h5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
              </svg>
            </button>
            <button class="track-tool" type="button" :aria-label="T.playerDownload" @click.stop="downloadCurrentSong">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M12 5v9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
                <path d="M8.5 11.5L12 15l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
                <path d="M5.5 18.5h13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
              </svg>
            </button>
          </div>
        </div>
      </div>

      <div class="player-center" @click.stop>
        <div class="controls">
          <button class="transport-btn" @click="playPrev" :disabled="!canSwitch" :aria-label="T.prev">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M7 6h2v12H7zM10 12l9-6v12z" fill="currentColor" />
            </svg>
          </button>
          <button class="main-play-btn" @click="handleTogglePlay" :disabled="!hasTrack" :aria-label="playerState.playing ? T.pause : T.play">
            <svg v-if="!playerState.playing" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M8 6l10 6-10 6z" fill="currentColor" />
            </svg>
            <svg v-else viewBox="0 0 24 24" aria-hidden="true">
              <path d="M8 6h3v12H8zm5 0h3v12h-3z" fill="currentColor" />
            </svg>
          </button>
          <button class="transport-btn" @click="playNext" :disabled="!canSwitch" :aria-label="T.next">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M15 6h2v12h-2zM5 6l9 6-9 6z" fill="currentColor" />
            </svg>
          </button>
        </div>

        <div class="progress">
          <span>{{ formatTime(playerState.currentTime) }}</span>
          <input
            :value="progressPercent"
            type="range"
            min="0"
            max="100"
            step="0.1"
            @input="seekByPercent"
          />
          <span>{{ formatTime(playerState.duration) }}</span>
        </div>
      </div>

      <div class="player-right" @click.stop>
        <button class="chip-btn" @click="toggleMode">{{ modeText }}</button>
        <button class="chip-btn" @click="goCurrentSong" :disabled="!playerState.current">{{ T.detail }}</button>

        <div class="utility-wrap volume-wrap">
          <button class="utility-btn" :aria-label="T.volume">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4.5 9.5h4l4.7-3.7v12.4L8.5 14.5h-4z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" />
              <path d="M16.2 10.2a3.3 3.3 0 0 1 0 3.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
            </svg>
          </button>
          <div class="volume-panel">
            <div class="volume-slider-shell">
              <input
                v-model="volumePercent"
                class="volume-slider"
                type="range"
                min="0"
                max="100"
                step="1"
                :style="volumeTrackStyle"
                @input="changeVolume"
              />
            </div>
            <span class="volume-value">{{ volumePercent }}%</span>
          </div>
        </div>

        <div class="utility-wrap playlist-wrap">
          <button ref="playlistButtonRef" class="utility-btn" :aria-label="T.queue" @click="togglePlaylistPanel">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4 7h12M4 12h12M4 17h12" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" />
              <path d="M19 9v8l3-2.2z" fill="currentColor" />
            </svg>
          </button>
          <Teleport to="body">
          <div
            ref="playlistPanelRef"
            v-if="showPlaylistPanel"
            class="playlist-panel"
            :style="playlistPanelStyle"
            @click.stop
          >
            <div class="playlist-head">
              <strong>{{ T.queue }}</strong>
              <span>{{ playerState.playlist.length }} 首</span>
            </div>
            <div
              v-for="(item, index) in playerState.playlist"
              :key="item.id || item.yinleshipin || index"
              class="playlist-item"
              :class="{ active: index === playerState.currentIndex }"
            >
              <button class="playlist-select" type="button" @click="selectTrack(index)">
                <span class="playlist-index">{{ String(index + 1).padStart(2, "0") }}</span>
                <span class="playlist-name">{{ item.yinlemingcheng || T.pickSong }}</span>
              </button>
              <button
                class="playlist-delete"
                type="button"
                :aria-label="T.removeFromQueue"
                @click.stop="removeTrackFromPlaylist(index)"
              >
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M9 4.75h6a1.5 1.5 0 0 1 1.5 1.5V8H7.5V6.25a1.5 1.5 0 0 1 1.5-1.5Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                  <path d="M4 8h16M8.2 8.2v9.1a2 2 0 0 0 2 2h3.6a2 2 0 0 0 2-2V8.2M10 11.2v4.8M14 11.2v4.8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </button>
            </div>
            <div v-if="!playerState.playlist.length" class="playlist-empty">{{ T.queueEmpty }}</div>
          </div>
          </Teleport>
        </div>
      </div>

      <audio
        ref="audioRef"
        :src="currentSource"
        preload="metadata"
        @timeupdate="onTimeUpdate"
        @loadedmetadata="onLoadedMetadata"
        @play="togglePlaying(true)"
        @pause="togglePlaying(false)"
        @ended="onEnded"
      />
    </footer>

  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { RouterLink, RouterView, useRoute, useRouter } from "vue-router";

import base from "@/utils/base";
import http from "@/utils/http";
import storage from "@/utils/storage";
import { clearAuthStorage, isFrontGuestMode, notifyAuthChanged, readAuthState } from "@/utils/auth";
import LoginPanel from "@/components/common/LoginPanel.vue";
import {
  cyclePlayMode,
  playByIndex,
  playModeLabel,
  playNext,
  playPrev,
  playerState,
  removeTrackAt,
  restorePlayerForCurrentSession,
  syncProgress,
  togglePlaying,
} from "@/store/playerStore";

const T = {
  logo: "\u4e91",
  brand: "\u539f\u521b\u97f3\u4e50\u5e73\u53f0",
  navDiscover: "\u53d1\u73b0\u97f3\u4e50",
  navMyMusic: "\u6211\u7684\u97f3\u4e50",
  searchPlaceholder: "\u97f3\u4e50 / \u89c6\u9891 / \u6b4c\u624b",
  search: "\u641c\u7d22",
  login: "\u767b\u5f55",
  logout: "\u9000\u51fa",
  workbench: "\u5de5\u4f5c\u53f0",
  subRecommend: "\u63a8\u8350",
  subPlaylist: "\u6b4c\u5355",
  subSinger: "\u6b4c\u624b",
  backDiscover: "\u8fd4\u56de\u53d1\u73b0",
  expand: "\u5207\u6362\u5168\u5c4f",
  playerMode: "\u64ad\u653e\u5668\u6a21\u5f0f",
  pickSong: "\u8bf7\u9009\u62e9\u6b4c\u66f2",
  playerDesc: "",
  prev: "\u4e0a\u4e00\u9996",
  pause: "\u6682\u505c",
  play: "\u64ad\u653e",
  next: "\u4e0b\u4e00\u9996",
  detail: "\u8be6\u60c5",
  volume: "\u97f3\u91cf",
  queue: "\u5217\u8868",
  queueEmpty: "\u6682\u65e0\u64ad\u653e\u5217\u8868",
  removeFromQueue: "\u79fb\u51fa\u5217\u8868",
  playerComment: "\u8bc4\u8bba",
  playerDownload: "\u4e0b\u8f7d",
  downloadFailed: "\u4e0b\u8f7d\u5931\u8d25",
  allComments: "\u5168\u90e8\u8bc4\u8bba",
  publishComment: "\u53d1\u8868\u8bc4\u8bba",
  commentLike: "\u70b9\u8d5e",
  commentReply: "\u56de\u590d",
  commentDelete: "\u5220\u9664",
  commentReport: "\u4e3e\u62a5",
  reportCommentTitle: "\u4e3e\u62a5\u8bc4\u8bba",
  reportCommentPlaceholder: "\u8bf7\u8f93\u5165\u4e3e\u62a5\u539f\u56e0...",
  replyTo: "\u56de\u590d ",
  replyPlaceholder: "\u5199\u4e0b\u4f60\u7684\u56de\u590d...",
  commentPlaceholder: "\u5199\u4e0b\u4f60\u7684\u8bc4\u8bba...",
  submitNow: "\u63d0\u4ea4",
  submitting: "\u63d0\u4ea4\u4e2d...",
  cancel: "\u53d6\u6d88",
  loginFirst: "\u8bf7\u5148\u767b\u5f55",
  commentSuccess: "\u8bc4\u8bba\u5df2\u53d1\u5e03",
  replySuccess: "\u56de\u590d\u5df2\u53d1\u5e03",
  submitFailed: "\u63d0\u4ea4\u5931\u8d25",
  backComment: "\u8fd4\u56de",
};

const route = useRoute();
const router = useRouter();
const audioRef = ref(null);
const playerBarRef = ref(null);
const playlistButtonRef = ref(null);
const playlistPanelRef = ref(null);
const playerBarHeight = ref(64);
const viewportWidth = ref(0);
const keyword = ref("");
const showPlaylistPanel = ref(false);
const volumePercent = ref(61);
const detailPlayerHidden = ref(false);
const showCommentOverlay = ref(false);
const commentLoading = ref(false);
const commentTotal = ref(0);
const commentItems = ref([]);
const showCommentComposer = ref(false);
const commentSubmitting = ref(false);
const commentDraft = ref("");
const replyTarget = ref(null);
const showReportComposer = ref(false);
const reportSubmitting = ref(false);
const reportDraft = ref("");
const reportTarget = ref(null);
const lockedCommentSongId = ref(0);
const notificationCount = ref(0);
const showLoginModal = ref(false);
const authState = reactive({
  token: "",
  sessionTable: "",
});
let previousHtmlOverflow = "";
let previousBodyOverflow = "";

let detailIdleTimer = null;
let playerBarResizeObserver = null;
const commentAvatarPool = [
  "upload/yonghu_touxiang1.jpg",
  "upload/yonghu_touxiang2.jpg",
  "upload/yonghu_touxiang3.jpg",
  "upload/yonghu_touxiang4.jpg",
  "upload/yonghu_touxiang5.jpg",
  "upload/yonghu_touxiang6.jpg",
];

const handleKeydown = (event) => {
  if (event.key === "Escape") {
    if (showLoginModal.value) {
      closeLoginModal();
      return;
    }
    closePanels();
    closeCommentOverlay();
  }
  handleDetailActivity();
};

const handlePointerMove = () => handleDetailActivity();
const handlePointerDown = (event) => {
  closePlaylistPanelOnOutside(event);
  handleDetailActivity();
};
const handleTouchStart = (event) => {
  closePlaylistPanelOnOutside(event);
  handleDetailActivity();
};

const baseUrl = base.get().url;
const token = computed(() => authState.token);
const isLoggedIn = computed(() => !isFrontGuestMode() && !!authState.token && ["admins", "users"].includes(authState.sessionTable));
const isAdminLoggedIn = computed(() => isLoggedIn.value && authState.sessionTable === "admins");
const isFrontUserLoggedIn = computed(() => isLoggedIn.value && authState.sessionTable === "users");
const notificationCountText = computed(() => (notificationCount.value > 99 ? "99+" : String(notificationCount.value)));
const isSongDetail = computed(() => route.name === "songDetail");
const detailSongId = computed(() => Number(route.params.id || 0));
const lastBrowseRoute = ref({ path: "/discover", query: {} });
const currentBrowsePath = computed(() => {
  if (route.name === "playlists") return "/playlists";
  if (route.name === "artists") return "/artists";
  return "/discover";
});
const activeCommentSongId = computed(() => {
  if (lockedCommentSongId.value) {
    return Number(lockedCommentSongId.value);
  }
  if (isSongDetail.value && detailSongId.value) {
    return detailSongId.value;
  }
  return Number(playerState.current?.id || 0);
});
const hasTrack = computed(() => !!playerState.current?.yinleshipin);
const canSwitch = computed(() => playerState.playlist.length > 1);
const currentCover = computed(() =>
  playerState.current?.shipinfengmian ? `${baseUrl}${playerState.current.shipinfengmian}` : ""
);
const currentSource = computed(() =>
  playerState.current?.yinleshipin ? `${baseUrl}${playerState.current.yinleshipin}` : ""
);
const progressPercent = computed(() => (playerState.duration > 0 ? playerState.progress * 100 : 0));
const modeText = computed(() => playModeLabel());
const playlistPanelStyle = computed(() => {
  const compactWidth = "min(41.666vw, 265px)";
  const isNarrow = viewportWidth.value > 0 && viewportWidth.value <= 760;
  return {
    position: "fixed",
    right: "0px",
    bottom: `${Math.max(playerBarHeight.value - 1, 0)}px`,
    width: compactWidth,
    maxWidth: "100vw",
    maxHeight: "min(320px, 48vh)",
    borderRight: "0",
    borderBottom: "0",
    borderTopRightRadius: "0",
    borderBottomRightRadius: "0",
    borderBottomLeftRadius: isNarrow ? "0" : "16px",
    zIndex: 46,
  };
});
const volumeTrackStyle = computed(() => ({
  background: `linear-gradient(to right, #ff5b70 0%, #ff5b70 ${volumePercent.value}%, #e5e7eb ${volumePercent.value}%, #e5e7eb 100%)`,
}));

function goBackFromDetail() {
  router.push({
    path: lastBrowseRoute.value?.path || "/discover",
    query: lastBrowseRoute.value?.query || {},
  });
}

function goLogin() {
  showLoginModal.value = true;
}

function closeLoginModal() {
  showLoginModal.value = false;
}

function handleLoginSuccess(payload) {
  closeLoginModal();
  refreshAuthAndNotifications();
  const nextPath = payload?.path || route.fullPath;
  if (nextPath !== route.fullPath) {
    router.replace(nextPath);
  }
}

function handleLoginRegister() {
  closeLoginModal();
  router.push({
    path: "/register",
    query: {
      from: "front",
      redirect: route.fullPath,
    },
  });
}

function goAdminWorkbench() {
  router.push("/index");
}

function refreshAuthState() {
  if (isFrontGuestMode()) {
    clearAuthStorage();
  }
  const nextAuthState = readAuthState();
  authState.token = nextAuthState.token;
  authState.sessionTable = nextAuthState.sessionTable;
  restorePlayerForCurrentSession();
  if (!authState.token || authState.sessionTable !== "users") {
    notificationCount.value = 0;
  }
}

function notificationKeyOf(item) {
  return `${item?.type || ""}-${item?.sourceId ?? ""}-${item?.addtime || ""}`;
}

async function refreshNotificationCount() {
  if (!authState.token || authState.sessionTable !== "users" || isFrontGuestMode()) {
    notificationCount.value = 0;
    return;
  }

  try {
    const [{ data: notificationResp }, { data: readStateResp }] = await Promise.all([
      http({ url: "/api/user/music/notifications", method: "get" }),
      http({ url: "/api/user/music/notifications/read-state", method: "get" }),
    ]);
    const list = notificationResp?.data?.list || [];
    const readSet = new Set(readStateResp?.data?.keys || []);
    notificationCount.value = list.filter((item) => !readSet.has(notificationKeyOf(item))).length;
  } catch (error) {
    console.warn("Failed to refresh notification count.", error);
  }
}

function refreshAuthAndNotifications() {
  refreshAuthState();
  refreshNotificationCount();
}

function handleNotificationChanged(event) {
  const nextCount = Number(event?.detail?.count);
  if (Number.isFinite(nextCount)) {
    notificationCount.value = Math.max(0, nextCount);
    return;
  }
  refreshNotificationCount();
}

function logout() {
  clearAuthStorage();
  restorePlayerForCurrentSession({ clearGuest: true });
  refreshAuthAndNotifications();
  notifyAuthChanged();
  router.push("/discover");
}

function doSearch() {
  router.push({ path: currentBrowsePath.value, query: { keyword: keyword.value || "" } });
}

function toggleMode() {
  cyclePlayMode();
}

function togglePlaylistPanel() {
  showPlaylistPanel.value = !showPlaylistPanel.value;
}

function changeVolume() {
  if (!audioRef.value) return;
  audioRef.value.volume = Math.max(0, Math.min(Number(volumePercent.value) || 0, 100)) / 100;
}

function handleTogglePlay() {
  if (!hasTrack.value) {
    if (playerState.playlist.length) {
      playByIndex(0);
    }
    return;
  }
  togglePlaying();
}

function selectTrack(index) {
  playByIndex(index);
  showPlaylistPanel.value = false;
}

function removeTrackFromPlaylist(index) {
  removeTrackAt(index);
}

function seekByPercent(event) {
  if (!audioRef.value || !playerState.duration) return;
  const percent = Math.max(0, Math.min(Number(event.target.value) || 0, 100)) / 100;
  audioRef.value.currentTime = percent * playerState.duration;
  syncProgress(audioRef.value.currentTime, playerState.duration);
}

function onTimeUpdate() {
  if (!audioRef.value) return;
  syncProgress(audioRef.value.currentTime, audioRef.value.duration);
}

function onLoadedMetadata() {
  if (!audioRef.value) return;
  syncProgress(audioRef.value.currentTime, audioRef.value.duration);
}

function onEnded() {
  if (!playerState.playlist.length) {
    togglePlaying(false);
    return;
  }
  if (playerState.playMode === "single" && audioRef.value) {
    audioRef.value.currentTime = 0;
    audioRef.value.play().catch(() => {
      togglePlaying(false);
    });
    return;
  }
  playNext();
}

function formatTime(value) {
  const total = Number(value);
  if (!Number.isFinite(total) || total <= 0) return "00:00";
  const minute = Math.floor(total / 60);
  const second = Math.floor(total % 60);
  return `${String(minute).padStart(2, "0")}:${String(second).padStart(2, "0")}`;
}

function goCurrentSong() {
  if (!playerState.current?.id) return;
  router.push(`/song/${playerState.current.id}`);
}

function noop() {}

function extractUploadFileName(path) {
  const source = String(path || "").trim();
  if (!source) return "";
  return source.replace(/\\/g, "/").split("/").filter(Boolean).pop() || "";
}

function closePanels() {
  showPlaylistPanel.value = false;
}

function isInsideElement(target, element) {
  return !!target && !!element && (target === element || element.contains(target));
}

function closePlaylistPanelOnOutside(event) {
  if (!showPlaylistPanel.value) return;
  const target = event?.target;
  if (
    isInsideElement(target, playlistPanelRef.value) ||
    isInsideElement(target, playlistButtonRef.value)
  ) {
    return;
  }
  closePanels();
}

function buildCommentAvatar(item, index) {
  const seed = Number(item?.userid || item?.id || index || 0);
  return `${baseUrl}${commentAvatarPool[Math.abs(seed) % commentAvatarPool.length]}`;
}

function normalizeComment(item, index) {
  return {
    ...item,
    nickname: item?.nickname || "匿名用户",
    content: item?.content || "",
    reply: item?.reply || "",
    addtime: String(item?.addtime || "").slice(0, 10),
    avatar: buildCommentAvatar(item, index),
    likeCount: Number(item?.likeCount || 0),
    liked: !!item?.liked,
    deletable: !!item?.deletable,
    replies: (item?.replies || []).map((reply) => ({
      ...reply,
      nickname: reply?.nickname || "匿名用户",
      content: reply?.content || "",
    })),
  };
}

function currentNickname() {
  return storage.get("adminName") || "鎴?";
}

function currentAvatar() {
  return buildCommentAvatar({ userid: storage.get("userid") || 0 }, 0);
}

function downloadCurrentSong() {
  const fileName = extractUploadFileName(playerState.current?.yinleshipin);
  if (!fileName) {
    ElMessage.error(T.downloadFailed);
    return;
  }
  const link = document.createElement("a");
  link.href = `${baseUrl}file/download?fileName=${encodeURIComponent(fileName)}`;
  link.download = fileName;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

async function openCommentOverlay() {
  lockedCommentSongId.value = activeCommentSongId.value;
  if (!lockedCommentSongId.value) return;
  showCommentOverlay.value = true;
  await loadCommentOverlay();
}

function closeCommentOverlay() {
  showCommentOverlay.value = false;
  lockedCommentSongId.value = 0;
  closeCommentComposer();
  closeReportComposer();
}

function openCommentComposer(target = null) {
  replyTarget.value = target;
  commentDraft.value = "";
  showCommentComposer.value = true;
}

function closeCommentComposer() {
  showCommentComposer.value = false;
  commentDraft.value = "";
  replyTarget.value = null;
}

function openReportComposer(target) {
  reportTarget.value = target;
  reportDraft.value = "";
  showReportComposer.value = true;
}

function closeReportComposer() {
  showReportComposer.value = false;
  reportDraft.value = "";
  reportTarget.value = null;
}

function applyDetailScrollLock(locked) {
  const html = document.documentElement;
  const body = document.body;
  if (!html || !body) return;

  if (locked) {
    previousHtmlOverflow = html.style.overflow;
    previousBodyOverflow = body.style.overflow;
    html.style.overflow = "hidden";
    body.style.overflow = "hidden";
    return;
  }

  html.style.overflow = previousHtmlOverflow;
  body.style.overflow = previousBodyOverflow;
}

function ensureLogin() {
  refreshAuthState();
  if (isFrontUserLoggedIn.value) return true;
  ElMessage.warning(T.loginFirst);
  goLogin();
  return false;
}

async function loadCommentOverlay() {
  if (!lockedCommentSongId.value) return;
  commentLoading.value = true;
  try {
    const { data } = await http({
      url: `/api/public/songs/${lockedCommentSongId.value}/comments`,
      method: "get",
      params: { page: 1, limit: 50 },
    });
    const payload = data?.data || {};
    commentTotal.value = Number(payload.total || 0);
    commentItems.value = (payload.list || []).map((item, index) => normalizeComment(item, index));
  } finally {
    commentLoading.value = false;
  }
}

async function toggleCommentLike(item) {
  if (!ensureLogin()) return;
  const previousLiked = !!item.liked;
  const previousCount = Number(item.likeCount || 0);

  item.liked = !previousLiked;
  item.likeCount = Math.max(previousCount + (previousLiked ? -1 : 1), 0);
  const { data } = await http({
    url: `/api/user/music/comments/${item.id}/like`,
    method: "post",
  });
  if (data?.code === 0) {
    item.liked = !!data?.data?.liked;
    item.likeCount = Number(data?.data?.likeCount || 0);
    return;
  }

  item.liked = previousLiked;
  item.likeCount = previousCount;
}

async function deleteOwnComment(item) {
  if (!ensureLogin()) return;
  try {
    await ElMessageBox.confirm("确认删除这条评论吗？", "提示", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "warning",
    });
    const { data } = await http({
      url: `/api/user/music/comments/${item.id}/delete`,
      method: "post",
    });
    if (data?.code !== 0) {
      ElMessage.error(data?.msg || T.submitFailed);
      return;
    }
    commentItems.value = commentItems.value.filter((comment) => String(comment.id) !== String(item.id));
    commentTotal.value = Math.max(commentTotal.value - 1, 0);
  } catch {
    // cancelled
  }
}

async function submitCommentComposer() {
  if (!ensureLogin()) return;
  if (!commentDraft.value) return;
  if (!lockedCommentSongId.value) return;

  commentSubmitting.value = true;
  try {
    if (replyTarget.value) {
      const { data } = await http({
        url: `/api/user/music/comments/${replyTarget.value.id}/reply`,
        method: "post",
        data: { content: commentDraft.value },
      });
      if (data?.code !== 0) {
        ElMessage.error(data?.msg || T.submitFailed);
        return;
      }
      const target = commentItems.value.find((item) => Number(item.id) === Number(replyTarget.value.id));
      if (target) {
        target.replies = target.replies || [];
        target.replies.push({
          id: `local-reply-${Date.now()}`,
          nickname: currentNickname(),
          content: commentDraft.value,
        });
      }
      await loadCommentOverlay();
      closeCommentComposer();
      ElMessage.success(T.replySuccess);
      return;
    }

    const { data } = await http({
      url: `/api/user/music/songs/${lockedCommentSongId.value}/comment`,
      method: "post",
      data: { content: commentDraft.value },
    });
    if (data?.code !== 0) {
      ElMessage.error(data?.msg || T.submitFailed);
      return;
    }
    commentItems.value.unshift({
      id: `local-comment-${Date.now()}`,
      nickname: currentNickname(),
      content: commentDraft.value,
      reply: "",
      addtime: new Date().toISOString().slice(0, 10),
      avatar: currentAvatar(),
      likeCount: 0,
      liked: false,
      deletable: true,
      replies: [],
    });
    commentTotal.value += 1;
    await loadCommentOverlay();
    closeCommentComposer();
    ElMessage.success(T.commentSuccess);
  } finally {
    commentSubmitting.value = false;
  }
}

async function submitReportComposer() {
  if (!ensureLogin()) return;
  if (!reportTarget.value || !reportDraft.value) return;
  reportSubmitting.value = true;
  try {
    const { data } = await http({
      url: `/api/user/music/comments/${reportTarget.value.id}/report`,
      method: "post",
      data: { reason: reportDraft.value },
    });
    if (data?.code !== 0) {
      ElMessage.error(data?.msg || T.submitFailed);
      return;
    }
    closeReportComposer();
    ElMessage.success("举报已提交");
  } finally {
    reportSubmitting.value = false;
  }
}

function clearDetailIdleTimer() {
  if (!detailIdleTimer) return;
  window.clearTimeout(detailIdleTimer);
  detailIdleTimer = null;
}

function scheduleDetailPlayerHide() {
  clearDetailIdleTimer();
  if (!isSongDetail.value) return;
  detailIdleTimer = window.setTimeout(() => {
    detailPlayerHidden.value = true;
  }, 4000);
}

function handleDetailActivity() {
  if (!isSongDetail.value) return;
  detailPlayerHidden.value = false;
  scheduleDetailPlayerHide();
}

function updatePlayerBarHeight() {
  const height = playerBarRef.value?.getBoundingClientRect().height || 64;
  playerBarHeight.value = Math.ceil(height);
  viewportWidth.value = window.innerWidth || document.documentElement.clientWidth || 0;
  document.documentElement.style.setProperty("--player-bar-height", `${Math.ceil(height)}px`);
}

async function toggleFullscreen() {
  try {
    if (!document.fullscreenElement) {
      await document.documentElement.requestFullscreen?.();
      return;
    }
    await document.exitFullscreen?.();
  } catch {
    // ignore fullscreen errors
  }
}

watch(
  () => route.query.keyword,
  (value) => {
    keyword.value = value ? String(value) : "";
  },
  { immediate: true }
);

watch(
  () => route.fullPath,
  () => {
    if (!["discover", "playlists", "artists"].includes(String(route.name || ""))) return;
    lastBrowseRoute.value = {
      path: route.path || "/discover",
      query: { ...route.query },
    };
  },
  { immediate: true }
);

watch(
  () => route.query.login,
  (value) => {
    if (value === "1" && !isLoggedIn.value) {
      showLoginModal.value = true;
      const nextQuery = { ...route.query };
      delete nextQuery.login;
      router.replace({ path: route.path, query: nextQuery });
    }
  },
  { immediate: true }
);

watch(
  () => currentSource.value,
  async (source) => {
    if (!audioRef.value) return;
    await nextTick();
    if (!source) {
      audioRef.value.pause();
      audioRef.value.removeAttribute("src");
      audioRef.value.load();
      return;
    }
    audioRef.value.load();
    if (playerState.playing) {
      audioRef.value.play().catch(() => {
        togglePlaying(false);
      });
    }
  }
);

watch(
  () => playerState.playing,
  async (playing) => {
    if (!audioRef.value || !currentSource.value) return;
    await nextTick();
    if (playing) {
      audioRef.value.play().catch(() => {
        togglePlaying(false);
      });
      return;
    }
    audioRef.value.pause();
  }
);

watch(
  () => audioRef.value,
  (value) => {
    if (!value) return;
    value.volume = volumePercent.value / 100;
  },
  { immediate: true }
);

watch(
  isSongDetail,
  (value) => {
    clearDetailIdleTimer();
    detailPlayerHidden.value = false;
    applyDetailScrollLock(value);
    if (!value) return;
    nextTick(() => {
      handleDetailActivity();
    });
  },
  { immediate: true }
);

onMounted(() => {
  refreshAuthAndNotifications();
  nextTick(updatePlayerBarHeight);
  if (typeof ResizeObserver !== "undefined") {
    playerBarResizeObserver = new ResizeObserver(updatePlayerBarHeight);
    if (playerBarRef.value) {
      playerBarResizeObserver.observe(playerBarRef.value);
    }
  }
  document.addEventListener("keydown", handleKeydown);
  document.addEventListener("mousemove", handlePointerMove);
  document.addEventListener("mousedown", handlePointerDown);
  document.addEventListener("touchstart", handleTouchStart, { passive: true });
  window.addEventListener("storage", refreshAuthAndNotifications);
  window.addEventListener("focus", refreshAuthAndNotifications);
  window.addEventListener("auth-changed", refreshAuthAndNotifications);
  window.addEventListener("notifications-changed", handleNotificationChanged);
  window.addEventListener("resize", updatePlayerBarHeight);
});

onBeforeUnmount(() => {
  clearDetailIdleTimer();
  playerBarResizeObserver?.disconnect();
  playerBarResizeObserver = null;
  applyDetailScrollLock(false);
  document.removeEventListener("keydown", handleKeydown);
  document.removeEventListener("mousemove", handlePointerMove);
  document.removeEventListener("mousedown", handlePointerDown);
  document.removeEventListener("touchstart", handleTouchStart);
  window.removeEventListener("storage", refreshAuthAndNotifications);
  window.removeEventListener("focus", refreshAuthAndNotifications);
  window.removeEventListener("auth-changed", refreshAuthAndNotifications);
  window.removeEventListener("notifications-changed", handleNotificationChanged);
  window.removeEventListener("resize", updatePlayerBarHeight);
});
</script>

<style scoped>
.public-shell {
  --public-header-height: 106px;
  min-height: 100vh;
  padding-bottom: 68px;
  overflow-x: hidden;
  background:
    radial-gradient(circle at top left, rgba(167, 220, 255, 0.65), transparent 35%),
    linear-gradient(180deg, #dff4ff 0%, #cbeafe 42%, #eaf8ff 100%);
  color: #244055;
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}

.public-shell:not(.immersive) {
  padding-top: var(--public-header-height);
}

.public-shell.immersive {
  background:
    linear-gradient(
      90deg,
      rgba(255, 255, 255, 0.82) 0%,
      rgba(236, 241, 246, 0.92) 10%,
      rgba(243, 246, 249, 0.98) 18%,
      rgba(236, 240, 244, 0.98) 50%,
      rgba(243, 246, 249, 0.98) 82%,
      rgba(236, 241, 246, 0.92) 90%,
      rgba(255, 255, 255, 0.82) 100%
    ),
    radial-gradient(circle at center, rgba(221, 229, 236, 0.48), transparent 58%);
  color: #516170;
}

.public-shell.login-modal-open .header-wrap,
.public-shell.login-modal-open .main-wrap,
.public-shell.login-modal-open .player-bar {
  filter: blur(8px);
  transform: scale(1.01);
  pointer-events: none;
  transition: filter 0.2s ease, transform 0.2s ease;
}

.front-login-overlay {
  position: fixed;
  inset: 0;
  z-index: 1400;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
  background: rgba(12, 34, 51, 0.2);
}

.header-wrap {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 80;
  box-shadow: 0 10px 24px rgba(15, 61, 94, 0.14);
}

.topbar {
  height: 70px;
  background: #225d84;
  border-bottom: 1px solid #3f769a;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
}

.left,
.right {
  display: flex;
  align-items: center;
  gap: 18px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  border-radius: 18px;
  color: #fff;
  background: #1f4f73;
  border: 1px solid rgba(255, 255, 255, 0.16);
  box-shadow: 0 10px 24px rgba(19, 57, 84, 0.22);
  cursor: default;
}

.logo {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
  font-weight: 700;
}

.title {
  font-size: 28px;
  font-weight: 700;
  letter-spacing: 1px;
}

.main-nav {
  display: flex;
  align-items: stretch;
  gap: 2px;
  margin-left: 6px;
}

.main-nav a {
  position: relative;
  color: rgba(235, 248, 255, 0.78);
  text-decoration: none;
  height: 70px;
  display: inline-flex;
  align-items: center;
  padding: 0 18px;
}

.main-nav a.my-music-link {
  gap: 6px;
}

.main-nav a.my-music-link.has-notify {
  padding-right: 44px;
}

.nav-notify-badge {
  position: absolute;
  right: 12px;
  top: 11px;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: #ff6b7a;
  border: 1px solid rgba(255, 255, 255, 0.72);
  box-shadow: 0 4px 10px rgba(120, 25, 45, 0.16);
  font-size: 10px;
  font-weight: 700;
  line-height: 1;
}

.main-nav a.router-link-active,
.main-nav a:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.14);
}

.search {
  width: 220px;
  height: 36px;
  border: 0;
  border-radius: 18px;
  background: #fff;
  color: #244055;
  padding: 0 14px;
  outline: none;
}

.pill {
  height: 34px;
  padding: 0 14px;
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  background: transparent;
  color: #eff9ff;
  cursor: pointer;
}

.pill.strong {
  border-color: transparent;
  color: #fff;
  background: linear-gradient(120deg, #4fb4ff, #2b82cc);
}

.subbar {
  height: 36px;
  background: rgba(89, 163, 215, 0.82);
}

.sub-content {
  max-width: 1100px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  gap: 22px;
  font-size: 14px;
}

.sub-content a {
  color: rgba(241, 250, 255, 0.82);
  text-decoration: none;
}

.sub-content a.router-link-active,
.sub-content a:hover {
  color: #fff;
}

.detail-head {
  position: sticky;
  top: 0;
  z-index: 34;
  height: 0;
  pointer-events: none;
}

.detail-actions {
  display: flex;
  gap: 14px;
  padding: 26px 0 0 26px;
  pointer-events: auto;
}

.glass {
  width: 35px;
  height: 35px;
  border-radius: 11px;
  border: 1px solid rgba(192, 203, 214, 0.72);
  color: #5f6c78;
  background: rgba(255, 255, 255, 0.72);
  box-shadow: 0 12px 24px rgba(131, 149, 166, 0.14);
  backdrop-filter: blur(18px);
  cursor: pointer;
}

.icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.icon-btn svg {
  width: 16px;
  height: 16px;
}

.main-wrap {
  max-width: 1100px;
  margin: 0 auto;
}

.main-wrap.detail {
  max-width: 1540px;
  padding: 0 24px 24px;
}

.player-bar {
  --player-inline-padding: 18px;
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 45;
  height: 64px;
  box-sizing: border-box;
  background: rgba(251, 251, 252, 0.96);
  border-top: 1px solid rgba(199, 208, 218, 0.9);
  display: grid;
  grid-template-columns: minmax(280px, 1fr) minmax(420px, 560px) minmax(280px, 1fr);
  align-items: center;
  padding: 0 18px;
  gap: 10px;
  color: #4c5566;
  backdrop-filter: blur(18px);
  box-shadow: 0 -6px 24px rgba(120, 132, 148, 0.08);
}

.player-bar.detail-player {
  transition: height 0.35s ease, opacity 0.28s ease, transform 0.28s ease;
}

.player-bar.detail-player .progress {
  max-height: 26px;
  overflow: hidden;
  transition: max-height 0.35s ease, opacity 0.28s ease, margin-top 0.28s ease;
}

.player-bar.detail-player.detail-player-idle {
  height: 52px;
}

.player-bar.detail-player.detail-player-idle .progress {
  max-height: 0;
  opacity: 0;
  margin-top: -8px;
  pointer-events: none;
}

.player-bar.clickable {
  cursor: pointer;
}

.comment-overlay {
  position: fixed;
  inset: 0;
  z-index: 60;
  background: #e9eef3;
}

.comment-sheet {
  position: relative;
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 18px 84px 86px;
  box-sizing: border-box;
}

.comment-back-btn {
  position: absolute;
  left: 24px;
  top: 26px;
  width: 64px;
  height: 64px;
  border-radius: 22px;
  border: 1px solid rgba(188, 198, 208, 0.28);
  color: #66727e;
  background: rgba(255, 255, 255, 0.9);
  box-shadow:
    0 10px 24px rgba(137, 148, 159, 0.12),
    inset 0 0 0 1px rgba(255, 255, 255, 0.42);
  cursor: pointer;
}

.comment-back-btn svg {
  width: 24px;
  height: 24px;
}

.comment-header {
  display: flex;
  align-items: baseline;
  gap: 6px;
  padding-left: 42px;
  color: #3a4048;
}

.comment-header strong {
  font-size: 22px;
  font-weight: 700;
}

.comment-header span {
  font-size: 18px;
  font-weight: 600;
}

.comment-list {
  margin-top: 18px;
  flex: 1;
  overflow: auto;
  padding-right: 12px;
}

.comment-row {
  display: grid;
  grid-template-columns: 52px minmax(0, 1fr) auto;
  gap: 14px;
  align-items: start;
  padding: 24px 0;
  border-bottom: 1px solid rgba(188, 196, 206, 0.52);
}

.comment-avatar {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  object-fit: cover;
}

.comment-user {
  color: #5d83d4;
  font-size: 18px;
  line-height: 1.2;
}

.comment-content {
  margin: 8px 0 0;
  color: #545b63;
  font-size: 17px;
  line-height: 1.7;
}

.comment-reply {
  margin: 12px 0 0;
  padding-left: 12px;
  border-left: 2px solid rgba(192, 201, 210, 0.7);
  color: #8a939b;
  font-size: 16px;
  line-height: 1.7;
}

.comment-time {
  margin-top: 12px;
  color: #9da6af;
  font-size: 13px;
}

.comment-actions {
  display: flex;
  align-items: center;
  gap: 18px;
  padding-top: 46px;
  color: #7f8791;
}

.comment-like-count {
  font-size: 16px;
  color: #747d87;
}

.comment-meta-btn {
  border: 0;
  padding: 0;
  color: #8b939b;
  background: transparent;
  cursor: pointer;
  font-size: 15px;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.18s ease;
}

.comment-row:hover .comment-meta-btn {
  opacity: 1;
  pointer-events: auto;
}

.comment-action {
  width: 26px;
  height: 26px;
  padding: 0;
  border: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: inherit;
  background: transparent;
  cursor: pointer;
}

.comment-action svg {
  width: 22px;
  height: 22px;
}

.comment-action.active {
  color: #ff5c6b;
}

.publish-comment-btn {
  position: absolute;
  left: 50%;
  bottom: 14px;
  transform: translateX(-50%);
  height: 54px;
  min-width: 190px;
  padding: 0 28px;
  border: 0;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: #59626c;
  background: rgba(154, 161, 170, 0.58);
  box-shadow: 0 10px 24px rgba(131, 138, 148, 0.18);
  backdrop-filter: blur(8px);
  cursor: pointer;
  font-size: 16px;
}

.publish-comment-btn svg {
  width: 20px;
  height: 20px;
}

.comment-composer {
  position: absolute;
  left: 50%;
  bottom: 82px;
  transform: translateX(-50%);
  width: min(640px, calc(100% - 40px));
  padding: 18px 18px 16px;
  border-radius: 24px;
  background: #ffffff;
  box-shadow: 0 18px 36px rgba(127, 136, 146, 0.2);
}

.report-composer textarea {
  min-height: 96px;
}

.composer-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: #4a5159;
}

.composer-head strong {
  font-size: 18px;
}

.composer-close {
  width: 28px;
  height: 28px;
  border: 0;
  border-radius: 50%;
  color: #7d8690;
  background: #f1f4f7;
  cursor: pointer;
}

.comment-composer textarea {
  width: 100%;
  min-height: 112px;
  margin-top: 14px;
  padding: 14px 16px;
  box-sizing: border-box;
  border: 1px solid #d7dee6;
  border-radius: 18px;
  color: #4f5861;
  background: #f8fafc;
  resize: none;
  outline: none;
}

.composer-actions {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.composer-btn {
  min-width: 94px;
  height: 38px;
  border: 0;
  border-radius: 999px;
  color: #ffffff;
  background: #5d83d4;
  cursor: pointer;
}

.composer-btn.ghost {
  color: #61707d;
  background: #edf2f6;
}

.player-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.cover {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  object-fit: cover;
  flex-shrink: 0;
  border: 1px solid rgba(214, 220, 226, 0.9);
  box-shadow: 0 6px 14px rgba(76, 93, 112, 0.08);
}

.cover.empty {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: #5f6b7b;
  background: #eff3f6;
}

.meta {
  min-width: 0;
}

.track-line {
  display: flex;
  align-items: center;
  gap: 6px;
  overflow: hidden;
  white-space: nowrap;
}

.name,
.artist-inline {
  text-overflow: ellipsis;
  overflow: hidden;
}

.name {
  font-size: 14px;
  font-weight: 600;
  color: #3b4555;
}

.separator,
.artist-inline {
  font-size: 13px;
  color: #8390a0;
}

.track-tools {
  margin-top: 6px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.track-tool {
  width: 26px;
  height: 26px;
  border: 0;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #7f8a99;
  background: transparent;
  cursor: default;
}

.track-tool svg {
  width: 18px;
  height: 18px;
}

.player-center {
  display: flex;
  flex-direction: column;
  gap: 4px;
  align-items: center;
  justify-self: center;
  width: 100%;
}

.controls {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 14px;
}

.transport-btn,
.main-play-btn,
.chip-btn {
  border: 0;
  color: #616c7c;
  cursor: pointer;
  transition: transform 0.2s ease, background 0.2s ease, opacity 0.2s ease;
}

.transport-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: transparent;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.transport-btn svg,
.main-play-btn svg {
  width: 20px;
  height: 20px;
}

.main-play-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff6b77, #ff4659);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: 0 8px 18px rgba(255, 86, 109, 0.24);
}

.main-play-btn svg {
  width: 18px;
  height: 18px;
}

.transport-btn:disabled,
.main-play-btn:disabled,
.chip-btn:disabled {
  cursor: not-allowed;
  opacity: 0.4;
}

.transport-btn:not(:disabled):hover,
.main-play-btn:not(:disabled):hover,
.chip-btn:not(:disabled):hover {
  transform: translateY(-1px);
}

.transport-btn:not(:disabled):hover,
.main-play-btn:not(:disabled):hover {
  background-color: rgba(110, 122, 138, 0.08);
}

.main-play-btn:not(:disabled):hover {
  background: linear-gradient(135deg, #ff7883, #ff5263);
}

.progress {
  display: grid;
  grid-template-columns: 38px minmax(260px, 380px) 38px;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  color: #9aa3b1;
  width: 100%;
  justify-content: center;
  margin-top: -2px;
}

.progress input {
  width: 100%;
  appearance: none;
  height: 3px;
  border-radius: 999px;
  background: #d9dde4;
  outline: none;
}

.progress input::-webkit-slider-thumb {
  appearance: none;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #ff596a;
  box-shadow: 0 2px 6px rgba(255, 89, 106, 0.28);
}

.progress input::-moz-range-thumb {
  width: 10px;
  height: 10px;
  border: 0;
  border-radius: 50%;
  background: #ff596a;
  box-shadow: 0 2px 6px rgba(255, 89, 106, 0.28);
}

.progress input::-moz-range-track {
  height: 3px;
  border-radius: 999px;
  background: #d9dde4;
}

.player-right {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 8px;
  position: relative;
}

.chip-btn {
  min-width: 50px;
  height: 30px;
  border-radius: 15px;
  padding: 0 12px;
  background: #f3f5f7;
  font-size: 12px;
  font-weight: 600;
  color: #667282;
}

.utility-wrap {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.utility-btn {
  width: 30px;
  height: 30px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: #6c7686;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.2s ease, transform 0.2s ease;
}

.utility-btn svg {
  width: 20px;
  height: 20px;
}

.utility-btn:hover {
  background: rgba(108, 118, 134, 0.1);
  transform: translateY(-1px);
}

.volume-panel {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  bottom: 34px;
  width: 34px;
  padding: 8px 4px 8px;
  border-radius: 16px;
  background: #ffffff;
  border: 1px solid #e5e9ef;
  box-shadow: 0 8px 18px rgba(110, 122, 138, 0.12);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
  transform-origin: bottom center;
  transition: opacity 0.16s ease, transform 0.16s ease, visibility 0.16s ease;
}

.volume-wrap:hover .volume-panel,
.volume-wrap:focus-within .volume-panel {
  opacity: 1;
  visibility: visible;
  pointer-events: auto;
  transform: translateX(-50%) translateY(-2px);
}

.volume-panel::after {
  content: "";
  position: absolute;
  left: 50%;
  bottom: -7px;
  width: 10px;
  height: 10px;
  background: #ffffff;
  border-right: 1px solid #e5e9ef;
  border-bottom: 1px solid #e5e9ef;
  transform: translateX(-50%) rotate(45deg);
}

.volume-slider-shell {
  width: 12px;
  height: 108px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.volume-slider {
  width: 94px;
  height: 4px;
  transform: rotate(-90deg);
  transform-origin: center;
  appearance: none;
  outline: none;
  border-radius: 999px;
}

.volume-value {
  font-size: 11px;
  color: #7b8794;
  line-height: 1;
}

.volume-slider::-webkit-slider-runnable-track {
  height: 4px;
  border-radius: 999px;
  background: transparent;
}

.volume-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #ffffff;
  border: 1px solid #e2e5ea;
  box-shadow: 0 1px 3px rgba(102, 112, 128, 0.18);
  margin-top: -4px;
}

.volume-slider::-moz-range-track {
  height: 4px;
  border-radius: 999px;
  background: transparent;
}

.volume-slider::-moz-range-progress {
  height: 4px;
  border-radius: 999px;
  background: #ff5b70;
}

.volume-slider::-moz-range-thumb {
  width: 12px;
  height: 12px;
  border: 1px solid #e2e5ea;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 1px 3px rgba(102, 112, 128, 0.18);
}

.playlist-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  color: #5f6b7b;
  font-size: 12px;
}

.playlist-head strong {
  font-size: inherit;
  color: inherit;
}

.playlist-item {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 28px;
  align-items: center;
  gap: 6px;
  padding: 0 6px 0 0;
  border-radius: 10px;
  background: transparent;
  color: #44505f;
}

.playlist-item:hover {
  background: #f4f7fa;
}

.playlist-item.active {
  background: #f4f8fb;
  color: #1f5d8e;
}

.playlist-select {
  width: 100%;
  min-width: 0;
  box-sizing: border-box;
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr);
  align-items: center;
  gap: 10px;
  padding: 8px 4px 8px 10px;
  border: 0;
  background: transparent;
  color: inherit;
  text-align: left;
  cursor: pointer;
}

.playlist-delete {
  width: 26px;
  height: 26px;
  box-sizing: border-box;
  padding: 0;
  border: 0;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #7f8791;
  background: transparent;
  cursor: pointer;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.18s ease, background 0.18s ease, color 0.18s ease;
}

.playlist-delete svg {
  width: 18px;
  height: 18px;
}

.playlist-item:hover .playlist-delete,
.playlist-item:focus-within .playlist-delete {
  opacity: 1;
  pointer-events: auto;
}

.playlist-delete:hover {
  color: #e35b66;
  background: rgba(227, 91, 102, 0.12);
}

.playlist-index {
  font-size: 12px;
  color: #93a0ad;
}

.playlist-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13px;
}

.playlist-empty {
  padding: 18px 10px;
  text-align: center;
  color: #93a0ad;
  font-size: 12px;
}

.playlist-panel {
  position: absolute;
  right: 0;
  bottom: 40px;
  width: min(340px, calc(100vw - 24px));
  box-sizing: border-box;
  max-height: 320px;
  overflow-x: hidden;
  overflow-y: auto;
  border-radius: 16px;
  background: #ffffff;
  border: 1px solid #e5e9ef;
  box-shadow: 0 12px 30px rgba(110, 122, 138, 0.18);
  padding: 12px;
}

audio {
  display: none;
}

@media (max-width: 1200px) {
  .public-shell {
    --public-header-height: 152px;
  }

  .topbar {
    height: auto;
    padding: 10px 16px;
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .main-nav a {
    height: 44px;
  }

  .player-bar {
    --player-inline-padding: 12px;
    grid-template-columns: 1fr;
    height: auto;
    padding: 8px var(--player-inline-padding);
    gap: 8px;
  }

  .player-left,
  .player-center,
  .player-right {
    min-width: 0;
    max-width: 100%;
  }

  .player-left {
    justify-content: center;
  }

  .player-right {
    position: static;
    justify-content: flex-end;
    width: 100%;
  }

  .playlist-wrap {
    position: static;
  }

  .playlist-panel {
    position: fixed;
    right: 0;
    bottom: calc(var(--player-bar-height, 86px) - 1px);
    width: min(360px, 100vw);
    max-width: 100vw;
    max-height: min(320px, 48vh);
    border-right: 0;
    border-bottom: 0;
    border-bottom-right-radius: 0;
    box-shadow: -8px -12px 30px rgba(110, 122, 138, 0.16);
  }

  .progress {
    grid-template-columns: 34px 1fr 34px;
  }

  .comment-sheet {
    padding: 18px 28px 86px;
  }

  .comment-composer {
    width: calc(100% - 56px);
  }

}

@media (max-width: 760px) {
  .title {
    font-size: 22px;
  }

  .search {
    width: 150px;
  }

  .sub-content {
    padding: 0 10px;
    gap: 12px;
    overflow-x: hidden;
    white-space: normal;
  }

  .comment-row {
    grid-template-columns: 44px minmax(0, 1fr);
  }

  .comment-actions {
    grid-column: 2;
    padding-top: 10px;
  }

  .comment-back-btn {
    left: 12px;
    top: 18px;
    width: 56px;
    height: 56px;
    border-radius: 20px;
  }

  .comment-header {
    padding-left: 42px;
  }

}
</style>
