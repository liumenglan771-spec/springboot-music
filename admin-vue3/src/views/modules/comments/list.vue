<template>
  <div class="main-content comments-page">
    <div class="toolbar-card">
      <el-form :inline="true" :model="searchForm" class="form-content">
        <el-form-item label="用户昵称">
          <el-input v-model="searchForm.nickname" clearable placeholder="用户昵称" />
        </el-form-item>
        <el-form-item label="评论内容">
          <el-input v-model="searchForm.content" clearable placeholder="评论关键词" />
        </el-form-item>
        <el-form-item label="回复状态">
          <el-select v-model="searchForm.replyStatus" clearable placeholder="全部状态" style="width: 150px">
            <el-option label="未回复" value="unreplied" />
            <el-option label="已回复" value="replied" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
          <el-button type="danger" :disabled="!selections.length" @click="deleteRows()">批量删除</el-button>
        </el-form-item>
      </el-form>

      <div v-if="activeFilterTips.length" class="route-filters">
        <span class="filter-label">当前联动筛选</span>
        <span v-for="tip in activeFilterTips" :key="tip" class="filter-chip">{{ tip }}</span>
        <el-button link type="primary" @click="clearRouteFilters">清除</el-button>
      </div>
    </div>

    <el-table
      class="tables comment-table"
      :data="dataList"
      stripe
      v-loading="loading"
      @selection-change="selectionChange"
    >
      <el-table-column type="selection" width="44" />
      <el-table-column label="用户" min-width="150">
        <template #default="{ row }">
          <div class="user-cell">
            <strong>{{ row.nickname || "匿名用户" }}</strong>
            <span>用户 #{{ row.userid || "-" }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="关联作品" min-width="170">
        <template #default="{ row }">
          <div class="song-cell">
            <strong>{{ songTitle(row) }}</strong>
            <span>作品 #{{ row.refid || "-" }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="评论内容" min-width="240">
        <template #default="{ row }">
          <el-tooltip
            effect="dark"
            placement="top-start"
            :disabled="!isLongText(row.content)"
            :content="row.content || '-'"
          >
            <div class="text-cell">{{ row.content || "-" }}</div>
          </el-tooltip>
        </template>
      </el-table-column>
      <el-table-column
        label="互动"
        width="138"
        align="center"
        header-align="center"
        class-name="interaction-column"
      >
        <template #default="{ row }">
          <div class="reply-status-cell">
            <el-tag class="admin-reply-tag" :type="hasReply(row) ? 'success' : 'warning'" size="small">
              {{ hasReply(row) ? "管理员已回" : "管理员未回" }}
            </el-tag>
            <span class="user-reply-count">{{ userReplyCount(row) }} 条用户回复</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="评论时间" width="170">
        <template #default="{ row }">{{ timeText(row) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="174">
        <template #default="{ row }">
          <div class="row-actions">
            <el-button size="small" type="primary" link @click="openDetail(row)">详情</el-button>
            <el-button size="small" type="success" link @click="openReply(row)">{{ hasReply(row) ? "改回复" : "回复" }}</el-button>
            <el-button size="small" type="danger" link @click="deleteRows(row.id)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      class="pages pagination-content"
      layout="total, sizes, prev, pager, next, jumper"
      :current-page="pageIndex"
      :page-size="pageSize"
      :page-sizes="[10, 20, 50, 100]"
      :total="total"
      @size-change="sizeChange"
      @current-change="pageChange"
    />

    <el-drawer
      v-model="detailVisible"
      class="comment-detail-drawer"
      direction="rtl"
      size="min(640px, 94vw)"
      :with-header="false"
    >
      <div v-loading="detailLoading" class="detail-panel" v-if="selectedComment">
        <header class="detail-head">
          <div>
            <el-tag :type="hasReply(selectedComment) ? 'success' : 'warning'">
              {{ hasReply(selectedComment) ? "已回复" : "未回复" }}
            </el-tag>
            <h2>{{ selectedComment.nickname || "匿名用户" }}</h2>
            <p>{{ songTitle(selectedComment) }}</p>
          </div>
          <el-button circle @click="detailVisible = false">×</el-button>
        </header>

        <section class="detail-summary">
          <div>
            <span>评论时间</span>
            <strong>{{ timeText(selectedComment) }}</strong>
          </div>
          <div>
            <span>用户 ID</span>
            <strong>{{ selectedComment.userid || "-" }}</strong>
          </div>
          <div>
            <span>作品 ID</span>
            <strong>{{ selectedComment.refid || "-" }}</strong>
          </div>
        </section>

        <section class="detail-section">
          <h3>评论内容</h3>
          <dl>
            <div>
              <dt>评论用户</dt>
              <dd>{{ selectedComment.nickname || "匿名用户" }}</dd>
            </div>
            <div>
              <dt>内容</dt>
              <dd class="long-text">{{ selectedComment.content || "-" }}</dd>
            </div>
          </dl>
        </section>

        <section class="detail-section">
          <h3>关联作品</h3>
          <dl>
            <div>
              <dt>作品名称</dt>
              <dd>{{ songTitle(selectedComment) }}</dd>
            </div>
            <div>
              <dt>作品作者</dt>
              <dd>{{ songOwnerText(selectedComment) }}</dd>
            </div>
          </dl>
        </section>

        <section class="detail-section user-reply-section">
          <h3>评论下的用户回复</h3>
          <div v-if="userReplies(selectedComment).length" class="user-reply-list">
            <article v-for="reply in userReplies(selectedComment)" :key="reply.id" class="user-reply-item">
              <div>
                <strong>{{ reply.nickname || "匿名用户" }}</strong>
                <span>{{ reply.replyTime || reply.addtime || "-" }}</span>
              </div>
              <p>{{ reply.content || "-" }}</p>
            </article>
          </div>
          <el-empty v-else description="暂无用户回复" :image-size="72" />
        </section>

        <section class="detail-section reply-card">
          <h3>管理员回复</h3>
          <el-form :model="replyForm" label-position="top">
            <el-form-item label="回复内容">
              <el-input
                v-model="replyForm.reply"
                type="textarea"
                :rows="5"
                placeholder="填写回复内容，会显示在评论详情中。"
              />
            </el-form-item>
            <div class="detail-actions">
              <el-button @click="detailVisible = false">关闭</el-button>
              <el-button type="primary" :loading="replySubmitting" @click="submitReply">保存回复</el-button>
            </div>
          </el-form>
        </section>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";

