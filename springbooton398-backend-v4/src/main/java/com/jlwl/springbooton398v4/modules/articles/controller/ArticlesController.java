package com.jlwl.springbooton398v4.modules.articles.controller;

import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/articles")
public class ArticlesController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    public ArticlesController(LegacyCrudService legacyCrudService, ModuleRegistry moduleRegistry) {
        super(moduleRegistry.getRequired("articles"), legacyCrudService);
    }
}
