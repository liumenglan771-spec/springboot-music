<template>
  <div v-loading="loading" class="dashboard">
    <section class="overview-panel">
      <div class="overview-copy">
        <span class="eyebrow">{{ roleName }}</span>
        <h1>工作台</h1>
        <p>{{ projectName }}后台数据概览，集中查看待审核事项、内容更新和平台活跃情况。</p>
      </div>
      <div class="overview-side">
        <span>当前登录</span>
        <strong>{{ viewerName }}</strong>
        <button type="button" @click="loadDashboard">刷新数据</button>
      </div>
    </section>

    <section class="metric-grid">
      <button
        v-for="item in statCards"
        :key="item.key"
        class="metric-card"
        type="button"
        @click="go(item.to)"
      >
        <span class="metric-label">{{ item.label }}</span>
        <strong>{{ formatNumber(item.value) }}</strong>
        <em>{{ item.tip }}</em>
      </button>
    </section>

    <section class="primary-grid">
      <article class="panel trend-panel">
        <div class="panel-head">
          <div>
            <h2>近 7 天趋势</h2>
            <p>歌曲、用户、文章和举报变化</p>
          </div>
        </div>
        <home-chart :categories="trendCategories" :series="trendSeries" />
      </article>

      <article class="panel focus-panel">
        <div class="panel-head action-head">
          <div>
            <h2>待审核举报</h2>
            <p>优先处理用户反馈</p>
          </div>
          <button type="button" @click="go({ path: '/reports', query: { sfsh: 'pending' } })">查看</button>
        </div>
        <div class="compact-list">
          <button
            v-for="item in pendingReportsPreview"
            :key="item.id"
            class="list-row important"
            type="button"
            @click="openReport(item)"
          >
            <strong>{{ item.yinlemingcheng || "未命名歌曲" }}</strong>
            <span>{{ item.jubaoyuanyin || "暂无原因" }}</span>
            <em>{{ statusLabel(item.sfsh) }}</em>
          </button>
          <div v-if="!pendingReportsPreview.length" class="empty-state">暂无待审核举报</div>
        </div>
      </article>
    </section>

    <section class="secondary-grid">
      <article class="panel">
        <div class="panel-head action-head">
          <div>
            <h2>最新歌曲</h2>
            <p>最近上传的音乐作品</p>
          </div>
          <button type="button" @click="go('/songs')">查看</button>
        </div>
        <div class="compact-list">
          <button
            v-for="item in recentSongsPreview"
            :key="item.id"
            class="list-row"
            type="button"
            @click="openSong(item)"
          >
            <strong>{{ item.yinlemingcheng || "未命名歌曲" }}</strong>
            <span>{{ item.yonghuxingming || item.yonghuzhanghao || "未知创作者" }}</span>
            <em>{{ formatDate(item.addtime || item.fabushijian) }}</em>
          </button>
          <div v-if="!recentSongsPreview.length" class="empty-state">暂无歌曲</div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-head action-head">
          <div>
            <h2>最新评论</h2>
            <p>最近的用户讨论</p>
          </div>
          <button type="button" @click="go('/comments')">查看</button>
        </div>
        <div class="compact-list">
          <button
            v-for="item in recentCommentsPreview"
            :key="item.id"
            class="list-row"
            type="button"
            @click="openComment(item)"
          >
            <strong>{{ item.nickname || "匿名用户" }}</strong>
            <span>{{ item.content || "暂无内容" }}</span>
            <em>{{ item.yinlemingcheng || "歌曲已删除" }}</em>
          </button>
          <div v-if="!recentCommentsPreview.length" class="empty-state">暂无评论</div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-head action-head">
          <div>
            <h2>最新文章</h2>
            <p>前台最近展示的内容</p>
          </div>
          <button type="button" @click="go('/articles')">查看</button>
        </div>
        <div class="compact-list">
          <button
            v-for="item in recentArticlesPreview"
            :key="item.id"
            class="list-row"
            type="button"
            @click="openArticle(item)"
          >
            <strong>{{ item.title || "未命名文章" }}</strong>
            <span>{{ item.introduction || "暂无简介" }}</span>
            <em>{{ formatDate(item.addtime) }}</em>
          </button>
          <div v-if="!recentArticlesPreview.length" class="empty-state">暂无文章</div>
        </div>
      </article>
    </section>

    <section class="secondary-grid bottom">
      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>分类热度</h2>
            <p>活跃度最高的音乐分类</p>
          </div>
        </div>
        <div class="bar-list">
          <div v-for="item in categoryBarsPreview" :key="item.name" class="bar-row">
            <div>
              <span>{{ item.name }}</span>
              <strong>{{ formatNumber(item.value) }}</strong>
            </div>
            <i :style="{ width: `${item.percent}%` }"></i>
          </div>
          <div v-if="!categoryBarsPreview.length" class="empty-state">暂无分类数据</div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>热门歌曲</h2>
            <p>按播放和点赞排序</p>
          </div>
        </div>
        <div class="rank-list">
          <button
            v-for="(item, index) in topSongsPreview"
            :key="item.id"
            class="rank-row"
            type="button"
            @click="openSong(item)"
          >
            <b>{{ index + 1 }}</b>
            <span>
              <strong>{{ item.yinlemingcheng || "未命名歌曲" }}</strong>
              <em>{{ formatNumber(item.clicknum) }} 播放 / {{ formatNumber(item.thumbsupnum) }} 赞</em>
            </span>
          </button>
          <div v-if="!topSongsPreview.length" class="empty-state">暂无热门歌曲</div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>创作者排行</h2>
            <p>按播放、点赞和作品数排序</p>
          </div>
        </div>
        <div class="rank-list">
          <div v-for="(item, index) in topCreatorsPreview" :key="item.name" class="rank-row creator">
            <b>{{ index + 1 }}</b>
            <span>
              <strong>{{ item.name || "未知创作者" }}</strong>
              <em>{{ formatNumber(item.songCount) }} 首作品 / {{ formatNumber(item.playCount) }} 播放</em>
            </span>
          </div>
          <div v-if="!topCreatorsPreview.length" class="empty-state">暂无创作者数据</div>
        </div>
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

