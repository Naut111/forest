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
import com.frog.agriculture.domain.ForestSurvivalCheck;
import com.frog.agriculture.service.IForestSurvivalCheckService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestSurvivalCheck")
public class ForestSurvivalCheckController extends BaseController
{
    @Autowired
    private IForestSurvivalCheckService forestSurvivalCheckService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestSurvivalCheck:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestSurvivalCheck forestSurvivalCheck)
    {
        startPage();
        List<ForestSurvivalCheck> list = forestSurvivalCheckService.selectForestSurvivalCheckList(forestSurvivalCheck);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSurvivalCheck:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestSurvivalCheck data = forestSurvivalCheckService.selectForestSurvivalCheckByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSurvivalCheck:query')")
    @GetMapping(value = "/{checkId}")
    public AjaxResult getInfo(@PathVariable("checkId") Long checkId)
    {
        return AjaxResult.success(forestSurvivalCheckService.selectForestSurvivalCheckById(checkId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSurvivalCheck:add')")
    @Log(title = "成活率检查", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestSurvivalCheck forestSurvivalCheck)
    {
        return toAjax(forestSurvivalCheckService.insertForestSurvivalCheck(forestSurvivalCheck));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSurvivalCheck:edit')")
    @Log(title = "成活率检查", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestSurvivalCheck forestSurvivalCheck)
    {
        return toAjax(forestSurvivalCheckService.updateForestSurvivalCheck(forestSurvivalCheck));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestSurvivalCheck:remove')")
    @Log(title = "成活率检查", businessType = BusinessType.DELETE)
    @DeleteMapping("/{checkIds}")
    public AjaxResult remove(@PathVariable Long[] checkIds)
    {
        return toAjax(forestSurvivalCheckService.deleteForestSurvivalCheckByIds(checkIds));
    }
}