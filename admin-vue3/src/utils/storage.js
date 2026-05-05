const storage = {
  set(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
  },
  get(key) {
    const value = localStorage.getItem(key);
    if (value == null) {
      return "";
    }
    try {
      const parsed = JSON.parse(value);
      return typeof parsed === "string" ? parsed : parsed ?? "";
    } catch (_error) {
      return value;
    }
  },
  getObj(key) {
    const value = localStorage.getItem(key);
    if (value == null) {
      return null;
    }
    try {
      return JSON.parse(value);
    } catch (_error) {
      return null;
    }
  },
  remove(key) {
    localStorage.removeItem(key);
  },
  clear() {
    localStorage.clear();
  }
}
export default storage;
