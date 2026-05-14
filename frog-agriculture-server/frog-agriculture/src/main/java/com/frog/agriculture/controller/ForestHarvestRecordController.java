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
import com.frog.agriculture.domain.ForestHarvestRecord;
import com.frog.agriculture.service.IForestHarvestRecordService;
import com.frog.common.core.page.TableDataInfo;

@RestController
@RequestMapping("/agriculture/forestHarvestRecord")
public class ForestHarvestRecordController extends BaseController
{
    @Autowired
    private IForestHarvestRecordService forestHarvestRecordService;

    @PreAuthorize("@ss.hasPermi('agriculture:forestHarvestRecord:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestHarvestRecord forestHarvestRecord)
    {
        startPage();
        List<ForestHarvestRecord> list = forestHarvestRecordService.selectForestHarvestRecordList(forestHarvestRecord);
        return getDataTable(list);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestHarvestRecord:query')")
    @GetMapping("/getByLandId/{landId}")
    public AjaxResult getByLandId(@PathVariable Long landId)
    {
        ForestHarvestRecord data = forestHarvestRecordService.selectForestHarvestRecordByLandId(landId);
        if (data == null) {
            return AjaxResult.success("暂无数据", null);
        }
        return AjaxResult.success(data);
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestHarvestRecord:query')")
    @GetMapping(value = "/{harvestId}")
    public AjaxResult getInfo(@PathVariable("harvestId") Long harvestId)
    {
        return AjaxResult.success(forestHarvestRecordService.selectForestHarvestRecordById(harvestId));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestHarvestRecord:add')")
    @Log(title = "采伐记录", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestHarvestRecord forestHarvestRecord)
    {
        return toAjax(forestHarvestRecordService.insertForestHarvestRecord(forestHarvestRecord));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestHarvestRecord:edit')")
    @Log(title = "采伐记录", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestHarvestRecord forestHarvestRecord)
    {
        return toAjax(forestHarvestRecordService.updateForestHarvestRecord(forestHarvestRecord));
    }

    @PreAuthorize("@ss.hasPermi('agriculture:forestHarvestRecord:remove')")
    @Log(title = "采伐记录", businessType = BusinessType.DELETE)
    @DeleteMapping("/{harvestIds}")
    public AjaxResult remove(@PathVariable Long[] harvestIds)
    {
        return toAjax(forestHarvestRecordService.deleteForestHarvestRecordByIds(harvestIds));
    }
}