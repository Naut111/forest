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
import com.frog.agriculture.domain.ForestTendingFertilization;
import com.frog.agriculture.service.IForestTendingFertilizationService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestTendingFertilization")
public class ForestTendingFertilizationController extends BaseController
{
    @Autowired
    private IForestTendingFertilizationService forestTendingFertilizationService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestTendingFertilization:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestTendingFertilization forestTendingFertilization)
    {
        startPage();
        List<ForestTendingFertilization> list = forestTendingFertilizationService.selectForestTendingFertilizationList(forestTendingFertilization);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTendingFertilization:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestTendingFertilization data = forestTendingFertilizationService.selectForestTendingFertilizationByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTendingFertilization:query')")
    @GetMapping(value = "/{tendingId}")
    public AjaxResult getInfo(@PathVariable("tendingId") Long tendingId)
    {
        return AjaxResult.success(forestTendingFertilizationService.selectForestTendingFertilizationById(tendingId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTendingFertilization:add')")
    @Log(title = "抚育施肥", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestTendingFertilization forestTendingFertilization)
    {
        return toAjax(forestTendingFertilizationService.insertForestTendingFertilization(forestTendingFertilization));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTendingFertilization:edit')")
    @Log(title = "抚育施肥", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestTendingFertilization forestTendingFertilization)
    {
        return toAjax(forestTendingFertilizationService.updateForestTendingFertilization(forestTendingFertilization));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestTendingFertilization:remove')")
    @Log(title = "抚育施肥", businessType = BusinessType.DELETE)
    @DeleteMapping("/{tendingIds}")
    public AjaxResult remove(@PathVariable Long[] tendingIds)
    {
        return toAjax(forestTendingFertilizationService.deleteForestTendingFertilizationByIds(tendingIds));
    }
}