import http from "@/utils/http";

const route = useRoute();
const router = useRouter();
const loading = ref(false);
const detailVisible = ref(false);
const detailLoading = ref(false);
const replySubmitting = ref(false);
const selectedComment = ref(null);
const dataList = ref([]);
const selections = ref([]);
const activeFilterTips = ref([]);
const pageIndex = ref(1);
const pageSize = ref(10);
const total = ref(0);

const searchForm = reactive({
  nickname: "",
  content: "",
  replyStatus: "",
});

const replyForm = reactive({
  id: "",
  reply: "",
});

function buildParams() {
  const params = { page: pageIndex.value, limit: pageSize.value };
  if (route.query.id) params.id = route.query.id;
  if (route.query.refid) params.refid = route.query.refid;
  if (searchForm.nickname) params.nickname = `%${searchForm.nickname}%`;
  if (searchForm.content) params.content = `%${searchForm.content}%`;
  if (searchForm.replyStatus) params.replyStatus = searchForm.replyStatus;
  return params;
}

async function getDataList() {
  loading.value = true;
  try {
    const { data } = await http({ url: "comments/page", method: "get", params: buildParams() });
    if (data?.code === 0) {
      const rows = data.data?.list || [];
      await hydrateSongTitles(rows);
      await hydrateUserReplies(rows);
      dataList.value = rows;
      total.value = Number(data.data?.total || 0);
      if (route.query.id && dataList.value.length === 1) {
        openDetail(dataList.value[0]);
      }
      return;
    }
    ElMessage.error(data?.msg || "加载评论失败");
  } finally {
    loading.value = false;
  }
}

