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
import com.frog.agriculture.domain.ForestAfforestationPlan;
import com.frog.agriculture.service.IForestAfforestationPlanService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestAfforestationPlan")
public class ForestAfforestationPlanController extends BaseController
{
    @Autowired
    private IForestAfforestationPlanService forestAfforestationPlanService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestAfforestationPlan:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestAfforestationPlan forestAfforestationPlan)
    {
        startPage();
        List<ForestAfforestationPlan> list = forestAfforestationPlanService.selectForestAfforestationPlanList(forestAfforestationPlan);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestAfforestationPlan:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestAfforestationPlan data = forestAfforestationPlanService.selectForestAfforestationPlanByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestAfforestationPlan:query')")
    @GetMapping(value = "/{planId}")
    public AjaxResult getInfo(@PathVariable("planId") Long planId)
    {
        return AjaxResult.success(forestAfforestationPlanService.selectForestAfforestationPlanById(planId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestAfforestationPlan:add')")
    @Log(title = "造林计划", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestAfforestationPlan forestAfforestationPlan)
    {
        return toAjax(forestAfforestationPlanService.insertForestAfforestationPlan(forestAfforestationPlan));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestAfforestationPlan:edit')")
    @Log(title = "造林计划", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestAfforestationPlan forestAfforestationPlan)
    {
        return toAjax(forestAfforestationPlanService.updateForestAfforestationPlan(forestAfforestationPlan));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestAfforestationPlan:remove')")
    @Log(title = "造林计划", businessType = BusinessType.DELETE)
    @DeleteMapping("/{planIds}")
    public AjaxResult remove(@PathVariable Long[] planIds)
    {
        return toAjax(forestAfforestationPlanService.deleteForestAfforestationPlanByIds(planIds));
    }
}