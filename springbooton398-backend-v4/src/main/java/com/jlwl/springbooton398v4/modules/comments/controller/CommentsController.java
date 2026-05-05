package com.jlwl.springbooton398v4.modules.comments.controller;

import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/comments")
public class CommentsController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    public CommentsController(LegacyCrudService legacyCrudService, ModuleRegistry moduleRegistry) {
        super(moduleRegistry.getRequired("comments"), legacyCrudService);
    }
}
