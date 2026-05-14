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
import com.frog.forestry.domain.ForestryTask;
import com.frog.forestry.service.IForestryTaskService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 林业任务Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/forestry/task")
public class ForestryTaskController extends BaseController
{
    @Autowired
    private IForestryTaskService forestryTaskService;

    /**
     * 查询林业任务列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:task:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestryTask forestryTask)
    {
        startPage();
        List<ForestryTask> list = forestryTaskService.selectForestryTaskList(forestryTask);
        return getDataTable(list);
    }

    /**
     * 导出林业任务列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:task:export')")
    @Log(title = "林业任务", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, ForestryTask forestryTask)
    {
        List<ForestryTask> list = forestryTaskService.selectForestryTaskList(forestryTask);
        ExcelUtil<ForestryTask> util = new ExcelUtil<ForestryTask>(ForestryTask.class);
        util.exportExcel(response, list, "林业任务数据");
    }

    /**
     * 获取林业任务详细信息
     */
    @PreAuthorize("@ss.hasPermi('forestry:task:query')")
    @GetMapping(value = "/{taskId}")
    public AjaxResult getInfo(@PathVariable("taskId") Long taskId)
    {
        return AjaxResult.success(forestryTaskService.selectForestryTaskByTaskId(taskId));
    }

    /**
     * 新增林业任务
     */
    @PreAuthorize("@ss.hasPermi('forestry:task:add')")
    @Log(title = "林业任务", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestryTask forestryTask)
    {
        return toAjax(forestryTaskService.insertForestryTask(forestryTask));
    }

    /**
     * 修改林业任务
     */
    @PreAuthorize("@ss.hasPermi('forestry:task:edit')")
    @Log(title = "林业任务", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestryTask forestryTask)
    {
        return toAjax(forestryTaskService.updateForestryTask(forestryTask));
    }

    /**
     * 删除林业任务
     */
    @PreAuthorize("@ss.hasPermi('forestry:task:remove')")
    @Log(title = "林业任务", businessType = BusinessType.DELETE)
	@DeleteMapping("/{taskIds}")
    public AjaxResult remove(@PathVariable Long[] taskIds)
    {
        return toAjax(forestryTaskService.deleteForestryTaskByTaskIds(taskIds));
    }
}