function search() {
  pageIndex.value = 1;
  getDataList();
}

function resetSearch() {
  searchForm.nickname = "";
  searchForm.content = "";
  searchForm.replyStatus = "";
  if (route.query.id) {
    router.replace({ path: "/comments", query: { ...route.query, id: undefined } });
  }
  search();
}

function selectionChange(rows) {
  selections.value = rows;
}

function sizeChange(size) {
  pageSize.value = size;
  pageIndex.value = 1;
  getDataList();
}

function pageChange(page) {
  pageIndex.value = page;
  getDataList();
}

function openDetail(row) {
  selectedComment.value = { ...row };
  syncReplyForm(row);
  detailVisible.value = true;
  loadCommentDetail(row.id);
}

function openReply(row) {
  openDetail(row);
}

async function loadCommentDetail(id) {
  if (!id) return;
  detailLoading.value = true;
  try {
    const { data } = await http({ url: `comments/info/${id}`, method: "get" });
    if (data?.code === 0) {
      const detail = { ...selectedComment.value, ...(data.data || {}) };
      await hydrateSongTitles([detail]);
      await hydrateUserReplies([detail], true);
      selectedComment.value = detail;
      syncReplyForm(selectedComment.value);
    }
  } finally {
    detailLoading.value = false;
  }
}

function syncReplyForm(row) {
  replyForm.id = row?.id || "";
  replyForm.reply = row?.reply || "";
}

async function submitReply() {
  if (!replyForm.id || replySubmitting.value) return;
  replySubmitting.value = true;
  try {
    const payload = { id: replyForm.id, reply: replyForm.reply || "" };
    const { data } = await http({ url: "comments/update", method: "post", data: payload });
    if (data?.code === 0) {
      ElMessage.success("回复已保存");
      if (selectedComment.value?.id === replyForm.id) {
        selectedComment.value = { ...selectedComment.value, reply: replyForm.reply || "" };
      }
      getDataList();
      return;
    }
    ElMessage.error(data?.msg || "保存回复失败");
  } finally {
    replySubmitting.value = false;
  }
}

function deleteRows(id) {
  const ids = id ? [Number(id)] : selections.value.map((item) => Number(item.id));
  if (!ids.length) return;
  ElMessageBox.confirm(`确定删除选中的 ${ids.length} 条评论吗？`, "提示", {
    confirmButtonText: "删除",
    cancelButtonText: "取消",
    type: "warning",
  }).then(async () => {
    const { data } = await http({ url: "comments/delete", method: "post", data: ids });
    if (data?.code === 0) {
      ElMessage.success("删除成功");
      if (detailVisible.value && ids.includes(Number(selectedComment.value?.id))) {
        detailVisible.value = false;
      }
      getDataList();
      return;
    }
    ElMessage.error(data?.msg || "删除失败");
  });
}

function hasReply(row) {
  return String(row?.reply || "").trim().length > 0;
}

function userReplies(row) {
  return Array.isArray(row?.userReplies)
    ? row.userReplies
    : Array.isArray(row?.replies)
      ? row.replies
      : [];
}

function userReplyCount(row) {
  const count = Number(row?.userReplyCount ?? row?.replyCount ?? userReplies(row).length ?? 0);
  return Number.isFinite(count) ? count : 0;
}

function isLongText(value) {
  return String(value || "").length > 36;
}

function timeText(row) {
  return row?.commentTime || row?.addtime || "-";
}

function songTitle(row) {
  return rawSongTitle(row)
    || "未命名作品";
}

function songOwnerText(row) {
  const name = String(row?.songOwnerName || row?.songownername || row?.yonghuxingming || row?.YONGHUXINGMING || "").trim();
  const account = String(row?.songOwnerAccount || row?.songowneraccount || row?.yonghuzhanghao || row?.YONGHUZHANGHAO || "").trim();
  if (name && account) return `${name}（${account}）`;
  return name || account || "-";
}

