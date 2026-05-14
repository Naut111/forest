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
import com.frog.forestry.domain.TreeSpecies;
import com.frog.forestry.service.ITreeSpeciesService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 树种Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/forestry/species")
public class TreeSpeciesController extends BaseController
{
    @Autowired
    private ITreeSpeciesService treeSpeciesService;

    /**
     * 查询树种列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:species:list')")
    @GetMapping("/list")
    public TableDataInfo list(TreeSpecies treeSpecies)
    {
        startPage();
        List<TreeSpecies> list = treeSpeciesService.selectTreeSpeciesList(treeSpecies);
        return getDataTable(list);
    }

    /**
     * 导出树种列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:species:export')")
    @Log(title = "树种", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, TreeSpecies treeSpecies)
    {
        List<TreeSpecies> list = treeSpeciesService.selectTreeSpeciesList(treeSpecies);
        ExcelUtil<TreeSpecies> util = new ExcelUtil<TreeSpecies>(TreeSpecies.class);
        util.exportExcel(response, list, "树种数据");
    }

    /**
     * 获取树种详细信息
     */
    @PreAuthorize("@ss.hasPermi('forestry:species:query')")
    @GetMapping(value = "/{speciesId}")
    public AjaxResult getInfo(@PathVariable("speciesId") Long speciesId)
    {
        return AjaxResult.success(treeSpeciesService.selectTreeSpeciesBySpeciesId(speciesId));
    }

    /**
     * 新增树种
     */
    @PreAuthorize("@ss.hasPermi('forestry:species:add')")
    @Log(title = "树种", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody TreeSpecies treeSpecies)
    {
        return toAjax(treeSpeciesService.insertTreeSpecies(treeSpecies));
    }

    /**
     * 修改树种
     */
    @PreAuthorize("@ss.hasPermi('forestry:species:edit')")
    @Log(title = "树种", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody TreeSpecies treeSpecies)
    {
        return toAjax(treeSpeciesService.updateTreeSpecies(treeSpecies));
    }

    /**
     * 删除树种
     */
    @PreAuthorize("@ss.hasPermi('forestry:species:remove')")
    @Log(title = "树种", businessType = BusinessType.DELETE)
	@DeleteMapping("/{speciesIds}")
    public AjaxResult remove(@PathVariable Long[] speciesIds)
    {
        return toAjax(treeSpeciesService.deleteTreeSpeciesBySpeciesIds(speciesIds));
    }
}
