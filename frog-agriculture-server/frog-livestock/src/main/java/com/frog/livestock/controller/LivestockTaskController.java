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
import com.frog.livestock.domain.LivestockTask;
import com.frog.livestock.service.ILivestockTaskService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 养殖任务Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/livestock/task")
public class LivestockTaskController extends BaseController
{
    @Autowired
    private ILivestockTaskService livestockTaskService;

    /**
     * 查询养殖任务列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:task:list')")
    @GetMapping("/list")
    public TableDataInfo list(LivestockTask livestockTask)
    {
        startPage();
        List<LivestockTask> list = livestockTaskService.selectLivestockTaskList(livestockTask);
        return getDataTable(list);
    }

    /**
     * 导出养殖任务列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:task:export')")
    @Log(title = "养殖任务", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, LivestockTask livestockTask)
    {
        List<LivestockTask> list = livestockTaskService.selectLivestockTaskList(livestockTask);
        ExcelUtil<LivestockTask> util = new ExcelUtil<LivestockTask>(LivestockTask.class);
        util.exportExcel(response, list, "养殖任务数据");
    }

    /**
     * 获取养殖任务详细信息
     */
    @PreAuthorize("@ss.hasPermi('livestock:task:query')")
    @GetMapping(value = "/{taskId}")
    public AjaxResult getInfo(@PathVariable("taskId") Long taskId)
    {
        return AjaxResult.success(livestockTaskService.selectLivestockTaskByTaskId(taskId));
    }

    /**
     * 新增养殖任务
     */
    @PreAuthorize("@ss.hasPermi('livestock:task:add')")
    @Log(title = "养殖任务", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody LivestockTask livestockTask)
    {
        return toAjax(livestockTaskService.insertLivestockTask(livestockTask));
    }

    /**
     * 修改养殖任务
     */
    @PreAuthorize("@ss.hasPermi('livestock:task:edit')")
    @Log(title = "养殖任务", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody LivestockTask livestockTask)
    {
        return toAjax(livestockTaskService.updateLivestockTask(livestockTask));
    }

    /**
     * 删除养殖任务
     */
    @PreAuthorize("@ss.hasPermi('livestock:task:remove')")
    @Log(title = "养殖任务", businessType = BusinessType.DELETE)
	@DeleteMapping("/{taskIds}")
    public AjaxResult remove(@PathVariable Long[] taskIds)
    {
        return toAjax(livestockTaskService.deleteLivestockTaskByTaskIds(taskIds));
    }
}
