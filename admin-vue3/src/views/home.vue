<template>
  <div v-loading="loading" class="dashboard">
    <section class="hero-panel">
      <div>
        <span class="eyebrow">{{ roleName }}</span>
        <h1>{{ projectName }}</h1>
        <p>集中查看平台动态、待处理举报、最新评论、热门歌曲和文章更新。</p>
      </div>
      <div class="viewer-card">
        <span>当前登录</span>
        <strong>{{ viewerName }}</strong>
        <p>{{ roleName }}</p>
        <button type="button" @click="loadDashboard">刷新</button>
      </div>
    </section>

    <section class="stats-grid">
      <button
        v-for="item in statCards"
        :key="item.key"
        class="stat-card"
        type="button"
        @click="go(item.to)"
      >
        <span>{{ item.label }}</span>
        <strong>{{ formatNumber(item.value) }}</strong>
        <p>{{ item.tip }}</p>
      </button>
    </section>

    <section class="content-grid">
      <article class="panel wide">
        <div class="panel-head">
          <h2>近 7 天趋势</h2>
          <p>歌曲、用户、文章和举报变化</p>
        </div>
        <home-chart :categories="trendCategories" :series="trendSeries" />
      </article>

      <article class="panel">
        <div class="panel-head">
          <h2>分类热度</h2>
          <p>活跃度最高的音乐分类</p>
        </div>
        <div class="bar-list">
          <div v-for="item in categoryBars" :key="item.name" class="bar-row">
            <div>
              <span>{{ item.name }}</span>
              <strong>{{ formatNumber(item.value) }}</strong>
            </div>
            <i :style="{ width: `${item.percent}%` }"></i>
          </div>
          <div v-if="!categoryBars.length" class="empty-state">暂无分类数据</div>
        </div>
      </article>
    </section>

    <section class="list-grid">
      <article class="panel">
        <div class="panel-head action-head">
          <div>
            <h2>待审核举报</h2>
            <p>等待处理的用户反馈</p>
          </div>
          <button type="button" @click="go({ path: '/reports', query: { sfsh: 'pending' } })">打开</button>
        </div>
        <button
          v-for="item in pendingReports"
          :key="item.id"
          class="list-row"
          type="button"
          @click="openReport(item)"
        >
          <strong>{{ item.yinlemingcheng || "未命名歌曲" }}</strong>
          <span>{{ item.jubaoyuanyin || "暂无原因" }}</span>
          <em>{{ statusLabel(item.sfsh) }}</em>
        </button>
        <div v-if="!pendingReports.length" class="empty-state">暂无待审核举报</div>
      </article>

      <article class="panel">
        <div class="panel-head action-head">
          <div>
            <h2>最新评论</h2>
            <p>最近的用户讨论</p>
          </div>
          <button type="button" @click="go('/comments')">打开</button>
        </div>
        <button
          v-for="item in recentComments"
          :key="item.id"
          class="list-row"
          type="button"
          @click="openComment(item)"
        >
          <strong>{{ item.nickname || "匿名用户" }}</strong>
          <span>{{ item.content || "暂无内容" }}</span>
          <em>{{ item.yinlemingcheng || "歌曲已删除" }}</em>
        </button>
        <div v-if="!recentComments.length" class="empty-state">暂无评论</div>
      </article>

      <article class="panel">
        <div class="panel-head action-head">
          <div>
            <h2>最新歌曲</h2>
            <p>最近上传的音乐作品</p>
          </div>
          <button type="button" @click="go('/songs')">打开</button>
        </div>
        <button
          v-for="item in recentSongs"
          :key="item.id"
          class="list-row"
          type="button"
          @click="openSong(item)"
        >
          <strong>{{ item.yinlemingcheng || "未命名歌曲" }}</strong>
          <span>{{ item.yonghuxingming || item.yonghuzhanghao || "未知创作者" }}</span>
          <em>{{ formatDate(item.addtime || item.fabushijian) }}</em>
        </button>
        <div v-if="!recentSongs.length" class="empty-state">暂无歌曲</div>
      </article>

      <article class="panel">
        <div class="panel-head action-head">
          <div>
            <h2>最新文章</h2>
            <p>前台最近展示的内容</p>
          </div>
          <button type="button" @click="go('/articles')">打开</button>
        </div>
        <button
          v-for="item in recentArticles"
          :key="item.id"
          class="list-row"
          type="button"
          @click="openArticle(item)"
        >
          <strong>{{ item.title || "未命名文章" }}</strong>
          <span>{{ item.introduction || "暂无简介" }}</span>
          <em>{{ formatDate(item.addtime) }}</em>
        </button>
        <div v-if="!recentArticles.length" class="empty-state">暂无文章</div>
      </article>
    </section>

    <section class="list-grid bottom">
      <article class="panel">
        <div class="panel-head">
          <h2>热门歌曲</h2>
          <p>按播放和点赞排序</p>
        </div>
        <button
          v-for="(item, index) in topSongs"
          :key="item.id"
          class="rank-row"
          type="button"
          @click="openSong(item)"
        >
          <b>{{ index + 1 }}</b>
          <strong>{{ item.yinlemingcheng || "未命名歌曲" }}</strong>
          <span>{{ formatNumber(item.clicknum) }} 播放 / {{ formatNumber(item.thumbsupnum) }} 赞</span>
        </button>
        <div v-if="!topSongs.length" class="empty-state">暂无热门歌曲</div>
      </article>

      <article class="panel">
        <div class="panel-head">
          <h2>创作者排行</h2>
          <p>按播放、点赞和作品数排序</p>
        </div>
        <div v-for="item in topCreators" :key="item.name" class="rank-row creator">
          <strong>{{ item.name || "未知创作者" }}</strong>
          <span>
            {{ formatNumber(item.songCount) }} 首作品 / {{ formatNumber(item.playCount) }} 播放
          </span>
        </div>
        <div v-if="!topCreators.length" class="empty-state">暂无创作者数据</div>
      </article>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";

