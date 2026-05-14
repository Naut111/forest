package com.frog.agriculture.controller;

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
import com.frog.agriculture.domain.AssetProject;
import com.frog.agriculture.service.IAssetProjectService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 资产项目 Controller
 */
@RestController
@RequestMapping("/agriculture/assetProject")
public class AssetProjectController extends BaseController
{
    @Autowired
    private IAssetProjectService assetProjectService;

    /**
     * 查询资产项目列表
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetProject:list')")
    @GetMapping("/list")
    public TableDataInfo list(AssetProject assetProject)
    {
        startPage();
        List<AssetProject> list = assetProjectService.selectAssetProjectList(assetProject);
        return getDataTable(list);
    }

    /**
     * 导出资产项目列表
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetProject:export')")
    @Log(title = "资产项目", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, AssetProject assetProject)
    {
        List<AssetProject> list = assetProjectService.selectAssetProjectList(assetProject);
        ExcelUtil<AssetProject> util = new ExcelUtil<AssetProject>(AssetProject.class);
        util.exportExcel(response, list, "资产项目");
    }

    /**
     * 获取资产项目详细信息
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetProject:query')")
    @GetMapping(value = "/{projectId}")
    public AjaxResult getInfo(@PathVariable("projectId") Long projectId)
    {
        return AjaxResult.success(assetProjectService.selectAssetProjectById(projectId));
    }

    /**
     * 新增资产项目
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetProject:add')")
    @Log(title = "资产项目", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody AssetProject assetProject)
    {
        return toAjax(assetProjectService.insertAssetProject(assetProject));
    }

    /**
     * 修改资产项目
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetProject:edit')")
    @Log(title = "资产项目", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody AssetProject assetProject)
    {
        return toAjax(assetProjectService.updateAssetProject(assetProject));
    }

    /**
     * 删除资产项目
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetProject:remove')")
    @Log(title = "资产项目", businessType = BusinessType.DELETE)
    @DeleteMapping("/{projectIds}")
    public AjaxResult remove(@PathVariable Long[] projectIds)
    {
        return toAjax(assetProjectService.deleteAssetProjectByIds(projectIds));
    }
}
