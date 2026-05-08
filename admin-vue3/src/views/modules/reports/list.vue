<template>
  <div class="main-content reports-page">
    <div class="toolbar-card">
      <el-form :inline="true" :model="searchForm" class="form-content">
        <el-form-item label="举报类型">
          <el-select v-model="searchForm.reporttype" clearable placeholder="全部举报" style="width: 160px">
            <el-option
              v-for="item in reportTypeOptions"
              :key="item.value || 'all'"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="举报对象">
          <el-input v-model="searchForm.yinlemingcheng" clearable placeholder="歌曲名称 / 关联内容" />
        </el-form-item>
        <el-form-item label="处理状态">
          <el-select v-model="searchForm.sfsh" clearable placeholder="处理状态" style="width: 160px">
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已驳回" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
          <el-button type="danger" :disabled="!selections.length" @click="deleteRows()">批量删除</el-button>
        </el-form-item>
      </el-form>
    </div>

    <el-table
      class="tables report-table"
      :data="dataList"
      stripe
      v-loading="loading"
      @selection-change="selectionChange"
    >
      <el-table-column type="selection" width="44" />
      <el-table-column label="类型" width="96">
        <template #default="{ row }">
          <el-tag :type="isCommentReport(row) ? 'warning' : 'primary'">
            {{ reportTypeText(row.reporttype) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="举报对象" min-width="170">
        <template #default="{ row }">
          <div class="target-cell">
            <strong>{{ targetTitle(row) }}</strong>
            <span>{{ targetMeta(row) }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="被举报内容" min-width="190">
        <template #default="{ row }">
          <div class="content-cell">
            <el-tooltip
              effect="dark"
              placement="top-start"
              :disabled="!isLongText(targetContent(row))"
              :content="targetContent(row)"
            >
              <span>{{ targetContent(row) }}</span>
            </el-tooltip>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="举报原因" min-width="140">
        <template #default="{ row }">
          <el-tooltip
            effect="dark"
            placement="top-start"
            :disabled="!isLongText(row.jubaoyuanyin)"
            :content="row.jubaoyuanyin || '-'"
          >
            <div class="reason-cell">{{ row.jubaoyuanyin || "-" }}</div>
          </el-tooltip>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="96">
        <template #default="{ row }">
          <el-tag :type="statusTagType(row.sfsh)">{{ statusText(row.sfsh) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="124">
        <template #default="{ row }">
          <div class="row-actions">
            <el-button size="small" type="primary" link @click="openDetail(row)">详情</el-button>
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
      class="report-detail-drawer"
      direction="rtl"
      size="min(640px, 94vw)"
      :with-header="false"
    >
      <div v-loading="detailLoading" class="detail-panel" v-if="selectedReport">
        <header class="detail-head">
          <div>
            <el-tag :type="isCommentReport(selectedReport) ? 'warning' : 'primary'">
              {{ reportTypeText(selectedReport.reporttype) }}
            </el-tag>
            <h2>{{ targetTitle(selectedReport) }}</h2>
            <p>{{ isCommentReport(selectedReport) ? "评论举报详情" : "作品举报详情" }}</p>
          </div>
          <el-button circle @click="detailVisible = false">×</el-button>
        </header>

        <section class="detail-summary">
          <div>
            <span>处理状态</span>
            <el-tag :type="statusTagType(selectedReport.sfsh)">{{ statusText(selectedReport.sfsh) }}</el-tag>
          </div>
          <div>
            <span>举报时间</span>
            <strong>{{ reportTimeText(selectedReport) }}</strong>
          </div>
          <div>
            <span>举报人</span>
            <strong>{{ reporterText(selectedReport) }}</strong>
          </div>
        </section>

        <section class="detail-section">
          <h3>被举报对象</h3>
          <dl>
            <div>
              <dt>{{ isCommentReport(selectedReport) ? "关联歌曲" : "作品名称" }}</dt>
              <dd>{{ targetTitle(selectedReport) }}</dd>
            </div>
            <div>
              <dt>{{ targetIdLabel(selectedReport) }}</dt>
              <dd>{{ targetIdText(selectedReport) }}</dd>
            </div>
            <div v-if="isCommentReport(selectedReport)">
              <dt>评论发布时间</dt>
              <dd>{{ selectedReport.commentPublishTime || "-" }}</dd>
            </div>
            <div>
              <dt>{{ targetContentLabel(selectedReport) }}</dt>
              <dd class="long-text">{{ targetContent(selectedReport) }}</dd>
            </div>
            <div>
              <dt>被举报用户</dt>
              <dd>{{ reportedUserText(selectedReport) }}</dd>
            </div>
          </dl>
        </section>

        <section class="detail-section">
          <h3>举报说明</h3>
          <dl>
            <div>
              <dt>举报原因</dt>
              <dd class="long-text">{{ selectedReport.jubaoyuanyin || "-" }}</dd>
            </div>
            <div>
              <dt>补充说明</dt>
              <dd class="long-text">{{ reportDetailText(selectedReport) }}</dd>
            </div>
          </dl>
        </section>

        <section class="detail-section audit-card">
          <h3>处理结果</h3>
          <el-form :model="auditForm" label-position="top">
            <el-form-item label="处理状态">
              <el-select v-model="auditForm.sfsh" style="width: 100%">
                <el-option label="已通过" value="approved" />
                <el-option label="已驳回" value="rejected" />
              </el-select>
            </el-form-item>
            <el-form-item label="处理回复">
              <el-input v-model="auditForm.shhf" type="textarea" :rows="4" placeholder="填写处理意见，会在详情中保留。" />
            </el-form-item>
            <div class="detail-actions">
              <el-button @click="detailVisible = false">关闭</el-button>
              <el-button type="primary" :loading="auditSubmitting" @click="submitAudit">保存处理</el-button>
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
const auditSubmitting = ref(false);
const selectedReport = ref(null);
const dataList = ref([]);
const selections = ref([]);
const pageIndex = ref(1);
const pageSize = ref(10);
const total = ref(0);

const reportTypeOptions = [
  { label: "全部举报", value: "" },
  { label: "作品举报", value: "song" },
  { label: "评论举报", value: "comment" },
];

const searchForm = reactive({
  yinlemingcheng: "",
  reporttype: "",
  sfsh: "",
});

const auditForm = reactive({
  id: "",
  reporttype: "song",
  sfsh: "approved",
  shhf: "",
});

function buildParams() {
  const params = { page: pageIndex.value, limit: pageSize.value, sort: "id" };
  if (searchForm.yinlemingcheng) params.yinlemingcheng = `%${searchForm.yinlemingcheng}%`;
  if (searchForm.reporttype) params.reporttype = searchForm.reporttype;
  if (searchForm.sfsh) params.sfsh = searchForm.sfsh;
  return params;
}

async function getDataList() {
  loading.value = true;
  try {
    const { data } = await http({ url: "reports/page", method: "get", params: buildParams() });
    if (data?.code === 0) {
      dataList.value = data.data?.list || [];
      total.value = Number(data.data?.total || 0);
      return;
    }
    ElMessage.error(data?.msg || "加载举报失败");
  } finally {
    loading.value = false;
  }
}

function search() {
  pageIndex.value = 1;
  getDataList();
}

function resetSearch() {
  searchForm.yinlemingcheng = "";
  searchForm.reporttype = "";
  searchForm.sfsh = "";
  router.replace({ path: "/reports" });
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
  selectedReport.value = { ...row };
  syncAuditForm(row);
  detailVisible.value = true;
  loadReportDetail(row.id);
}

async function loadReportDetail(id) {
  if (!id) return;
  detailLoading.value = true;
  try {
    const { data } = await http({ url: `reports/info/${id}`, method: "get" });
    if (data?.code === 0) {
      selectedReport.value = { ...selectedReport.value, ...(data.data || {}) };
      syncAuditForm(selectedReport.value);
    }
  } finally {
    detailLoading.value = false;
  }
}

function syncAuditForm(row) {
  Object.assign(auditForm, {
    id: row.id,
    reporttype: normalizeReportType(row.reporttype),
    sfsh: row.sfsh === "rejected" ? "rejected" : "approved",
    shhf: row.shhf || "",
  });
}

async function submitAudit() {
  if (!auditForm.id || auditSubmitting.value) return;
  auditSubmitting.value = true;
  try {
    const { data } = await http({
      url: "reports/audit",
      method: "post",
      data: { id: auditForm.id, sfsh: auditForm.sfsh, shhf: auditForm.shhf || "" },
    });
    if (data?.code === 0) {
      ElMessage.success("举报已更新");
      if (selectedReport.value?.id === auditForm.id) {
        selectedReport.value = {
          ...selectedReport.value,
          sfsh: auditForm.sfsh,
          shhf: auditForm.shhf || "",
        };
      }
      getDataList();
      return;
    }
    ElMessage.error(data?.msg || "审核失败");
  } finally {
    auditSubmitting.value = false;
  }
}

function deleteRows(id) {
  const ids = id ? [Number(id)] : selections.value.map((item) => Number(item.id));
  if (!ids.length) return;
  ElMessageBox.confirm(`确定删除选中的 ${ids.length} 条举报记录吗？`, "提示", {
    confirmButtonText: "删除",
    cancelButtonText: "取消",
    type: "warning",
  }).then(async () => {
    const { data } = await http({ url: "reports/delete", method: "post", data: ids });
    if (data?.code === 0) {
      ElMessage.success("删除成功");
      if (detailVisible.value && ids.includes(Number(selectedReport.value?.id))) {
        detailVisible.value = false;
      }
      getDataList();
      return;
    }
    ElMessage.error(data?.msg || "删除失败");
  });
}

function normalizeReportType(type) {
  return String(type || "").toLowerCase() === "comment" ? "comment" : "song";
}

function isCommentReport(row) {
  return normalizeReportType(row?.reporttype) === "comment";
}

function reportTypeText(type) {
  return normalizeReportType(type) === "comment" ? "评论举报" : "作品举报";
}

function targetTitle(row) {
  return row?.yinlemingcheng || "未命名作品";
}

function targetMeta(row) {
  return isCommentReport(row)
    ? `评论 #${row?.commentid || "-"} / 作品 #${row?.songid || "-"}`
    : `作品 #${row?.songid || "-"}`;
}

function targetIdLabel(row) {
  return isCommentReport(row) ? "评论 ID / 作品 ID" : "作品 ID";
}

function targetIdText(row) {
  return isCommentReport(row)
    ? `${row?.commentid || "-"} / ${row?.songid || "-"}`
    : row?.songid || "-";
}

function targetContentLabel(row) {
  return isCommentReport(row) ? "被举报评论" : "作品简介";
}

function targetContent(row) {
  const content = String(row?.shipinjianjie || "").trim();
  if (isCommentReport(row)) {
    return content || "暂无评论内容";
  }
  return content || "暂无作品简介";
}

function reportedUserText(row) {
  const account = String(row?.yonghuzhanghao || "").trim();
  const name = String(row?.yonghuxingming || "").trim();
  const fallback = row?.userid ? `用户 #${row.userid}` : "-";
  if (name && account) return `${name}（${account}）`;
  return name || account || fallback;
}

function reporterText(row) {
  const label = String(row?.reporterLabel || "").trim();
  const account = String(row?.reporterUsername || "").trim();
  const name = String(row?.reporterName || "").trim();
  if (label) return account && label !== account ? `${label}（${account}）` : label;
  if (name && account) return `${name}（${account}）`;
  return name || account || "详情加载后显示";
}

function reportDetailText(row) {
  const reason = String(row?.jubaoyuanyin || "").trim();
  const detail = String(row?.liyou || "").trim();
  if (!detail || detail === reason) return "用户未填写额外说明";
  return detail;
}

function statusText(status) {
  if (status === "approved") return "已通过";
  if (status === "rejected") return "已驳回";
  return "待审核";
}

function statusTagType(status) {
  if (status === "approved") return "success";
  if (status === "rejected") return "danger";
  return "warning";
}

function reportTimeText(row) {
  return row?.reportTime || row?.addtime || row?.fabushijian || "-";
}

function isLongText(value) {
  return String(value || "").length > 36;
}

function syncRouteFilters() {
  searchForm.yinlemingcheng = route.query.yinlemingcheng ? String(route.query.yinlemingcheng) : "";
  searchForm.reporttype = route.query.reporttype ? String(route.query.reporttype) : "";
  searchForm.sfsh = route.query.sfsh ? String(route.query.sfsh) : "";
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
.reports-page {
  display: grid;
  gap: 14px;
}

.toolbar-card {
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 10px 24px rgba(51, 65, 85, 0.06);
}

.target-cell strong {
  display: block;
  color: #0f172a;
}

.target-cell span,
.content-cell span,
.reason-cell {
  color: #64748b;
  font-size: 13px;
}

.toolbar-card {
  padding: 14px 16px 0;
}

.form-content {
  margin-bottom: 0;
}

.form-content :deep(.el-form-item) {
  margin-right: 14px;
  margin-bottom: 14px;
}

.report-table {
  width: 100%;
  border: 1px solid rgba(148, 163, 184, 0.12);
  border-radius: 8px;
  overflow: hidden;
}

.target-cell,
.content-cell {
  display: grid;
  gap: 4px;
  min-width: 0;
}

.content-cell span,
.reason-cell {
  overflow: hidden;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  word-break: break-word;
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

:deep(.report-detail-drawer .el-drawer__body) {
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

.audit-card {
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
