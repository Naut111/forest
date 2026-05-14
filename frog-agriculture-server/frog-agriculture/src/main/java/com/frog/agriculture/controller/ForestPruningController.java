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
import com.frog.agriculture.domain.ForestPruning;
import com.frog.agriculture.service.IForestPruningService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestPruning")
public class ForestPruningController extends BaseController
{
    @Autowired
    private IForestPruningService forestPruningService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestPruning:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestPruning forestPruning)
    {
        startPage();
        List<ForestPruning> list = forestPruningService.selectForestPruningList(forestPruning);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPruning:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestPruning data = forestPruningService.selectForestPruningByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPruning:query')")
    @GetMapping(value = "/{pruningId}")
    public AjaxResult getInfo(@PathVariable("pruningId") Long pruningId)
    {
        return AjaxResult.success(forestPruningService.selectForestPruningById(pruningId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPruning:add')")
    @Log(title = "修枝整形", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestPruning forestPruning)
    {
        return toAjax(forestPruningService.insertForestPruning(forestPruning));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPruning:edit')")
    @Log(title = "修枝整形", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestPruning forestPruning)
    {
        return toAjax(forestPruningService.updateForestPruning(forestPruning));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPruning:remove')")
    @Log(title = "修枝整形", businessType = BusinessType.DELETE)
    @DeleteMapping("/{pruningIds}")
    public AjaxResult remove(@PathVariable Long[] pruningIds)
    {
        return toAjax(forestPruningService.deleteForestPruningByIds(pruningIds));
    }
}