function rawSongTitle(row) {
  return String(
    row?.songTitle
      || row?.songtitle
      || row?.yinlemingcheng
      || row?.YINLEMINGCHENG
      || ""
  ).trim();
}

async function hydrateSongTitles(rows) {
  const refIds = [...new Set(
    rows
      .filter((row) => row?.refid && !rawSongTitle(row))
      .map((row) => String(row.refid))
  )];
  if (!refIds.length) return;

  const results = await Promise.all(refIds.map(async (id) => {
    try {
      return [id, await fetchSongById(id)];
    } catch {
      return [id, null];
    }
  }));
  const songMap = new Map(results);

  rows.forEach((row) => {
    const song = songMap.get(String(row?.refid));
    if (!song) return;
    const title = rawSongTitle(song);
    if (title) {
      row.songTitle = title;
      row.yinlemingcheng = title;
    }
    row.songOwnerName = song.yonghuxingming || song.YONGHUXINGMING || row.songOwnerName;
    row.songOwnerAccount = song.yonghuzhanghao || song.YONGHUZHANGHAO || row.songOwnerAccount;
  });
}

async function hydrateUserReplies(rows, force = false) {
  const targets = rows.filter((row) => row?.id && row?.refid && (force || !Array.isArray(row.userReplies)));
  if (!targets.length) return;
  const groupedBySong = new Map();
  targets.forEach((row) => {
    const songId = String(row.refid);
    if (!groupedBySong.has(songId)) groupedBySong.set(songId, []);
    groupedBySong.get(songId).push(row);
  });

  await Promise.all([...groupedBySong.entries()].map(async ([songId, songRows]) => {
    try {
      const { data } = await http({
        url: `/api/public/songs/${songId}/comments`,
        method: "get",
        params: { page: 1, limit: 100 },
      });
      if (data?.code !== 0) return;
      const commentMap = new Map((data.data?.list || []).map((item) => [String(item.id), item]));
      songRows.forEach((row) => {
        const matched = commentMap.get(String(row.id));
        if (!matched) return;
        row.userReplies = matched.replies || [];
        row.userReplyCount = Number(matched.replyCount ?? row.userReplies.length ?? 0);
      });
    } catch {
      // User replies are secondary metadata; the main comment list should still render.
    }
  }));
}

async function fetchSongById(id) {
  const { data } = await http({ url: "songs/query", method: "get", params: { id } });
  if (data?.code === 0 && data.data) {
    return data.data;
  }
  const pageResponse = await http({ url: "songs/page", method: "get", params: { page: 1, limit: 1, id } });
  if (pageResponse.data?.code === 0) {
    return pageResponse.data.data?.list?.[0] || null;
  }
  return null;
}

function syncRouteFilters() {
  searchForm.nickname = route.query.nickname ? String(route.query.nickname) : "";
  searchForm.content = route.query.content ? String(route.query.content) : "";
  activeFilterTips.value = [
    route.query.id ? `评论ID: ${route.query.id}` : "",
    route.query.refid ? `作品ID: ${route.query.refid}` : "",
    route.query.nickname ? `昵称: ${route.query.nickname}` : "",
    route.query.content ? `评论关键词: ${route.query.content}` : "",
  ].filter(Boolean);
}

function clearRouteFilters() {
  router.push({ path: "/comments" }).then(() => {
    syncRouteFilters();
    search();
  });
}

onMounted(() => {
  syncRouteFilters();
  getDataList();
});

watch(
  () => route.fullPath,
  () => {
    syncRouteFilters();
    getDataList();
  }
);
</script>

<style lang="scss" scoped>
.comments-page {
  display: grid;
  gap: 14px;
}

.toolbar-card {
  padding: 14px 16px 0;
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 10px 24px rgba(51, 65, 85, 0.06);
}

.form-content {
  margin-bottom: 0;
}

