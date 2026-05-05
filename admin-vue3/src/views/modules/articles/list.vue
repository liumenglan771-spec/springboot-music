<template>
  <div class="main-content">
    <div v-if="showFlag">
      <el-form :inline="true" :model="searchForm" class="form-content">
        <div v-if="activeFilterTips.length" class="route-filters">
          <span class="filter-label">当前联动筛选</span>
          <span v-for="tip in activeFilterTips" :key="tip" class="filter-chip">{{ tip }}</span>
          <el-button link type="primary" @click="clearRouteFilters">清除</el-button>
        </div>
        <el-row :gutter="20" class="slt" :style="{ justifyContent: contents.searchBoxPosition == '1' ? 'flex-start' : contents.searchBoxPosition == '2' ? 'center' : 'flex-end' }">
          <admin-search-text-field
            v-model="searchForm.title"
            :contents="contents"
            label="标题"
            placeholder="标题"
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
          :show-add="isAuth('articles','新增')"
          :show-delete="isAuth('articles','删除') && contents.tableSelection"
          :delete-disabled="dataListSelections.length <= 0"
          @add="addOrUpdateHandler()"
          @delete="deleteHandler()"
        />
      </el-form>

      <div class="table-content">
        <el-table
          v-if="isAuth('articles','查看')"
          class="tables"
          :size="contents.tableSize"
          :show-header="contents.tableShowHeader"
          :header-row-style="headerRowStyle"
          :header-cell-style="headerCellStyle"
          :border="contents.tableBorder"
          :fit="contents.tableFit"
          :stripe="contents.tableStripe"
          :style="{ width: '100%', fontSize: contents.tableContentFontSize, color: contents.tableContentFontColor }"
          :data="dataList"
          v-loading="dataListLoading"
          @selection-change="selectionChangeHandler"
        >
          <el-table-column v-if="contents.tableSelection" type="selection" :header-align="contents.tableAlign" align="center" width="50" />
          <el-table-column v-if="contents.tableIndex" label="序号" :align="contents.tableAlign" type="index" width="50" />
          <el-table-column :sortable="contents.tableSortable" :align="contents.tableAlign" prop="title" :header-align="contents.tableAlign" label="标题" />
          <el-table-column :sortable="contents.tableSortable" :align="contents.tableAlign" prop="picture" :header-align="contents.tableAlign" width="200" label="图片">
            <template #default="scope">
              <div v-if="scope.row.picture">
                <img :src="baseInfo.url + scope.row.picture.split(',')[0]" width="100" height="100">
              </div>
              <div v-else>无图片</div>
            </template>
          </el-table-column>
          <el-table-column width="300" :align="contents.tableAlign" :header-align="contents.tableAlign" label="操作">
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
import { onMounted, reactive, ref, watch } from "vue";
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

const baseInfo = base.get();
const addOrUpdate = ref(null);
const route = useRoute();
const router = useRouter();
const activeFilterTips = ref([]);
const initialSearch = () => ({ key: "", title: "" });

const contents = reactive({"searchBtnFontColor":"rgba(0, 0, 0, 1)","pagePosition":"2","inputFontSize":"14px","inputBorderRadius":"4px","tableBtnDelFontColor":"#333","tableBtnIconPosition":"1","searchBtnHeight":"40px","tableBgColor":"#f5f5f5","inputIconColor":"#C0C4CC","searchBtnBorderRadius":"4px","tableStripe":false,"btnAdAllWarnFontColor":"#333","tableBtnDelBgColor":"rgba(255, 5, 5, 0.24)","searchBtnIcon":"0","tableSize":"medium","searchBtnBorderStyle":"solid solid dashed","text":{"padding":"0px 20px 0px 20px","boxShadow":"0 0 6px rgba(0,0,0,.1)","margin":"0 auto","borderColor":"rgba(255, 255, 255, 1)","backgroundColor":"rgba(250, 212, 0, 1)","color":"#333","borderRadius":"6px","borderWidth":"8px","width":"80%","lineHeight":"450px","fontSize":"24px","borderStyle":"solid solid dashed"},"tableSelection":true,"searchBtnBorderWidth":"5px","tableContentFontSize":"14px","searchBtnBgColor":"rgba(250, 212, 0, 0.79)","inputTitleSize":"14px","btnAdAllBorderColor":"rgba(255, 255, 255, 1)","pageJumper":false,"btnAdAllIconPosition":"1","searchBoxPosition":"2","tableBtnDetailFontColor":"#333","tableBtnHeight":"40px","pagePager":true,"searchBtnBorderColor":"rgba(255, 255, 255, 1)","tableHeaderFontColor":"rgba(18, 18, 18, 1)","inputTitle":"1","tableBtnBorderRadius":"4px","btnAdAllFont":"1","btnAdAllDelFontColor":"#333","tableBtnIcon":"1","btnAdAllHeight":"40px","btnAdAllWarnBgColor":"rgba(220, 223, 230, 0.53)","btnAdAllBorderWidth":"1px 1px 4px 1px","tableStripeFontColor":"#606266","tableBtnBorderStyle":"solid solid dashed","inputHeight":"40px","btnAdAllBorderRadius":"4px","btnAdAllDelBgColor":"rgba(220, 223, 230, 0.53)","pagePrevNext":true,"btnAdAllAddBgColor":"rgba(220, 223, 230, 0.53)","searchBtnFont":"1","tableIndex":true,"btnAdAllIcon":"1","tableSortable":false,"pageSizes":false,"tableFit":true,"pageBtnBG":false,"searchBtnFontSize":"14px","tableBtnEditBgColor":"rgba(255, 215, 0, 0.17)","box":{"padding":"10px 20px","boxShadow":"0 0 6px rgba(0,0,0,0)","flag":1,"backgroundImage":"","background":"#fff"},"inputBorderWidth":"1px","inputFontPosition":"2","inputFontColor":"#333","pageEachNum":10,"tableHeaderBgColor":"rgba(236, 238, 242, 1)","inputTitleColor":"#333","btnAdAllBoxPosition":"1","tableBtnDetailBgColor":"rgba(236, 238, 242, 1)","inputIcon":"0","searchBtnIconPosition":"1","btnAdAllFontSize":"14px","inputBorderStyle":"solid","tableHoverFontColor":"#333","inputBgColor":"#fff","pageStyle":true,"pageTotal":false,"btnAdAllAddFontColor":"#333","tableBtnFont":"1","tableContentFontColor":"#606266","inputBorderColor":"#DCDFE6","tableShowHeader":true,"tableHoverBgColor":"#f5f5f5","tableBtnFontSize":"14px","tableBtnBorderColor":"rgba(254, 254, 254, 1)","inputIconPosition":"1","tableBorder":true,"btnAdAllBorderStyle":"solid solid dashed","tableBtnBorderWidth":"1px 1px 3px 1px","tableStripeBgColor":"#F5F7FA","tableBtnEditFontColor":"#333","tableAlign":"center"});

