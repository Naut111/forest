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
import com.frog.agriculture.domain.AssetData;
import com.frog.agriculture.service.IAssetDataService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 资产数据 Controller
 */
@RestController
@RequestMapping("/agriculture/assetData")
public class AssetDataController extends BaseController
{
    @Autowired
    private IAssetDataService assetDataService;

    /**
     * 查询资产数据列表
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetData:list')")
    @GetMapping("/list")
    public TableDataInfo list(AssetData assetData)
    {
        startPage();
        List<AssetData> list = assetDataService.selectAssetDataList(assetData);
        return getDataTable(list);
    }

    /**
     * 导出资产数据列表
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetData:export')")
    @Log(title = "资产数据", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, AssetData assetData)
    {
        List<AssetData> list = assetDataService.selectAssetDataList(assetData);
        ExcelUtil<AssetData> util = new ExcelUtil<AssetData>(AssetData.class);
        util.exportExcel(response, list, "资产数据");
    }

    /**
     * 获取资产数据详细信息
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetData:query')")
    @GetMapping(value = "/{assetId}")
    public AjaxResult getInfo(@PathVariable("assetId") Long assetId)
    {
        return AjaxResult.success(assetDataService.selectAssetDataById(assetId));
    }

    /**
     * 新增资产数据
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetData:add')")
    @Log(title = "资产数据", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody AssetData assetData)
    {
        return toAjax(assetDataService.insertAssetData(assetData));
    }

    /**
     * 修改资产数据
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetData:edit')")
    @Log(title = "资产数据", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody AssetData assetData)
    {
        return toAjax(assetDataService.updateAssetData(assetData));
    }

    /**
     * 删除资产数据
     */
    @PreAuthorize("@ss.hasPermi('agriculture:assetData:remove')")
    @Log(title = "资产数据", businessType = BusinessType.DELETE)
    @DeleteMapping("/{assetIds}")
    public AjaxResult remove(@PathVariable Long[] assetIds)
    {
        return toAjax(assetDataService.deleteAssetDataByIds(assetIds));
    }
}
