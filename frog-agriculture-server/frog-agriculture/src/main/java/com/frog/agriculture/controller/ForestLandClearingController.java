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
import com.frog.agriculture.domain.ForestLandClearing;
import com.frog.agriculture.service.IForestLandClearingService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestLandClearing")
public class ForestLandClearingController extends BaseController
{
    @Autowired
    private IForestLandClearingService forestLandClearingService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestLandClearing:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestLandClearing forestLandClearing)
    {
        startPage();
        List<ForestLandClearing> list = forestLandClearingService.selectForestLandClearingList(forestLandClearing);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestLandClearing:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestLandClearing data = forestLandClearingService.selectForestLandClearingByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestLandClearing:query')")
    @GetMapping(value = "/{clearingId}")
    public AjaxResult getInfo(@PathVariable("clearingId") Long clearingId)
    {
        return AjaxResult.success(forestLandClearingService.selectForestLandClearingById(clearingId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestLandClearing:add')")
    @Log(title = "林地清理", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestLandClearing forestLandClearing)
    {
        return toAjax(forestLandClearingService.insertForestLandClearing(forestLandClearing));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestLandClearing:edit')")
    @Log(title = "林地清理", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestLandClearing forestLandClearing)
    {
        return toAjax(forestLandClearingService.updateForestLandClearing(forestLandClearing));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestLandClearing:remove')")
    @Log(title = "林地清理", businessType = BusinessType.DELETE)
    @DeleteMapping("/{clearingIds}")
    public AjaxResult remove(@PathVariable Long[] clearingIds)
    {
        return toAjax(forestLandClearingService.deleteForestLandClearingByIds(clearingIds));
    }
}