function headerRowStyle() {
  return createHeaderRowStyle(contents);
}

function headerCellStyle() {
  return createHeaderCellStyle(contents);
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
  getDataList,
  search,
  resetSearch,
  sizeChangeHandle,
  currentChangeHandle,
  selectionChangeHandler,
  addOrUpdateHandler,
  closeAddOrUpdate,
  handleAddOrUpdateSaved,
  contentPageStyleChange,
} = useAdminListPage({
  contents,
  initialSearch,
  fetchPageData: async ({ pageIndex, pageSize, searchForm }) => {
    const params = { page: pageIndex, limit: pageSize, sort: "id" };
    if (searchForm.title) {
      params.title = `%${searchForm.title}%`;
    }
    const { data } = await http({ url: "articles/page", method: "get", params });
    if (data && data.code === 0) {
      return { list: data.data.list, total: data.data.total };
    }
    return { list: [], total: 0 };
  },
  openForm: (id, type) => addOrUpdate.value?.init(id, type),
});

function syncRouteFilters() {
  searchForm.title = route.query.title ? String(route.query.title) : "";
  activeFilterTips.value = [route.query.title ? `标题: ${route.query.title}` : ""].filter(Boolean);
}

function clearRouteFilters() {
  router.push({ path: "/articles" }).then(() => {
    searchForm.title = "";
    activeFilterTips.value = [];
    search();
  });
}

function deleteHandler(id) {
  const ids = id ? [Number(id)] : dataListSelections.value.map((item) => Number(item.id));
  ElMessageBox.confirm(`确定进行[${id ? "删除" : "批量删除"}]操作?`, "提示", {
    confirmButtonText: "确定",
    cancelButtonText: "取消",
    type: "warning",
  }).then(() => {
    http({ url: "articles/delete", method: "post", data: ids }).then(({ data }) => {
      if (data && data.code === 0) {
        ElMessage({
            message: "操作成功",
          type: "success",
          duration: 1500,
          onClose: () => search(),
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
      show: isAuth("articles", "查看"),
      type: "success",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-tickets",
      fontFlag: contents.tableBtnFont,
      label: "详情",
      onClick: () => addOrUpdateHandler(row.id, "info"),
    },
    {
      key: "edit",
      show: isAuth("articles", "修改"),
      type: "primary",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-edit",
      fontFlag: contents.tableBtnFont,
      label: "修改",
      onClick: () => addOrUpdateHandler(row.id),
    },
    {
      key: "delete",
      show: isAuth("articles", "删除"),
      type: "danger",
      iconFlag: contents.tableBtnIcon,
      iconPosition: contents.tableBtnIconPosition,
      iconName: "el-icon-delete",
      fontFlag: contents.tableBtnFont,
      label: "删除",
      onClick: () => deleteHandler(row.id),
    },
  ];
}

onMounted(() => {
  syncRouteFilters();
  getDataList();
  contentPageStyleChange();
});

watch(
  () => route.fullPath,
  () => {
    syncRouteFilters();
    search();
  }
);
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

.slt { margin: 0 !important; display: flex; }
.ad { margin: 0 !important; display: flex; }
.pages { & :deep(.el-pagination__sizes) { & :deep(.el-input__inner) { height: 22px; line-height: 22px; } } }
.el-button + .el-button { margin: 0; }
.tables {
  & :deep(.el-button--success), & :deep(.el-button--primary), & :deep(.el-button--danger) {
    height: 40px;
    color: #333;
    font-size: 14px;
    border-width: 1px 1px 3px 1px;
    border-style: solid solid dashed;
    border-color: rgba(254, 254, 254, 1);
    border-radius: 4px;
  }
  & :deep(.el-button--success) { background-color: rgba(236, 238, 242, 1); }
  & :deep(.el-button--primary) { background-color: rgba(255, 215, 0, 0.17); }
  & :deep(.el-button--danger) { background-color: rgba(255, 5, 5, 0.24); }
  & :deep(.el-button) { margin: 4px; }
}
.form-content { background: transparent; }
.table-content { background: transparent; }
.tables :deep(.el-table__body tr) { background-color: #f5f5f5 !important; color: #606266 !important; }
.tables :deep(.el-table__body tr.el-table__row--striped td) { background: transparent; }
.tables :deep(.el-table__body tr.el-table__row--striped) { background-color: #F5F7FA !important; color: #606266 !important; }
.tables :deep(.el-table__body tr:hover > td) { background-color: #f5f5f5 !important; color: #333 !important; }
</style>



