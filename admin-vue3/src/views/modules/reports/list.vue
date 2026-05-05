<template>
  <div class="main-content">
    <div v-if="showList">
      <el-form :inline="true" :model="searchForm" class="form-content">
        <el-form-item label="歌曲">
          <el-input v-model="searchForm.yinlemingcheng" clearable placeholder="歌曲名称" />
        </el-form-item>
        <el-form-item label="审核状态">
          <el-select v-model="searchForm.sfsh" clearable placeholder="审核状态" style="width: 160px">
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已驳回" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
          <el-button type="danger" :disabled="!selections.length" @click="deleteRows()">删除</el-button>
        </el-form-item>
      </el-form>

      <el-table
        class="tables"
        :data="dataList"
        border
        stripe
        v-loading="loading"
        @selection-change="selectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="yinlemingcheng" label="歌曲" min-width="140" />
        <el-table-column prop="jubaoyuanyin" label="举报原因" min-width="160" />
        <el-table-column label="审核状态" width="120">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.sfsh)">{{ statusText(row.sfsh) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="shhf" label="回复" min-width="160" />
        <el-table-column label="举报时间" min-width="150">
          <template #default="{ row }">{{ row.reportTime || row.addtime || "-" }}</template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openDetail(row)">详情</el-button>
            <el-button size="small" type="primary" @click="openAudit(row)">审核</el-button>
            <el-button size="small" type="danger" @click="deleteRows(row.id)">删除</el-button>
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
    </div>

    <add-or-update v-else ref="addOrUpdate" @saved="closeForm(true)" @cancel="closeForm(false)" />

    <el-dialog v-model="auditVisible" title="审核举报" width="520px">
      <el-form :model="auditForm" label-width="90px">
        <el-form-item label="审核状态">
          <el-select v-model="auditForm.sfsh" style="width: 100%">
            <el-option label="已通过" value="approved" />
            <el-option label="已驳回" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item label="回复">
          <el-input v-model="auditForm.shhf" type="textarea" :rows="5" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="auditVisible = false">取消</el-button>
        <el-button type="primary" :loading="auditSubmitting" @click="submitAudit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { nextTick, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";

import AddOrUpdate from "./add-or-update.vue";
import http from "@/utils/http";

const route = useRoute();
const router = useRouter();
const addOrUpdate = ref(null);
const showList = ref(true);
const loading = ref(false);
const auditVisible = ref(false);
const auditSubmitting = ref(false);
const dataList = ref([]);
const selections = ref([]);
const pageIndex = ref(1);
const pageSize = ref(10);
const total = ref(0);

const searchForm = reactive({
  yinlemingcheng: "",
  sfsh: "",
});

const auditForm = reactive({
  id: "",
  sfsh: "approved",
  shhf: "",
});

function buildParams() {
  const params = { page: pageIndex.value, limit: pageSize.value, sort: "id" };
  if (searchForm.yinlemingcheng) params.yinlemingcheng = `%${searchForm.yinlemingcheng}%`;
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
  showList.value = false;
  nextTick(() => addOrUpdate.value?.init(row.id, "info"));
}

function closeForm(shouldRefresh) {
  showList.value = true;
  if (shouldRefresh) getDataList();
}

function openAudit(row) {
  Object.assign(auditForm, {
    id: row.id,
    sfsh: row.sfsh === "rejected" ? "rejected" : "approved",
    shhf: row.shhf || "",
  });
  auditVisible.value = true;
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
      auditVisible.value = false;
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
  ElMessageBox.confirm(`确定删除选中的 ${ids.length} 条举报记录吗?`, "提示", {
    confirmButtonText: "删除",
    cancelButtonText: "取消",
    type: "warning",
  }).then(async () => {
    const { data } = await http({ url: "reports/delete", method: "post", data: ids });
    if (data?.code === 0) {
      ElMessage.success("删除成功");
      getDataList();
      return;
    }
    ElMessage.error(data?.msg || "删除失败");
  });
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

function syncRouteFilters() {
  searchForm.yinlemingcheng = route.query.yinlemingcheng ? String(route.query.yinlemingcheng) : "";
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
.form-content {
  margin-bottom: 14px;
}

.pages {
  margin-top: 14px;
  text-align: right;
}
</style>
