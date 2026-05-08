<template>
  <div class="main-content">
    <div v-if="showFlag">
      <el-form :inline="true" :model="searchForm" class="form-content">
        <el-row
          :gutter="20"
          class="slt"
          :style="{ justifyContent: contents.searchBoxPosition == '1' ? 'flex-start' : contents.searchBoxPosition == '2' ? 'center' : 'flex-end' }"
        >
          <admin-search-text-field
            v-model="searchForm.name"
            :contents="contents"
            label="轮播名称"
            placeholder="请输入轮播名称"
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
          :show-add="isAuth('banners', '新增')"
          :show-delete="isAuth('banners', '删除') && contents.tableSelection"
          :delete-disabled="dataListSelections.length <= 0"
          add-label="新增轮播"
          delete-label="批量删除"
          @add="addOrUpdateHandler()"
          @delete="deleteHandler()"
        />
      </el-form>

      <div class="table-content">
        <el-table
          v-if="isAuth('banners', '查看')"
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
          <el-table-column
            v-if="contents.tableSelection"
            type="selection"
            :header-align="contents.tableAlign"
            align="center"
            width="46"
          />
          <el-table-column
            v-if="contents.tableIndex"
            label="序号"
            :align="contents.tableAlign"
            type="index"
            width="56"
          />
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            prop="name"
            :header-align="contents.tableAlign"
            label="轮播名称"
            width="130"
          >
            <template #default="scope">
              <div class="name-cell">
                <strong :title="scope.row.name || '-'">{{ scope.row.name || "-" }}</strong>
              </div>
            </template>
          </el-table-column>
          <el-table-column
            :sortable="contents.tableSortable"
            :align="contents.tableAlign"
            prop="value"
            :header-align="contents.tableAlign"
            min-width="280"
            label="轮播图"
          >
            <template #default="scope">
              <div v-if="bannerImages(scope.row).length" class="banner-preview">
                <el-image
                  class="banner-thumb"
                  :src="imageUrl(firstImage(scope.row))"
                  :preview-src-list="bannerImages(scope.row).map(imageUrl)"
                  fit="cover"
                  preview-teleported
                />
                <div class="banner-meta">
                  <span>{{ imageCount(scope.row) }} 张图片</span>
                  <small>{{ firstImage(scope.row) }}</small>
                </div>
              </div>
              <el-tag v-else type="warning" effect="plain">未上传图片</el-tag>
            </template>
          </el-table-column>
          <el-table-column
            width="260"
            :align="contents.tableAlign"
            :header-align="contents.tableAlign"
            label="操作"
          >
            <template #default="scope">
              <admin-table-actions class="banner-actions" :actions="getTableActions(scope.row)" />
            </template>
          </el-table-column>
          <template #empty>
            <el-empty description="暂无轮播图" :image-size="90" />
          </template>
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
import { onMounted, reactive, ref } from "vue";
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
const initialSearch = () => ({ key: "", name: "" });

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
    if (searchForm.name) {
      params.name = `%${searchForm.name}%`;
    }
    const { data } = await http({
      url: "banners/page",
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

onMounted(() => {
  getDataList();
  contentPageStyleChange();
});

function getTableActions(row) {
  return [
    {
      key: "detail",
      show: isAuth("banners", "查看"),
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
      show: isAuth("banners", "修改"),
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
      show: isAuth("banners", "删除"),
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

function bannerImages(row) {
  return (row?.value || "").split(",").map((item) => item.trim()).filter(Boolean);
}

function firstImage(row) {
  return bannerImages(row)[0] || "";
}

function imageCount(row) {
  return bannerImages(row).length;
}

function imageUrl(path) {
  if (!path) return "";
  if (/^https?:\/\//i.test(path)) return path;
  return `${baseInfo.url}${path}`;
}

function deleteHandler(id) {
  const ids = id ? [Number(id)] : dataListSelections.value.map((item) => Number(item.id));
  if (!ids.length) {
    ElMessage.warning("请选择要删除的轮播图");
    return;
  }

  ElMessageBox.confirm(`确定删除选中的 ${ids.length} 条轮播图吗？`, "提示", {
    confirmButtonText: "确定",
    cancelButtonText: "取消",
    type: "warning",
  }).then(() => {
    http({ url: "banners/delete", method: "post", data: ids }).then(({ data }) => {
      if (data && data.code === 0) {
        ElMessage({
          message: "删除成功",
          type: "success",
          duration: 1500,
          onClose: () => search(),
        });
        return;
      }
      ElMessage.error(data?.msg || "删除失败");
    });
  });
}
</script>

<style lang="scss" scoped>
.slt,
.ad {
  margin: 0 !important;
  display: flex;
}

.name-cell {
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1.4;
}

.name-cell strong {
  display: block;
  max-width: 104px;
  color: #20252f;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.banner-preview {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.banner-thumb {
  width: 136px;
  height: 72px;
  border-radius: 6px;
  border: 1px solid #dce3ee;
  background: #f7f9fc;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(31, 45, 61, 0.08);
}

.banner-meta {
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-width: 0;
  text-align: left;
}

.banner-meta span {
  color: #334155;
  font-size: 13px;
  font-weight: 600;
}

.banner-meta small {
  width: 112px;
  color: #8a95a6;
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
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
  :deep(.cell) {
    padding-right: 8px;
    padding-left: 8px;
  }

  :deep(.banner-actions .table-actions) {
    display: inline-flex;
    flex-wrap: nowrap;
    align-items: center;
    justify-content: center;
    gap: 6px;
    white-space: nowrap;
  }

  :deep(.banner-actions .el-button) {
    margin: 0 !important;
    padding: 0 10px;
  }

  & :deep(.el-button--success),
  & :deep(.el-button--primary),
  & :deep(.el-button--danger) {
    height: 32px;
    color: #333;
    font-size: 13px;
    border-width: 1px;
    border-style: solid;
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
    margin: 4px;
  }
}

.form-content {
  background: transparent;
}

.table-content {
  background: transparent;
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