defineOptions({
  name: "AdminHome",
});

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

const pendingReportsPreview = computed(() => pendingReports.value.slice(0, 4));
const recentCommentsPreview = computed(() => recentComments.value.slice(0, 4));
const recentSongsPreview = computed(() => recentSongs.value.slice(0, 4));
const recentArticlesPreview = computed(() => recentArticles.value.slice(0, 4));
const topSongsPreview = computed(() => topSongs.value.slice(0, 5));
const topCreatorsPreview = computed(() => topCreators.value.slice(0, 5));

const statCards = computed(() => [
  { key: "users", label: "用户总数", value: summary.value.userCount, tip: "注册用户", to: "/users" },
  { key: "songs", label: "音乐作品", value: summary.value.songCount, tip: "平台歌曲", to: "/songs" },
  { key: "pending", label: "待审举报", value: summary.value.pendingReportCount, tip: "需处理", to: { path: "/reports", query: { sfsh: "pending" } } },
  { key: "plays", label: "播放总量", value: summary.value.playCount, tip: "累计播放", to: "/songs" },
  { key: "comments", label: "评论总数", value: summary.value.commentCount, tip: "用户讨论", to: "/comments" },
  { key: "categories", label: "音乐分类", value: summary.value.categoryCount, tip: "分类标签", to: "/categories" },
  { key: "articles", label: "文章资讯", value: summary.value.articleCount, tip: "前台内容", to: "/articles" },
  { key: "admins", label: "管理员数", value: summary.value.adminCount, tip: "后台账号", to: "/admins" },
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
const categoryBarsPreview = computed(() => categoryBars.value.slice(0, 6));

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
  max-width: 1480px;
  display: grid;
  gap: 18px;
  margin: 0 auto;
}

.overview-panel,
.panel,
.metric-grid {
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 10px 24px rgba(51, 65, 85, 0.07);
}

.overview-panel {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 240px;
  gap: 18px;
  padding: 22px 24px;
  background:
    linear-gradient(135deg, rgba(37, 99, 235, 0.08), rgba(20, 184, 166, 0.06)),
    rgba(255, 255, 255, 0.95);
}

.overview-copy {
  min-width: 0;
}

.eyebrow {
  color: #2563eb;
  font-size: 13px;
  font-weight: 700;
}

.overview-copy h1 {
  margin: 6px 0;
  color: #0f172a;
  font-size: 30px;
}

.overview-copy p,
.overview-side span,
.panel-head p,
.metric-card em,
.list-row span,
.rank-row em {
  color: #64748b;
}

.overview-side {
  display: grid;
  align-content: center;
  gap: 8px;
  padding: 14px;
  border-radius: 8px;
  background: rgba(248, 250, 252, 0.9);
}

.overview-side strong {
  color: #0f172a;
  font-size: 24px;
}

button {
  cursor: pointer;
}

.overview-side button,
.action-head button {
  width: fit-content;
  min-width: 70px;
  height: 34px;
  padding: 0 14px;
  border: 0;
  border-radius: 6px;
  color: #fff;
  background: #2563eb;
  font-size: 14px;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0;
  overflow: hidden;
}

.metric-card {
  position: relative;
  min-height: 96px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  grid-template-areas:
    "label tip"
    "value value";
  row-gap: 8px;
  align-content: center;
  padding: 16px 20px 16px 22px;
  border: 0;
  border-right: 1px solid #e7edf5;
  border-bottom: 1px solid #e7edf5;
  background: transparent;
  text-align: left;
}

.metric-card:nth-child(4n) {
  border-right: 0;
}

.metric-card:nth-last-child(-n + 4) {
  border-bottom: 0;
}

.metric-card::before {
  content: "";
  position: absolute;
  left: 0;
  top: 18px;
  bottom: 18px;
  width: 3px;
  border-radius: 999px;
  background: #2563eb;
}

.metric-card:nth-child(2)::before,
.metric-card:nth-child(6)::before {
  background: #14b8a6;
}

.metric-card:nth-child(3)::before,
.metric-card:nth-child(7)::before {
  background: #f59e0b;
}

.metric-card:nth-child(4)::before,
.metric-card:nth-child(8)::before {
  background: #7c3aed;
}

.metric-label {
  grid-area: label;
  color: #526174;
  font-size: 14px;
  font-weight: 600;
}

.metric-card strong {
  grid-area: value;
  color: #0f172a;
  font-size: 30px;
  line-height: 1;
}

.metric-card em {
  grid-area: tip;
  align-self: start;
  justify-self: end;
  padding: 3px 8px;
  border-radius: 999px;
  background: #f6f8fb;
  color: #718096;
  font-size: 12px;
  font-style: normal;
}

.primary-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.7fr) minmax(320px, 0.8fr);
  gap: 14px;
}

