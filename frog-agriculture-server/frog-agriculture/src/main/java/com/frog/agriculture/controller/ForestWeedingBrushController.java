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
import com.frog.agriculture.domain.ForestWeedingBrush;
import com.frog.agriculture.service.IForestWeedingBrushService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestWeedingBrush")
public class ForestWeedingBrushController extends BaseController
{
    @Autowired
    private IForestWeedingBrushService forestWeedingBrushService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestWeedingBrush:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestWeedingBrush forestWeedingBrush)
    {
        startPage();
        List<ForestWeedingBrush> list = forestWeedingBrushService.selectForestWeedingBrushList(forestWeedingBrush);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestWeedingBrush:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestWeedingBrush data = forestWeedingBrushService.selectForestWeedingBrushByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestWeedingBrush:query')")
    @GetMapping(value = "/{weedingId}")
    public AjaxResult getInfo(@PathVariable("weedingId") Long weedingId)
    {
        return AjaxResult.success(forestWeedingBrushService.selectForestWeedingBrushById(weedingId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestWeedingBrush:add')")
    @Log(title = "割灌除草", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestWeedingBrush forestWeedingBrush)
    {
        return toAjax(forestWeedingBrushService.insertForestWeedingBrush(forestWeedingBrush));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestWeedingBrush:edit')")
    @Log(title = "割灌除草", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestWeedingBrush forestWeedingBrush)
    {
        return toAjax(forestWeedingBrushService.updateForestWeedingBrush(forestWeedingBrush));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestWeedingBrush:remove')")
    @Log(title = "割灌除草", businessType = BusinessType.DELETE)
    @DeleteMapping("/{weedingIds}")
    public AjaxResult remove(@PathVariable Long[] weedingIds)
    {
        return toAjax(forestWeedingBrushService.deleteForestWeedingBrushByIds(weedingIds));
    }
}