import HomeChart from "@/components/home/HomeChart.vue";
import http from "@/utils/http";
import storage from "@/utils/storage";
import base from "@/utils/base";

const router = useRouter();
const projectName = base.getProjectName().projectName;
const numberFormat = new Intl.NumberFormat("zh-CN");
const loading = ref(false);
const dashboard = ref({
  viewer: {},
  summary: {},
  trend: [],
  categoryDistribution: [],
  recentSongs: [],
  topSongs: [],
  recentArticles: [],
  pendingReports: [],
  recentComments: [],
  topCreators: [],
});

const roleName = computed(() => {
  const role = String(storage.get("role") || dashboard.value.viewer?.role || "").toLowerCase();
  if (role === "admin" || role === "admins") return "管理员";
  if (role === "user" || role === "users") return "用户";
  return role || "管理员";
});

const viewerName = computed(() => storage.get("adminName") || dashboard.value.viewer?.username || "管理员");
const summary = computed(() => dashboard.value.summary || {});
const trend = computed(() => dashboard.value.trend || []);
const pendingReports = computed(() => dashboard.value.pendingReports || []);
const recentComments = computed(() => dashboard.value.recentComments || []);
const recentSongs = computed(() => dashboard.value.recentSongs || []);
const recentArticles = computed(() => dashboard.value.recentArticles || []);
const topSongs = computed(() => dashboard.value.topSongs || []);
const topCreators = computed(() => dashboard.value.topCreators || []);

const statCards = computed(() => [
  { key: "users", label: "用户总数", value: summary.value.userCount, tip: "注册用户数量", to: "/users" },
  { key: "songs", label: "音乐作品", value: summary.value.songCount, tip: "平台歌曲总量", to: "/songs" },
  { key: "pending", label: "待审举报", value: summary.value.pendingReportCount, tip: "需要及时处理", to: { path: "/reports", query: { sfsh: "pending" } } },
  { key: "plays", label: "播放总量", value: summary.value.playCount, tip: "歌曲累计播放", to: "/songs" },
  { key: "comments", label: "评论总数", value: summary.value.commentCount, tip: "用户讨论内容", to: "/comments" },
  { key: "favorites", label: "收藏次数", value: summary.value.favoriteCount, tip: "用户收藏行为", to: "/interactions" },
  { key: "likes", label: "点赞次数", value: summary.value.likeCount, tip: "用户点赞行为", to: "/interactions" },
  { key: "articles", label: "文章资讯", value: summary.value.articleCount, tip: "前台资讯内容", to: "/articles" },
]);

const trendCategories = computed(() => trend.value.map((item) => String(item.date || "").slice(5)));
const trendSeries = computed(() => [
  { name: "歌曲", data: trend.value.map((item) => item.songs || 0), color: "#2563eb", area: true },
  { name: "用户", data: trend.value.map((item) => item.users || 0), color: "#14b8a6", area: true },
  { name: "文章", data: trend.value.map((item) => item.articles || 0), color: "#f59e0b" },
  { name: "举报", data: trend.value.map((item) => item.reports || 0), color: "#ef4444" },
]);

const categoryBars = computed(() => {
  const rows = dashboard.value.categoryDistribution || [];
  const max = Math.max(...rows.map((item) => Number(item.value || 0)), 1);
  return rows.map((item) => ({
    ...item,
    percent: Math.max(8, Math.round((Number(item.value || 0) / max) * 100)),
  }));
});

function go(target) {
  router.push(target);
}

function openReport(item) {
  router.push({ path: "/reports", query: { id: item.id } });
}

