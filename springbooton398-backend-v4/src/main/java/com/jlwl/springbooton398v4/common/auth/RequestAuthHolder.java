package com.jlwl.springbooton398v4.common.auth;

import jakarta.servlet.http.HttpServletRequest;

public final class RequestAuthHolder {

    public static final String REQUEST_USER_KEY = "requestUser";

    private RequestAuthHolder() {
    }

    public static AuthUser getCurrentUser(HttpServletRequest request) {
        Object value = request.getAttribute(REQUEST_USER_KEY);
        if (value instanceof AuthUser authUser) {
            return authUser;
        }
        return null;
    }

    public static AuthUser getRequiredUser(HttpServletRequest request) {
        AuthUser authUser = getCurrentUser(request);
        if (authUser != null) {
            return authUser;
        }
        throw new IllegalStateException("current request has no authenticated user");
    }
}
