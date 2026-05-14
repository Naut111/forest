package com.frog.agriculture.controller;

import java.util.List;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import com.frog.common.annotation.Log;
import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import com.frog.common.enums.BusinessType;
import com.frog.agriculture.domain.ForestSitePreparation;
import com.frog.agriculture.service.IForestSitePreparationService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestSitePreparation")
public class ForestSitePreparationController extends BaseController
{
    @Autowired
    private IForestSitePreparationService forestSitePreparationService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestSitePreparation:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestSitePreparation forestSitePreparation)
    {
        startPage();
        List<ForestSitePreparation> list = forestSitePreparationService.selectForestSitePreparationList(forestSitePreparation);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSitePreparation:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestSitePreparation data = forestSitePreparationService.selectForestSitePreparationByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSitePreparation:query')")
    @GetMapping(value = "/{preparationId}")
    public AjaxResult getInfo(@PathVariable("preparationId") Long preparationId)
    {
        return AjaxResult.success(forestSitePreparationService.selectForestSitePreparationById(preparationId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSitePreparation:add')")
    @Log(title = "林地整地", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestSitePreparation forestSitePreparation)
    {
        return toAjax(forestSitePreparationService.insertForestSitePreparation(forestSitePreparation));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSitePreparation:edit')")
    @Log(title = "林地整地", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestSitePreparation forestSitePreparation)
    {
        return toAjax(forestSitePreparationService.updateForestSitePreparation(forestSitePreparation));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSitePreparation:remove')")
    @Log(title = "林地整地", businessType = BusinessType.DELETE)
    @DeleteMapping("/{preparationIds}")
    public AjaxResult remove(@PathVariable Long[] preparationIds)
    {
        return toAjax(forestSitePreparationService.deleteForestSitePreparationByIds(preparationIds));
    }
}