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
import com.frog.agriculture.domain.ForestVolumeEstimation;
import com.frog.agriculture.service.IForestVolumeEstimationService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestVolumeEstimation")
public class ForestVolumeEstimationController extends BaseController
{
    @Autowired
    private IForestVolumeEstimationService forestVolumeEstimationService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestVolumeEstimation:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestVolumeEstimation forestVolumeEstimation)
    {
        startPage();
        List<ForestVolumeEstimation> list = forestVolumeEstimationService.selectForestVolumeEstimationList(forestVolumeEstimation);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestVolumeEstimation:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestVolumeEstimation data = forestVolumeEstimationService.selectForestVolumeEstimationByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestVolumeEstimation:query')")
    @GetMapping(value = "/{estimationId}")
    public AjaxResult getInfo(@PathVariable("estimationId") Long estimationId)
    {
        return AjaxResult.success(forestVolumeEstimationService.selectForestVolumeEstimationById(estimationId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestVolumeEstimation:add')")
    @Log(title = "蓄积量估算", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestVolumeEstimation forestVolumeEstimation)
    {
        return toAjax(forestVolumeEstimationService.insertForestVolumeEstimation(forestVolumeEstimation));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestVolumeEstimation:edit')")
    @Log(title = "蓄积量估算", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestVolumeEstimation forestVolumeEstimation)
    {
        return toAjax(forestVolumeEstimationService.updateForestVolumeEstimation(forestVolumeEstimation));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestVolumeEstimation:remove')")
    @Log(title = "蓄积量估算", businessType = BusinessType.DELETE)
    @DeleteMapping("/{estimationIds}")
    public AjaxResult remove(@PathVariable Long[] estimationIds)
    {
        return toAjax(forestVolumeEstimationService.deleteForestVolumeEstimationByIds(estimationIds));
    }
}