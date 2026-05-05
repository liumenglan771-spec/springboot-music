export function applyStoredFields(ruleForm, ro, source, fields) {
  const data = source || {};
  fields.forEach((field) => {
    if (Object.prototype.hasOwnProperty.call(data, field)) {
      ruleForm[field] = data[field];
      if (ro && Object.prototype.hasOwnProperty.call(ro, field)) {
        ro[field] = true;
      }
    }
  });
}

export function previewFileList(value) {
  return (value || "").split(",").filter(Boolean);
}

export function stripBaseUrl(value, baseUrl) {
  if (value == null) return value;
  return value.replace(new RegExp(baseUrl, "g"), "");
}

export function stripBaseUrlFromFields(ruleForm, fields, baseUrl) {
  fields.forEach((field) => {
    ruleForm[field] = stripBaseUrl(ruleForm[field], baseUrl);
  });
}

export function replaceUploadPrefix(value, replacement) {
  return (value || "").replace(new RegExp("../../../upload", "g"), replacement);
}

export function closeModuleForm(parent, crossFlagName) {
  parent.showFlag = true;
  parent.addOrUpdateFlag = false;
  if (crossFlagName) {
    parent[crossFlagName] = false;
  }
}

export async function handleCrossTableState({ storage, http, crossObj }) {
  const statusColumnName = storage.get("statusColumnName");
  const statusColumnValue = storage.get("statusColumnValue");

  if (!statusColumnName) {
    return {};
  }

  if (!statusColumnName.startsWith("[")) {
    Object.keys(crossObj || {}).forEach((key) => {
      if (key === statusColumnName) {
        crossObj[key] = statusColumnValue;
      }
    });
    const table = storage.get("crossTable");
    if (table) {
      await http({
        url: `${table}/update`,
        method: "post",
        data: crossObj,
      });
    }
    return {};
  }

  return {
    crossuserid: storage.get("userid"),
    crossrefid: crossObj?.id,
    crossoptnum: String(storage.get("statusColumnName") || "").replace(/\[/g, "").replace(/\]/g, ""),
  };
}

export async function checkCrossLimit({
  http,
  moduleName,
  ruleForm,
  crossuserid,
  crossrefid,
  crossoptnum,
}) {
  if (!crossuserid || !crossrefid) {
    return true;
  }

  ruleForm.crossuserid = crossuserid;
  ruleForm.crossrefid = crossrefid;

  const { data } = await http({
    url: `${moduleName}/page`,
    method: "get",
    params: {
      page: 1,
      limit: 10,
      crossuserid,
      crossrefid,
    },
  });

  return !(data && data.code === 0 && data.data.total >= Number(crossoptnum));
}

export async function submitModuleForm({ http, moduleName, ruleForm }) {
  return http({
    url: `${moduleName}/${!ruleForm.id ? "save" : "update"}`,
    method: "post",
    data: ruleForm,
  });
}
