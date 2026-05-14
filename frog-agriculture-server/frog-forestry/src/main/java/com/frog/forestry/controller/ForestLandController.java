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
import com.frog.forestry.domain.ForestLand;
import com.frog.forestry.service.IForestLandService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 林地Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/forestry/land")
public class ForestLandController extends BaseController
{
    @Autowired
    private IForestLandService forestLandService;

    /**
     * 查询林地列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:land:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestLand forestLand)
    {
        startPage();
        List<ForestLand> list = forestLandService.selectForestLandList(forestLand);
        return getDataTable(list);
    }

    /**
     * 导出林地列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:land:export')")
    @Log(title = "林地", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, ForestLand forestLand)
    {
        List<ForestLand> list = forestLandService.selectForestLandList(forestLand);
        ExcelUtil<ForestLand> util = new ExcelUtil<ForestLand>(ForestLand.class);
        util.exportExcel(response, list, "林地数据");
    }

    /**
     * 获取林地详细信息
     */
    @PreAuthorize("@ss.hasPermi('forestry:land:query')")
    @GetMapping(value = "/{landId}")
    public AjaxResult getInfo(@PathVariable("landId") Long landId)
    {
        return AjaxResult.success(forestLandService.selectForestLandByLandId(landId));
    }

    /**
     * 新增林地
     */
    @PreAuthorize("@ss.hasPermi('forestry:land:add')")
    @Log(title = "林地", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestLand forestLand)
    {
        return toAjax(forestLandService.insertForestLand(forestLand));
    }

    /**
     * 修改林地
     */
    @PreAuthorize("@ss.hasPermi('forestry:land:edit')")
    @Log(title = "林地", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestLand forestLand)
    {
        return toAjax(forestLandService.updateForestLand(forestLand));
    }

    /**
     * 删除林地
     */
    @PreAuthorize("@ss.hasPermi('forestry:land:remove')")
    @Log(title = "林地", businessType = BusinessType.DELETE)
	@DeleteMapping("/{landIds}")
    public AjaxResult remove(@PathVariable Long[] landIds)
    {
        return toAjax(forestLandService.deleteForestLandByLandIds(landIds));
    }
}
