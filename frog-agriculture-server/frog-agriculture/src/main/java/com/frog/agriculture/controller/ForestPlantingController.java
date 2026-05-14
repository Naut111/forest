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
import com.frog.agriculture.domain.ForestPlanting;
import com.frog.agriculture.service.IForestPlantingService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestPlanting")
public class ForestPlantingController extends BaseController
{
    @Autowired
    private IForestPlantingService forestPlantingService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestPlanting:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestPlanting forestPlanting)
    {
        startPage();
        List<ForestPlanting> list = forestPlantingService.selectForestPlantingList(forestPlanting);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPlanting:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestPlanting data = forestPlantingService.selectForestPlantingByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPlanting:query')")
    @GetMapping(value = "/{plantingId}")
    public AjaxResult getInfo(@PathVariable("plantingId") Long plantingId)
    {
        return AjaxResult.success(forestPlantingService.selectForestPlantingById(plantingId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPlanting:add')")
    @Log(title = "植树造林", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestPlanting forestPlanting)
    {
        return toAjax(forestPlantingService.insertForestPlanting(forestPlanting));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPlanting:edit')")
    @Log(title = "植树造林", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestPlanting forestPlanting)
    {
        return toAjax(forestPlantingService.updateForestPlanting(forestPlanting));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPlanting:remove')")
    @Log(title = "植树造林", businessType = BusinessType.DELETE)
    @DeleteMapping("/{plantingIds}")
    public AjaxResult remove(@PathVariable Long[] plantingIds)
    {
        return toAjax(forestPlantingService.deleteForestPlantingByIds(plantingIds));
    }
}