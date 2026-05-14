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
import com.frog.agriculture.domain.ForestGrowthMeasurement;
import com.frog.agriculture.service.IForestGrowthMeasurementService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestGrowthMeasurement")
public class ForestGrowthMeasurementController extends BaseController
{
    @Autowired
    private IForestGrowthMeasurementService forestGrowthMeasurementService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestGrowthMeasurement:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestGrowthMeasurement forestGrowthMeasurement)
    {
        startPage();
        List<ForestGrowthMeasurement> list = forestGrowthMeasurementService.selectForestGrowthMeasurementList(forestGrowthMeasurement);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestGrowthMeasurement:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestGrowthMeasurement data = forestGrowthMeasurementService.selectForestGrowthMeasurementByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestGrowthMeasurement:query')")
    @GetMapping(value = "/{measurementId}")
    public AjaxResult getInfo(@PathVariable("measurementId") Long measurementId)
    {
        return AjaxResult.success(forestGrowthMeasurementService.selectForestGrowthMeasurementById(measurementId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestGrowthMeasurement:add')")
    @Log(title = "生长量测定", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestGrowthMeasurement forestGrowthMeasurement)
    {
        return toAjax(forestGrowthMeasurementService.insertForestGrowthMeasurement(forestGrowthMeasurement));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestGrowthMeasurement:edit')")
    @Log(title = "生长量测定", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestGrowthMeasurement forestGrowthMeasurement)
    {
        return toAjax(forestGrowthMeasurementService.updateForestGrowthMeasurement(forestGrowthMeasurement));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestGrowthMeasurement:remove')")
    @Log(title = "生长量测定", businessType = BusinessType.DELETE)
    @DeleteMapping("/{measurementIds}")
    public AjaxResult remove(@PathVariable Long[] measurementIds)
    {
        return toAjax(forestGrowthMeasurementService.deleteForestGrowthMeasurementByIds(measurementIds));
    }
}