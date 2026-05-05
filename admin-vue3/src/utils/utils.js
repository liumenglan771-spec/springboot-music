import storage from "./storage";
import menu from "./menu";

const ROLE_TABLE_MAP = {
  admin: "admins",
  admins: "admins",
  管理员: "admins",
  user: "users",
  users: "users",
  用户: "users",
};

export function isAuth(tableName, key) {
  const sessionTable = storage.get("sessionTable");
  const role = storage.get("role");
  const roleTable = ROLE_TABLE_MAP[role] || "";
  const currentTable = sessionTable || roleTable || "admins";
  const menus = menu.list() || [];

  const roleMenu = menus.find((item) => item.tableName === currentTable)
    || menus.find((item) => item.roleName === role)
    || menus.find((item) => item.tableName === "admins");

  if (!roleMenu) return false;

  for (const group of roleMenu.backMenu || []) {
    for (const child of group.child || []) {
      if (child.tableName !== tableName) continue;
      return (child.buttons || []).includes(key);
    }
  }

  return false;
}

export function getCurDateTime() {
  const currentTime = new Date();
  const year = currentTime.getFullYear();
  const month = currentTime.getMonth() + 1 < 10 ? `0${currentTime.getMonth() + 1}` : currentTime.getMonth() + 1;
  const day = currentTime.getDate() < 10 ? `0${currentTime.getDate()}` : currentTime.getDate();
  const hour = currentTime.getHours();
  const minute = currentTime.getMinutes();
  const second = currentTime.getSeconds();
  return `${year}-${month}-${day} ${hour}:${minute}:${second}`;
}

export function getCurDate() {
  const currentTime = new Date();
  const year = currentTime.getFullYear();
  const month = currentTime.getMonth() + 1 < 10 ? `0${currentTime.getMonth() + 1}` : currentTime.getMonth() + 1;
  const day = currentTime.getDate() < 10 ? `0${currentTime.getDate()}` : currentTime.getDate();
  return `${year}-${month}-${day}`;
}
