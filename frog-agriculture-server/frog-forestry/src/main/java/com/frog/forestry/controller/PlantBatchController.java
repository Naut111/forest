package com.frog.forestry.controller;

import java.util.List;
import javax.servlet.http.HttpServletResponse;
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
import com.frog.forestry.domain.PlantBatch;
import com.frog.forestry.service.IPlantBatchService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 种植批次Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/forestry/batch")
public class PlantBatchController extends BaseController
{
    @Autowired
    private IPlantBatchService plantBatchService;

    /**
     * 查询种植批次列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:batch:list')")
    @GetMapping("/list")
    public TableDataInfo list(PlantBatch plantBatch)
    {
        startPage();
        List<PlantBatch> list = plantBatchService.selectPlantBatchList(plantBatch);
        return getDataTable(list);
    }

    /**
     * 导出种植批次列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:batch:export')")
    @Log(title = "种植批次", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, PlantBatch plantBatch)
    {
        List<PlantBatch> list = plantBatchService.selectPlantBatchList(plantBatch);
        ExcelUtil<PlantBatch> util = new ExcelUtil<PlantBatch>(PlantBatch.class);
        util.exportExcel(response, list, "种植批次数据");
    }

    /**
     * 获取种植批次详细信息
     */
    @PreAuthorize("@ss.hasPermi('forestry:batch:query')")
    @GetMapping(value = "/{batchId}")
    public AjaxResult getInfo(@PathVariable("batchId") Long batchId)
    {
        return AjaxResult.success(plantBatchService.selectPlantBatchByBatchId(batchId));
    }

    /**
     * 新增种植批次
     */
    @PreAuthorize("@ss.hasPermi('forestry:batch:add')")
    @Log(title = "种植批次", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody PlantBatch plantBatch)
    {
        return toAjax(plantBatchService.insertPlantBatch(plantBatch));
    }

    /**
     * 修改种植批次
     */
    @PreAuthorize("@ss.hasPermi('forestry:batch:edit')")
    @Log(title = "种植批次", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody PlantBatch plantBatch)
    {
        return toAjax(plantBatchService.updatePlantBatch(plantBatch));
    }

    /**
     * 删除种植批次
     */
    @PreAuthorize("@ss.hasPermi('forestry:batch:remove')")
    @Log(title = "种植批次", businessType = BusinessType.DELETE)
	@DeleteMapping("/{batchIds}")
    public AjaxResult remove(@PathVariable Long[] batchIds)
    {
        return toAjax(plantBatchService.deletePlantBatchByBatchIds(batchIds));
    }
}
