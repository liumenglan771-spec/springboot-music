package com.jlwl.springbooton398v4.config;

import jakarta.servlet.MultipartConfigElement;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class MultipartUploadConfig {

    private static final long MB = 1024L * 1024L;

    @Bean
    public MultipartConfigElement multipartConfigElement() {
        return new MultipartConfigElement("", 300L * MB, 320L * MB, 0);
    }
}