function openComment(item) {
  router.push({ path: "/comments", query: { id: item.id } });
}

function openSong(item) {
  router.push({ path: "/songs", query: { yinlemingcheng: item?.yinlemingcheng || "" } });
}

function openArticle(item) {
  router.push({ path: "/articles", query: { title: item?.title || "" } });
}

function formatNumber(value) {
  return numberFormat.format(Number(value || 0));
}

function formatDate(value) {
  if (!value) return "--";
  const text = String(value).replace("T", " ");
  return text.length > 16 ? text.slice(0, 16) : text;
}

function statusLabel(status) {
  if (status === "approved") return "已通过";
  if (status === "rejected") return "已驳回";
  return "待审核";
}

async function ensureSession() {
  const token = storage.get("Token");
  const sessionTable = storage.get("sessionTable");
  if (!token || !sessionTable) {
    router.replace({ name: "login" });
    return false;
  }

  const { data } = await http({ url: `${sessionTable}/session`, method: "get" });
  if (!data || data.code !== 0) {
    router.replace({ name: "login" });
    return false;
  }
  return true;
}

async function loadDashboard() {
  loading.value = true;
  try {
    const { data } = await http({ url: "/api/system/dashboard", method: "get" });
    if (data?.code === 0) {
      dashboard.value = data.data || dashboard.value;
      return;
    }
    ElMessage.error(data?.msg || "工作台数据加载失败");
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  try {
    if (!(await ensureSession())) return;
    await loadDashboard();
  } catch {
    router.replace({ name: "login" });
  }
});
</script>

<style lang="scss" scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.hero-panel,
.panel,
.stat-card {
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 14px 30px rgba(51, 65, 85, 0.08);
}

.hero-panel {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 260px;
  gap: 18px;
  padding: 24px;
}

.eyebrow {
  display: inline-flex;
  color: #2563eb;
  font-size: 13px;
  font-weight: 700;
}

.hero-panel h1 {
  margin: 10px 0;
  color: #0f172a;
  font-size: 34px;
}

.hero-panel p,
.panel-head p,
.stat-card p,
.list-row span,
.rank-row span,
.rank-row em {
  color: #64748b;
}

.viewer-card {
  padding: 16px;
  border-radius: 8px;
  background: #f8fafc;
}

.viewer-card span,
.stat-card span {
  color: #64748b;
  font-size: 13px;
}

.viewer-card strong,
.stat-card strong {
  display: block;
  margin-top: 6px;
  color: #0f172a;
  font-size: 24px;
}

button {
  cursor: pointer;
}

.viewer-card button,
.action-head button {
  height: 34px;
  padding: 0 14px;
  border: 0;
  border-radius: 6px;
  color: #fff;
  background: #2563eb;
}

.stats-grid,
.list-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.stat-card {
  padding: 16px;
  text-align: left;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(280px, 0.8fr);
  gap: 14px;
}

.panel {
  padding: 16px;
}

.panel-head {
  margin-bottom: 14px;
}

.panel-head h2 {
  margin: 0;
  color: #0f172a;
  font-size: 18px;
}

.panel-head p {
  margin: 4px 0 0;
  font-size: 13px;
}

.action-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.bar-list {
  display: grid;
  gap: 12px;
}

.bar-row div {
  display: flex;
  justify-content: space-between;
  color: #334155;
  font-size: 13px;
}

.bar-row i {
  display: block;
  height: 8px;
  margin-top: 6px;
  border-radius: 999px;
  background: linear-gradient(90deg, #2563eb, #14b8a6);
}

.list-row,
.rank-row {
  width: 100%;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 4px;
  padding: 12px 0;
  border: 0;
  border-bottom: 1px solid #e2e8f0;
  background: transparent;
  text-align: left;
}

.list-row strong,
.rank-row strong {
  overflow: hidden;
  color: #0f172a;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.list-row span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.list-row em,
.rank-row em {
  font-size: 12px;
  font-style: normal;
}

.rank-row {
  grid-template-columns: 28px minmax(0, 1fr);
  align-items: center;
}

.rank-row b {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #2563eb;
  background: #eff6ff;
}

.rank-row span {
  grid-column: 2;
}

.rank-row.creator {
  grid-template-columns: minmax(0, 1fr);
}

.rank-row.creator span {
  grid-column: auto;
}

.empty-state {
  min-height: 80px;
  display: grid;
  place-items: center;
  color: #94a3b8;
  font-size: 13px;
}

@media (max-width: 1280px) {
  .stats-grid,
  .list-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .content-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .hero-panel,
  .stats-grid,
  .list-grid {
    grid-template-columns: 1fr;
  }

  .hero-panel h1 {
    font-size: 28px;
  }
}
</style>