.secondary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.panel {
  min-width: 0;
  padding: 18px;
}

.trend-panel,
.focus-panel,
.secondary-grid .panel {
  min-height: 304px;
}

.panel-head {
  min-height: 46px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.panel-head h2 {
  margin: 0;
  color: #0f172a;
  font-size: 18px;
}

.panel-head p {
  margin: 5px 0 0;
  font-size: 13px;
}

.compact-list,
.rank-list,
.bar-list {
  display: grid;
  gap: 10px;
}

.list-row,
.rank-row {
  width: 100%;
  min-height: 52px;
  display: grid;
  gap: 4px;
  padding: 10px 0;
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

.list-row span,
.rank-row em {
  overflow: hidden;
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.list-row em {
  width: fit-content;
  padding: 3px 8px;
  border-radius: 999px;
  color: #b45309;
  background: #fffbeb;
  font-size: 12px;
  font-style: normal;
}

.list-row.important strong {
  color: #b91c1c;
}

.rank-row {
  grid-template-columns: 30px minmax(0, 1fr);
  align-items: center;
}

.rank-row b {
  width: 26px;
  height: 26px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #2563eb;
  background: #eff6ff;
  font-size: 13px;
}

.rank-row span {
  min-width: 0;
  display: grid;
  gap: 4px;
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
  margin-top: 7px;
  border-radius: 999px;
  background: linear-gradient(90deg, #2563eb, #14b8a6);
}

.empty-state {
  min-height: 160px;
  display: grid;
  place-items: center;
  color: #94a3b8;
  font-size: 13px;
}

@media (max-width: 1280px) {
  .metric-grid,
  .secondary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .primary-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .overview-panel,
  .metric-grid,
  .secondary-grid {
    grid-template-columns: 1fr;
  }

  .overview-copy h1 {
    font-size: 26px;
  }
}
</style>
