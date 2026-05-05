package com.jlwl.springbooton398v4.modules.categories.controller;

import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/categories")
public class CategoriesController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    public CategoriesController(LegacyCrudService legacyCrudService, ModuleRegistry moduleRegistry) {
        super(moduleRegistry.getRequired("categories"), legacyCrudService);
    }
}
