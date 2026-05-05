package com.jlwl.springbooton398v4.modules.interactions.controller;

import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/interactions")
public class InteractionsController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    public InteractionsController(LegacyCrudService legacyCrudService, ModuleRegistry moduleRegistry) {
        super(moduleRegistry.getRequired("interactions"), legacyCrudService);
    }
}
