<template>
  <div class="main-content">
    <div v-if="showFlag">
      <el-form :inline="true" :model="searchForm" class="form-content">
        <div v-if="activeFilterTips.length" class="route-filters">
          <span class="filter-label">当前联动筛选</span>
          <span v-for="tip in activeFilterTips" :key="tip" class="filter-chip">{{ tip }}</span>
          <el-button link type="primary" @click="clearRouteFilters">清除</el-button>
        </div>
        <el-row
          :gutter="20"
          class="slt"
          :style="{
            justifyContent:
              contents.searchBoxPosition == '1'
                ? 'flex-start'
                : contents.searchBoxPosition == '2'
                  ? 'center'
                  : 'flex-end'
          }"
        >
          <admin-search-select-field
            v-model="searchForm.categories"
            item-class="select"
            label="音乐分类"
            placeholder="请选择音乐分类"
            :options="categoryOptions"
          />
          <admin-search-text-field
            v-model="searchForm.yinlemingcheng"
            :contents="contents"
            label="音乐名称"
            placeholder="音乐名称"
          />
          <admin-search-select-field
            v-model="searchForm.quyu"
            item-class="select"
            label="区域"
            placeholder="请选择区域"
            :options="quyuOptions"
          />
          <admin-search-select-field
            v-model="searchForm.audit_status"
            item-class="select"
            label="审核状态"
            placeholder="请选择审核状态"
            :options="auditStatusOptions"
            option-label-key="label"
            option-value-key="value"
          />
          <admin-search-actions
            :icon-flag="contents.searchBtnIcon"
            :icon-position="contents.searchBtnIconPosition"
            :font-flag="contents.searchBtnFont"
            @search="search()"
            @reset="resetSearch()"
          />
        </el-row>

        <admin-list-toolbar
          :position="contents.btnAdAllBoxPosition"
          :icon-flag="contents.btnAdAllIcon"
          :icon-position="contents.btnAdAllIconPosition"
          :font-flag="contents.btnAdAllFont"
          :show-add="isAuth('songs', '新增')"
          :show-delete="isAuth('songs', '删除') && contents.tableSelection"
          :delete-disabled="dataListSelections.length <= 0"
          @add="addOrUpdateHandler()"
          @delete="deleteHandler()"
        />
      </el-form>

      <div ref="tableContentRef" class="table-content">
        <el-table
          v-if="isAuth('songs', '查看')"
          class="tables"
          :size="contents.tableSize"
          :show-header="contents.tableShowHeader"
          :header-row-style="headerRowStyle"
          :header-cell-style="headerCellStyle"
          :border="contents.tableBorder"
          :fit="contents.tableFit"
          :stripe="contents.tableStripe"
          :style="{ width: '100%', fontSize: contents.tableContentFontSize, color: contents.tableContentFontColor }"
          :height="tableHeight"
          :data="dataList"
          v-loading="dataListLoading"
          @selection-change="selectionChangeHandler"
        >
          <el-table-column
            v-if="contents.tableSelection"
            type="selection"
            :header-align="contents.tableAlign"
            align="center"
            width="50"
            fixed="left"
          />
          <el-table-column
            v-if="contents.tableIndex"
            type="index"
            label="序号"
            :align="contents.tableAlign"
            width="64"
            fixed="left"
          />
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            prop="categories"
            label="音乐分类"
            min-width="100"
          />
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            prop="yinlemingcheng"
            label="音乐名称"
            min-width="120"
          />
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            prop="quyu"
            label="区域"
            min-width="90"
          />
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            prop="shipinfengmian"
            label="视频封面"
            width="150"
          >
            <template #default="scope">
              <div v-if="scope.row.shipinfengmian">
                <img class="cover-thumb" :src="baseInfo.url + scope.row.shipinfengmian.split(',')[0]" alt="视频封面">
              </div>
              <div v-else>无图片</div>
            </template>
          </el-table-column>
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            prop="yonghuzhanghao"
            label="用户账号"
            min-width="110"
          />
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            prop="yonghuxingming"
            label="用户姓名"
            min-width="120"
          />
          <el-table-column
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            prop="audit_status"
            label="审核状态"
            min-width="100"
          >
            <template #default="scope">
              <el-tag :type="auditStatusTagType(scope.row.audit_status)">
                {{ auditStatusText(scope.row.audit_status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column
            width="300"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            label="操作"
            fixed="right"
          >
            <template #default="scope">
              <admin-table-actions :actions="getTableActions(scope.row)" />
            </template>
          </el-table-column>
        </el-table>

        <el-pagination
      class="pages pagination-content"
          :layout="layouts"
          @size-change="sizeChangeHandle"
          @current-change="currentChangeHandle"
          :current-page="pageIndex"
          :page-sizes="[10, 20, 50, 100]"
          :page-size="Number(contents.pageEachNum)"
          :total="totalPage"
          :small="contents.pageStyle"
          :background="contents.pageBtnBG"
          :style="{ textAlign: contents.pagePosition == 1 ? 'left' : contents.pagePosition == 2 ? 'center' : 'right' }"
        />
      </div>
    </div>

    <add-or-update
      v-if="addOrUpdateFlag"
      ref="addOrUpdate"
      @saved="handleAddOrUpdateSaved"
      @cancel="closeAddOrUpdate"
    />
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";

import AddOrUpdate from "./add-or-update.vue";
import base from "@/utils/base";
import { useAdminListPage } from "@/composables/useAdminListPage";
import http from "@/utils/http";
import { isAuth } from "@/utils/utils";
import {
  headerCellStyle as createHeaderCellStyle,
  headerRowStyle as createHeaderRowStyle,
} from "@/utils/adminList";

const router = useRouter();
const route = useRoute();
const baseInfo = base.get();
const addOrUpdate = ref(null);
const activeFilterTips = ref([]);
const tableContentRef = ref(null);
const tableHeight = ref(460);

const categoryOptions = ref([]);
const quyuOptions = ref([]);
const auditStatusOptions = [
  { value: "pending", label: "待审核" },
  { value: "approved", label: "已通过" },
  { value: "rejected", label: "已驳回" },
];
const initialSearch = () => ({
  key: "",
  categories: "",
  yinlemingcheng: "",
  quyu: "",
  audit_status: "",
});

const contents = reactive({"searchBtnFontColor":"rgba(0, 0, 0, 1)","pagePosition":"2","inputFontSize":"14px","inputBorderRadius":"4px","tableBtnDelFontColor":"#333","tableBtnIconPosition":"1","searchBtnHeight":"40px","tableBgColor":"#f5f5f5","inputIconColor":"#C0C4CC","searchBtnBorderRadius":"4px","tableStripe":false,"btnAdAllWarnFontColor":"#333","tableBtnDelBgColor":"rgba(255, 5, 5, 0.24)","searchBtnIcon":"0","tableSize":"medium","searchBtnBorderStyle":"solid solid dashed","text":{"padding":"0px 20px 0px 20px","boxShadow":"0 0 6px rgba(0,0,0,.1)","margin":"0 auto","borderColor":"rgba(255, 255, 255, 1)","backgroundColor":"rgba(250, 212, 0, 1)","color":"#333","borderRadius":"6px","borderWidth":"8px","width":"80%","lineHeight":"450px","fontSize":"24px","borderStyle":"solid solid dashed"},"tableSelection":true,"searchBtnBorderWidth":"5px","tableContentFontSize":"14px","searchBtnBgColor":"rgba(250, 212, 0, 0.79)","inputTitleSize":"14px","btnAdAllBorderColor":"rgba(255, 255, 255, 1)","pageJumper":false,"btnAdAllIconPosition":"1","searchBoxPosition":"2","tableBtnDetailFontColor":"#333","tableBtnHeight":"40px","pagePager":true,"searchBtnBorderColor":"rgba(255, 255, 255, 1)","tableHeaderFontColor":"rgba(18, 18, 18, 1)","inputTitle":"1","tableBtnBorderRadius":"4px","btnAdAllFont":"1","btnAdAllDelFontColor":"#333","tableBtnIcon":"1","btnAdAllHeight":"40px","btnAdAllWarnBgColor":"rgba(220, 223, 230, 0.53)","btnAdAllBorderWidth":"1px 1px 4px 1px","tableStripeFontColor":"#606266","tableBtnBorderStyle":"solid solid dashed","inputHeight":"40px","btnAdAllBorderRadius":"4px","btnAdAllDelBgColor":"rgba(220, 223, 230, 0.53)","pagePrevNext":true,"btnAdAllAddBgColor":"rgba(220, 223, 230, 0.53)","searchBtnFont":"1","tableIndex":true,"btnAdAllIcon":"1","tableSortable":false,"pageSizes":false,"tableFit":true,"pageBtnBG":false,"searchBtnFontSize":"14px","tableBtnEditBgColor":"rgba(255, 215, 0, 0.17)","box":{"padding":"10px 20px","boxShadow":"0 0 6px rgba(0,0,0,0)","flag":1,"backgroundImage":"","background":"#fff"},"inputBorderWidth":"1px","inputFontPosition":"2","inputFontColor":"#333","pageEachNum":10,"tableHeaderBgColor":"rgba(236, 238, 242, 1)","inputTitleColor":"#333","btnAdAllBoxPosition":"1","tableBtnDetailBgColor":"rgba(236, 238, 242, 1)","inputIcon":"0","searchBtnIconPosition":"1","btnAdAllFontSize":"14px","inputBorderStyle":"solid","tableHoverFontColor":"#333","inputBgColor":"#fff","pageStyle":true,"pageTotal":false,"btnAdAllAddFontColor":"#333","tableBtnFont":"1","tableContentFontColor":"#606266","inputBorderColor":"#DCDFE6","tableShowHeader":true,"tableHoverBgColor":"#f5f5f5","tableBtnFontSize":"14px","tableBtnBorderColor":"rgba(254, 254, 254, 1)","inputIconPosition":"1","tableBorder":true,"btnAdAllBorderStyle":"solid solid dashed","tableBtnBorderWidth":"1px 1px 3px 1px","tableStripeBgColor":"#F5F7FA","tableBtnEditFontColor":"#333","tableAlign":"center"});

function headerRowStyle() {
  return createHeaderRowStyle(contents);
}

function headerCellStyle() {
  return createHeaderCellStyle(contents);
}

function updateTableHeight() {
  nextTick(() => {
    const tableContentEl = tableContentRef.value;
    if (!tableContentEl) {
      return;
    }
    const paginationHeight = 58;
    const bottomGap = 28;
    const rect = tableContentEl.getBoundingClientRect();
    tableHeight.value = Math.max(
      360,
      Math.floor(window.innerHeight - rect.top - paginationHeight - bottomGap),
    );
  });
}

function init() {
  http({
    url: "option/categories/categories",
    method: "get",
  }).then(({ data }) => {
    if (data && data.code === 0) {
      categoryOptions.value = data.data;
      return;
    }
    ElMessage.error(data.msg);
  });
  quyuOptions.value = "内地,香港,台湾,日韩,欧美".split(",");
}

const {
  searchForm,
  dataList,
  pageIndex,
  pageSize,
  totalPage,
  dataListLoading,
  dataListSelections,
  showFlag,
  addOrUpdateFlag,
  layouts,
  contentPageStyleChange,
  getDataList,
  search,
  resetSearch,
  sizeChangeHandle,
  currentChangeHandle,
  selectionChangeHandler,
  addOrUpdateHandler,
  closeAddOrUpdate,
  handleAddOrUpdateSaved,
} = useAdminListPage({
  contents,
  initialSearch,
  fetchPageData: async ({ pageIndex, pageSize, searchForm }) => {
    const params = {
      page: pageIndex,
      limit: pageSize,
      sort: "id",
    };
    if (searchForm.categories) {
      params.categories = searchForm.categories;
    }
    if (searchForm.yinlemingcheng) {
      params.yinlemingcheng = `%${searchForm.yinlemingcheng}%`;
    }
    if (searchForm.quyu) {
      params.quyu = searchForm.quyu;
    }
    if (searchForm.audit_status) {
      params.audit_status = searchForm.audit_status;
    }
    const { data } = await http({
      url: "songs/page",
      method: "get",
      params,
    });
    if (data && data.code === 0) {
      return { list: data.data.list, total: data.data.total };
    }
    return { list: [], total: 0 };
  },
  openForm: (id, type) => addOrUpdate.value?.init(id, type),
});

function syncRouteFilters() {
  searchForm.yinlemingcheng = route.query.yinlemingcheng ? String(route.query.yinlemingcheng) : "";
  activeFilterTips.value = [
    route.query.yinlemingcheng ? `音乐名称: ${route.query.yinlemingcheng}` : "",
  ].filter(Boolean);
}

function clearRouteFilters() {
  router.push({ path: "/songs" }).then(() => {
    searchForm.yinlemingcheng = "";
    activeFilterTips.value = [];
    search();
  });
}

function commentListHandler(id) {
  router.push({ path: "/comments", query: { refid: id } });
}

function auditStatusText(status) {
  if (status === "approved") return "已通过";
  if (status === "rejected") return "已驳回";
  return "待审核";
}

function auditStatusTagType(status) {
  if (status === "approved") return "success";
  if (status === "rejected") return "danger";
  return "warning";
}

async function auditSong(row, status) {
  const actionText = status === "approved" ? "通过" : "驳回";
  try {
    await ElMessageBox.confirm(`确认${actionText}作品《${row.yinlemingcheng || "未命名作品"}》吗？`, "审核确认", {
      confirmButtonText: actionText,
      cancelButtonText: "取消",
      type: status === "approved" ? "success" : "warning",
    });
  } catch {
    return;
  }

  const { data } = await http({
    url: "songs/audit",
    method: "post",
    data: { id: row.id, audit_status: status },
  });
  if (data && data.code === 0) {
    row.audit_status = status;
    ElMessage.success(`已${actionText}`);
    getDataList();
    return;
  }
  ElMessage.error(data?.msg || "审核失败");
}

function deleteHandler(id) {
  const ids = id ? [Number(id)] : dataListSelections.value.map((item) => Number(item.id));
  ElMessageBox.confirm(`确定进行[${id ? "删除" : "批量删除"}]操作?`, "提示", {
    confirmButtonText: "确定",
    cancelButtonText: "取消",
    type: "warning",
  }).then(() => {
    http({
      url: "songs/delete",
      method: "post",
      data: ids,
    }).then(({ data }) => {
      if (data && data.code === 0) {
        ElMessage({
            message: "操作成功",
          type: "success",
          duration: 1500,
          onClose: () => {
            search();
          },
        });
      } else {
        ElMessage.error(data.msg);
      }
    });
  });
}

function getTableActions(row) {
  return [
    {
      key: "detail",
      show: isAuth("songs", "查看"),
      type: "success",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-tickets",
      fontFlag: "0",
      label: "详情",
      onClick: () => addOrUpdateHandler(row.id, "info"),
    },
    {
      key: "comment",
      show: isAuth("songs", "查看评论"),
      type: "primary",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-chat-dot-round",
      fontFlag: "0",
      label: "查看评论",
      onClick: () => commentListHandler(row.id),
    },
    {
      key: "approve",
      show: isAuth("songs", "审核") && row.audit_status !== "approved",
      type: "success",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-check",
      fontFlag: "0",
      label: "通过",
      onClick: () => auditSong(row, "approved"),
    },
    {
      key: "reject",
      show: isAuth("songs", "审核") && row.audit_status !== "rejected",
      type: "danger",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-close",
      fontFlag: "0",
      label: "驳回",
      onClick: () => auditSong(row, "rejected"),
    },
    {
      key: "edit",
      show: isAuth("songs", "修改"),
      type: "primary",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-edit",
      fontFlag: "0",
      label: "修改",
      onClick: () => addOrUpdateHandler(row.id),
    },
    {
      key: "delete",
      show: isAuth("songs", "删除"),
      type: "danger",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-delete",
      fontFlag: "0",
      label: "删除",
      onClick: () => deleteHandler(row.id),
    },
  ];
}

onMounted(() => {
  syncRouteFilters();
  init();
  getDataList();
  contentPageStyleChange();
  updateTableHeight();
  window.addEventListener("resize", updateTableHeight);
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", updateTableHeight);
});

watch(
  () => route.fullPath,
  () => {
    syncRouteFilters();
    search();
    updateTableHeight();
  }
);

watch(showFlag, (visible) => {
  if (visible) {
    updateTableHeight();
  }
});
</script>

<style lang="scss" scoped>
.route-filters {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  margin: 0 0 14px;
  padding: 12px 14px;
  border-radius: 14px;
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

.slt {
  margin: 0 !important;
  display: flex;
}

.ad {
  margin: 0 !important;
  display: flex;
}

.pages {
  & :deep(.el-pagination__sizes) {
    & :deep(.el-input__inner) {
      height: 22px;
      line-height: 22px;
    }
  }
}

.el-button + .el-button {
  margin: 0;
}

.tables {
  & :deep(.table-actions) {
    display: inline-grid;
    grid-auto-flow: column;
    grid-auto-columns: 36px;
    gap: 6px;
    justify-content: center;
    align-items: center;
  }

  & :deep(.el-button--success),
  & :deep(.el-button--primary),
  & :deep(.el-button--danger) {
    width: 36px;
    height: 32px;
    padding: 0;
    color: #333;
    font-size: 14px;
    border-width: 1px 1px 3px 1px;
    border-style: solid solid dashed;
    border-color: rgba(254, 254, 254, 1);
    border-radius: 4px;
  }

  & :deep(.el-button--success) {
    background-color: rgba(236, 238, 242, 1);
  }

  & :deep(.el-button--primary) {
    background-color: rgba(255, 215, 0, 0.17);
  }

  & :deep(.el-button--danger) {
    background-color: rgba(255, 5, 5, 0.24);
  }

  & :deep(.el-button) {
    margin: 0;
  }

  & :deep(.el-table__cell) {
    padding: 6px 0;
  }
}

.form-content {
  background: transparent;
}

.table-content {
  background: transparent;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.cover-thumb {
  width: 54px;
  height: 54px;
  object-fit: cover;
  border-radius: 6px;
  vertical-align: middle;
}

.tables :deep(.el-table__body tr) {
  background-color: #f5f5f5 !important;
  color: #606266 !important;
}

.tables :deep(.el-table__body tr.el-table__row--striped td) {
  background: transparent;
}

.tables :deep(.el-table__body tr.el-table__row--striped) {
  background-color: #f5f7fa !important;
  color: #606266 !important;
}

.tables :deep(.el-table__body tr:hover > td) {
  background-color: #f5f5f5 !important;
  color: #333 !important;
}
</style>



