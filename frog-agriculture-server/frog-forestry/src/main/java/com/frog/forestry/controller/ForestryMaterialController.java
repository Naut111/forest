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
import com.frog.forestry.domain.ForestryMaterial;
import com.frog.forestry.service.IForestryMaterialService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 林业物资Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/forestry/material")
public class ForestryMaterialController extends BaseController
{
    @Autowired
    private IForestryMaterialService forestryMaterialService;

    /**
     * 查询林业物资列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:material:list')")
    @GetMapping("/list")
    public TableDataInfo list(ForestryMaterial forestryMaterial)
    {
        startPage();
        List<ForestryMaterial> list = forestryMaterialService.selectForestryMaterialList(forestryMaterial);
        return getDataTable(list);
    }

    /**
     * 导出林业物资列表
     */
    @PreAuthorize("@ss.hasPermi('forestry:material:export')")
    @Log(title = "林业物资", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, ForestryMaterial forestryMaterial)
    {
        List<ForestryMaterial> list = forestryMaterialService.selectForestryMaterialList(forestryMaterial);
        ExcelUtil<ForestryMaterial> util = new ExcelUtil<ForestryMaterial>(ForestryMaterial.class);
        util.exportExcel(response, list, "林业物资数据");
    }

    /**
     * 获取林业物资详细信息
     */
    @PreAuthorize("@ss.hasPermi('forestry:material:query')")
    @GetMapping(value = "/{materialId}")
    public AjaxResult getInfo(@PathVariable("materialId") Long materialId)
    {
        return AjaxResult.success(forestryMaterialService.selectForestryMaterialByMaterialId(materialId));
    }

    /**
     * 新增林业物资
     */
    @PreAuthorize("@ss.hasPermi('forestry:material:add')")
    @Log(title = "林业物资", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody ForestryMaterial forestryMaterial)
    {
        return toAjax(forestryMaterialService.insertForestryMaterial(forestryMaterial));
    }

    /**
     * 修改林业物资
     */
    @PreAuthorize("@ss.hasPermi('forestry:material:edit')")
    @Log(title = "林业物资", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody ForestryMaterial forestryMaterial)
    {
        return toAjax(forestryMaterialService.updateForestryMaterial(forestryMaterial));
    }

    /**
     * 删除林业物资
     */
    @PreAuthorize("@ss.hasPermi('forestry:material:remove')")
    @Log(title = "林业物资", businessType = BusinessType.DELETE)
	@DeleteMapping("/{materialIds}")
    public AjaxResult remove(@PathVariable Long[] materialIds)
    {
        return toAjax(forestryMaterialService.deleteForestryMaterialByMaterialIds(materialIds));
    }
}
