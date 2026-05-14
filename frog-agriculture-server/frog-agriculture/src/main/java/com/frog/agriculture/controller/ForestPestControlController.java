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
import com.frog.agriculture.domain.ForestPestControl;
import com.frog.agriculture.service.IForestPestControlService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestPestControl")
public class ForestPestControlController extends BaseController
{
    @Autowired
    private IForestPestControlService forestPestControlService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestPestControl:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestPestControl forestPestControl)
    {
        startPage();
        List<ForestPestControl> list = forestPestControlService.selectForestPestControlList(forestPestControl);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPestControl:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestPestControl data = forestPestControlService.selectForestPestControlByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPestControl:query')")
    @GetMapping(value = "/{controlId}")
    public AjaxResult getInfo(@PathVariable("controlId") Long controlId)
    {
        return AjaxResult.success(forestPestControlService.selectForestPestControlById(controlId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPestControl:add')")
    @Log(title = "病虫害防治", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestPestControl forestPestControl)
    {
        return toAjax(forestPestControlService.insertForestPestControl(forestPestControl));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPestControl:edit')")
    @Log(title = "病虫害防治", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestPestControl forestPestControl)
    {
        return toAjax(forestPestControlService.updateForestPestControl(forestPestControl));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestPestControl:remove')")
    @Log(title = "病虫害防治", businessType = BusinessType.DELETE)
    @DeleteMapping("/{controlIds}")
    public AjaxResult remove(@PathVariable Long[] controlIds)
    {
        return toAjax(forestPestControlService.deleteForestPestControlByIds(controlIds));
    }
}