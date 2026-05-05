import storage from "@/utils/storage";

const AUTH_STORAGE_KEYS = ["Token", "role", "sessionTable", "adminName", "userid", "loginTable"];
const VALID_SESSION_TABLES = ["admins", "users"];
const FRONT_LOGOUT_PARAM = "frontLogout";
const FRONT_GUEST_KEY = "frontGuestMode";

function isValidSessionTable(value) {
  return VALID_SESSION_TABLES.includes(value);
}

export function clearAuthStorage() {
  AUTH_STORAGE_KEYS.forEach((key) => storage.remove(key));
}

export function readAuthState() {
  const token = storage.get("Token");
  const sessionTable = storage.get("sessionTable");
  const validSessionTable = isValidSessionTable(sessionTable) ? sessionTable : "";

  if (!token || !validSessionTable) {
    clearAuthStorage();
    return {
      token: "",
      sessionTable: "",
      adminName: "",
    };
  }

  return {
    token,
    sessionTable: validSessionTable,
    adminName: storage.get("adminName"),
  };
}

export function notifyAuthChanged() {
  window.dispatchEvent(new Event("auth-changed"));
}

export function enableFrontGuestMode() {
  sessionStorage.setItem(FRONT_GUEST_KEY, "1");
}

export function disableFrontGuestMode() {
  sessionStorage.removeItem(FRONT_GUEST_KEY);
}

export function isFrontGuestMode() {
  const url = new URL(window.location.href);
  return sessionStorage.getItem(FRONT_GUEST_KEY) === "1" || url.searchParams.get(FRONT_LOGOUT_PARAM) === "1";
}

function withFrontLogoutParam(url) {
  const marker = `${FRONT_LOGOUT_PARAM}=1`;
  const [beforeHash, hash = ""] = String(url || "").split("#");
  const cleanBeforeHash = beforeHash || `${window.location.origin}${window.location.pathname}`;
  const nextBeforeHash = cleanBeforeHash.includes(`${FRONT_LOGOUT_PARAM}=`)
    ? cleanBeforeHash
    : `${cleanBeforeHash}${cleanBeforeHash.includes("?") ? "&" : "?"}${marker}`;

  return hash ? `${nextBeforeHash}#${hash}` : nextBeforeHash;
}

export function buildLoggedOutFrontUrl() {
  return withFrontLogoutParam(`${window.location.origin}${window.location.pathname}#/discover`);
}

export function consumeFrontLogoutFlag() {
  const url = new URL(window.location.href);
  if (url.searchParams.get(FRONT_LOGOUT_PARAM) !== "1") {
    return false;
  }

  clearAuthStorage();
  enableFrontGuestMode();
  notifyAuthChanged();
  url.searchParams.delete(FRONT_LOGOUT_PARAM);
  window.history.replaceState(null, "", `${url.pathname}${url.search}${url.hash}`);
  return true;
}