.form-content :deep(.el-form-item) {
  margin-right: 14px;
  margin-bottom: 14px;
}

.route-filters {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  margin: 0 0 14px;
  padding: 10px 12px;
  border-radius: 8px;
  background: rgba(37, 99, 235, 0.06);
}

.filter-label {
  color: #1d4ed8;
  font-size: 13px;
  font-weight: 700;
}

.filter-chip {
  padding: 4px 10px;
  border-radius: 999px;
  color: #334155;
  font-size: 12px;
  background: rgba(255, 255, 255, 0.9);
}

.comment-table {
  width: 100%;
  border: 1px solid rgba(148, 163, 184, 0.12);
  border-radius: 8px;
  overflow: hidden;
}

.user-cell,
.song-cell {
  display: grid;
  gap: 4px;
  min-width: 0;
}

.user-cell strong,
.song-cell strong {
  color: #0f172a;
}

.user-cell span,
.song-cell span,
.text-cell {
  color: #64748b;
  font-size: 13px;
}

.text-cell {
  overflow: hidden;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  word-break: break-word;
}

.comment-table :deep(.interaction-column .cell) {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 54px;
  padding: 6px 8px;
}

.reply-status-cell {
  width: 108px;
  min-height: 44px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin: 0 auto;
  text-align: center;
}

.admin-reply-tag {
  width: 78px;
  justify-content: center;
}

.user-reply-count {
  display: block;
  width: 100%;
  color: #64748b;
  font-size: 12px;
  line-height: 16px;
  white-space: nowrap;
}

.row-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
}

.pages {
  text-align: right;
}

:deep(.comment-detail-drawer .el-drawer__body) {
  padding: 0;
  background: #f6f8fb;
}

.detail-panel {
  min-height: 100%;
  display: grid;
  align-content: start;
  gap: 14px;
  padding: 20px;
  box-sizing: border-box;
}

.detail-head,
.detail-summary,
.detail-section {
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 12px 26px rgba(51, 65, 85, 0.06);
}

.detail-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 18px;
}

.detail-head h2 {
  margin: 10px 0 4px;
  color: #0f172a;
  font-size: 24px;
}

.detail-head p {
  margin: 0;
  color: #64748b;
}

.detail-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  padding: 16px 18px;
}

.detail-summary div {
  display: grid;
  gap: 8px;
}

.detail-summary span,
.detail-section dt {
  color: #718096;
  font-size: 13px;
}

.detail-summary strong {
  color: #172a3c;
  font-size: 14px;
  overflow-wrap: anywhere;
}

.detail-section {
  padding: 18px;
}

.detail-section h3 {
  margin: 0 0 14px;
  color: #0f172a;
  font-size: 18px;
}

.detail-section dl {
  display: grid;
  gap: 14px;
  margin: 0;
}

.detail-section dl div {
  display: grid;
  gap: 6px;
}

.detail-section dd {
  margin: 0;
  color: #243447;
  line-height: 1.7;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
  word-break: break-word;
}

.detail-section dd.long-text {
  max-height: 180px;
  overflow-y: auto;
  padding: 10px 12px;
  border-radius: 8px;
  background: #f8fafc;
  border: 1px solid #e7edf5;
}

.user-reply-section :deep(.el-empty) {
  padding: 12px 0;
}

.user-reply-list {
  display: grid;
  gap: 10px;
}

.user-reply-item {
  padding: 12px;
  border: 1px solid #e5edf6;
  border-radius: 8px;
  background: #f8fafc;
}

.user-reply-item div {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.user-reply-item strong {
  color: #172a3c;
  font-size: 14px;
}

.user-reply-item span {
  color: #718096;
  font-size: 12px;
  white-space: nowrap;
}

.user-reply-item p {
  margin: 8px 0 0;
  color: #243447;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
}

.reply-card {
  position: sticky;
  bottom: 0;
}

.detail-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

@media (max-width: 960px) {
  .detail-summary {
    grid-template-columns: 1fr;
  }
}
</style>
