package com.jlwl.springbooton398v4.common.legacy;

import java.util.LinkedHashMap;
import java.util.Map;

public class R extends LinkedHashMap<String, Object> {

    public R() {
        put("code", 0);
    }

    public static R ok() {
        return new R();
    }

    public static R ok(String msg) {
        return new R().putValue("msg", msg);
    }

    public static R error(int code, String msg) {
        return new R().putValue("code", code).putValue("msg", msg);
    }

    public static R error(String msg) {
        return error(500, msg);
    }

    public static R ok(Map<String, Object> data) {
        R r = new R();
        r.putAll(data);
        return r;
    }

    public R putValue(String key, Object value) {
        super.put(key, value);
        return this;
    }
}

