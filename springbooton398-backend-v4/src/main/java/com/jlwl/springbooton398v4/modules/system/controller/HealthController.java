package com.jlwl.springbooton398v4.modules.system.controller;

import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import com.jlwl.springbooton398v4.common.legacy.R;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.OffsetDateTime;
import java.util.Map;

@RestController
@RequestMapping("/api/system")
public class HealthController {

    @IgnoreAuth
    @GetMapping("/health")
    public R health() {
        return R.ok().putValue("data", Map.of(
                "status", "UP",
                "service", "springbooton398-backend-v4",
                "time", OffsetDateTime.now().toString()
        ));
    }
}
