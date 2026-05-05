import { nextTick, reactive, ref } from "vue";

import { buildPaginationLayout, normalizePageSize } from "@/utils/adminList";

function cloneInitial(initialSearch) {
  const source = typeof initialSearch === "function" ? initialSearch() : initialSearch || {};
  return { ...source };
}

export function useAdminListPage({ contents, initialSearch, fetchPageData, openForm }) {
  const searchForm = reactive(cloneInitial(initialSearch));
  const dataList = ref([]);
  const pageIndex = ref(1);
  const pageSize = ref(10);
  const totalPage = ref(0);
  const dataListLoading = ref(false);
  const dataListSelections = ref([]);
  const showFlag = ref(true);
  const addOrUpdateFlag = ref(false);
  const layouts = ref("");

  function contentPageStyleChange() {
    layouts.value = buildPaginationLayout(contents);
    contents.pageEachNum = normalizePageSize(contents.pageEachNum);
  }

  async function getDataList() {
    dataListLoading.value = true;
    try {
      const result = await fetchPageData({
        pageIndex: pageIndex.value,
        pageSize: pageSize.value,
        searchForm,
      });
      dataList.value = result?.list || [];
      totalPage.value = result?.total || 0;
    } finally {
      dataListLoading.value = false;
    }
  }

  function search() {
    pageIndex.value = 1;
    getDataList();
  }

  function resetSearch() {
    Object.assign(searchForm, cloneInitial(initialSearch));
    search();
  }

  function sizeChangeHandle(val) {
    pageSize.value = val;
    pageIndex.value = 1;
    getDataList();
  }

  function currentChangeHandle(val) {
    pageIndex.value = val;
    getDataList();
  }

  function selectionChangeHandler(val) {
    dataListSelections.value = val;
  }

  function addOrUpdateHandler(id, type) {
    showFlag.value = false;
    addOrUpdateFlag.value = true;
    const currentType = type !== "info" ? "else" : type;
    nextTick(() => {
      openForm?.(id, currentType);
    });
  }

  function closeAddOrUpdate() {
    addOrUpdateFlag.value = false;
    showFlag.value = true;
  }

  function handleAddOrUpdateSaved() {
    closeAddOrUpdate();
    search();
  }

  return {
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
  };
}
