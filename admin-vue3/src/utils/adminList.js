import {
  ChatDotRound,
  Delete,
  Edit,
  EditPen,
  Plus,
  Search,
  Tickets,
  Warning,
} from "@element-plus/icons-vue";

const ICON_COMPONENTS = {
  "el-icon-chat-dot-round": ChatDotRound,
  "el-icon-delete": Delete,
  "el-icon-edit": Edit,
  "el-icon-edit-outline": EditPen,
  "el-icon-plus": Plus,
  "el-icon-search": Search,
  "el-icon-tickets": Tickets,
  "el-icon-warning-outline": Warning,
};

function resolveIconComponent(iconName) {
  return ICON_COMPONENTS[iconName] || null;
}

export function resolveInputIcon(contents, position) {
  if (contents.inputIcon !== 1) {
    return null;
  }
  if (position === "prefix" && contents.inputIconPosition == 1) {
    return Search;
  }
  if (position === "suffix" && contents.inputIconPosition == 2) {
    return Search;
  }
  return null;
}

export function resolveButtonIcon(iconFlag, iconPosition, iconName) {
  return iconFlag == 1 && iconPosition == 1 ? resolveIconComponent(iconName) : null;
}

export function resolveTrailingButtonIcon(iconFlag, iconPosition, iconName) {
  return iconFlag == 1 && iconPosition == 2 ? resolveIconComponent(iconName) : null;
}

export function resolveButtonText(fontFlag, text) {
  return fontFlag == 1 ? text : "";
}

export function headerRowStyle(contents) {
  return {
    color: contents.tableHeaderFontColor,
  };
}

export function headerCellStyle(contents) {
  return {
    backgroundColor: contents.tableHeaderBgColor,
  };
}

export function buildPaginationLayout(contents) {
  const layoutItems = [];
  if (contents.pageTotal) {
    layoutItems.push("total");
  }
  if (contents.pageSizes) {
    layoutItems.push("sizes");
  }
  if (contents.pagePrevNext) {
    layoutItems.push("prev");
    if (contents.pagePager) {
      layoutItems.push("pager");
    }
    layoutItems.push("next");
  }
  if (contents.pageJumper) {
    layoutItems.push("jumper");
  }
  return layoutItems.join(",");
}

export function normalizePageSize(value, fallback = 10) {
  return Number(value) || fallback;
}
