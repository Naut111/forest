package com.frog.livestock.controller;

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
import com.frog.livestock.domain.BreedBatch;
import com.frog.livestock.service.IBreedBatchService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 养殖批次Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/livestock/batch")
public class BreedBatchController extends BaseController
{
    @Autowired
    private IBreedBatchService breedBatchService;

    /**
     * 查询养殖批次列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:batch:list')")
    @GetMapping("/list")
    public TableDataInfo list(BreedBatch breedBatch)
    {
        startPage();
        List<BreedBatch> list = breedBatchService.selectBreedBatchList(breedBatch);
        return getDataTable(list);
    }

    /**
     * 导出养殖批次列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:batch:export')")
    @Log(title = "养殖批次", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, BreedBatch breedBatch)
    {
        List<BreedBatch> list = breedBatchService.selectBreedBatchList(breedBatch);
        ExcelUtil<BreedBatch> util = new ExcelUtil<BreedBatch>(BreedBatch.class);
        util.exportExcel(response, list, "养殖批次数据");
    }

    /**
     * 获取养殖批次详细信息
     */
    @PreAuthorize("@ss.hasPermi('livestock:batch:query')")
    @GetMapping(value = "/{batchId}")
    public AjaxResult getInfo(@PathVariable("batchId") Long batchId)
    {
        return AjaxResult.success(breedBatchService.selectBreedBatchByBatchId(batchId));
    }

    /**
     * 新增养殖批次
     */
    @PreAuthorize("@ss.hasPermi('livestock:batch:add')")
    @Log(title = "养殖批次", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody BreedBatch breedBatch)
    {
        return toAjax(breedBatchService.insertBreedBatch(breedBatch));
    }

    /**
     * 修改养殖批次
     */
    @PreAuthorize("@ss.hasPermi('livestock:batch:edit')")
    @Log(title = "养殖批次", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody BreedBatch breedBatch)
    {
        return toAjax(breedBatchService.updateBreedBatch(breedBatch));
    }

    /**
     * 删除养殖批次
     */
    @PreAuthorize("@ss.hasPermi('livestock:batch:remove')")
    @Log(title = "养殖批次", businessType = BusinessType.DELETE)
	@DeleteMapping("/{batchIds}")
    public AjaxResult remove(@PathVariable Long[] batchIds)
    {
        return toAjax(breedBatchService.deleteBreedBatchByBatchIds(batchIds));
    }
}
