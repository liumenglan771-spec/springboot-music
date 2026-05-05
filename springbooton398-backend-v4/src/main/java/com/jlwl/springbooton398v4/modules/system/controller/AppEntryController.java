package com.jlwl.springbooton398v4.modules.system.controller;

import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
public class AppEntryController {

    @GetMapping({
            "/",
            "/front",
            "/front/",
            "/front/index.html",
            "/app",
            "/app/"
    })
    @IgnoreAuth
    public String redirectToFrontApp() {
        return "redirect:/app/index.html#/discover";
    }

    @GetMapping({
            "/admin",
            "/admin/",
            "/admin/index.html"
    })
    @IgnoreAuth
    public String redirectToAdminApp() {
        return "redirect:/app/index.html#/login?redirect=/index/";
    }
}
