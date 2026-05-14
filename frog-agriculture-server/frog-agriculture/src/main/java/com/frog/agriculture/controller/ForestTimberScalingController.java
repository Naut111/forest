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
import com.frog.agriculture.domain.ForestTimberScaling;
import com.frog.agriculture.service.IForestTimberScalingService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestTimberScaling")
public class ForestTimberScalingController extends BaseController
{
    @Autowired
    private IForestTimberScalingService forestTimberScalingService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestTimberScaling:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestTimberScaling forestTimberScaling)
    {
        startPage();
        List<ForestTimberScaling> list = forestTimberScalingService.selectForestTimberScalingList(forestTimberScaling);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTimberScaling:query')")
    @GetMapping("/getByHarvestId/{harvestId}")
    public AjaxResult getByHarvestId(@PathVariable Long harvestId)
    {
        ForestTimberScaling entity = forestTimberScalingService.selectForestTimberScalingByHarvestId(harvestId);
        return AjaxResult.success(entity);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTimberScaling:query')")
    @GetMapping(value = "/{scalingId}")
    public AjaxResult getInfo(@PathVariable("scalingId") Long scalingId)
    {
        return AjaxResult.success(forestTimberScalingService.selectForestTimberScalingById(scalingId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTimberScaling:add')")
    @Log(title = "木材检尺", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestTimberScaling forestTimberScaling)
    {
        return toAjax(forestTimberScalingService.insertForestTimberScaling(forestTimberScaling));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTimberScaling:edit')")
    @Log(title = "木材检尺", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestTimberScaling forestTimberScaling)
    {
        return toAjax(forestTimberScalingService.updateForestTimberScaling(forestTimberScaling));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTimberScaling:remove')")
    @Log(title = "木材检尺", businessType = BusinessType.DELETE)
    @DeleteMapping("/{scalingIds}")
    public AjaxResult remove(@PathVariable Long[] scalingIds)
    {
        return toAjax(forestTimberScalingService.deleteForestTimberScalingByIds(scalingIds));
    }
}