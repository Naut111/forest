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
import com.frog.livestock.domain.LivestockFacility;
import com.frog.livestock.service.ILivestockFacilityService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;

/**
 * 养殖设施Controller
 *
 * @author frog
 * @date 2026-04-14
 */
@RestController
@RequestMapping("/livestock/facility")
public class LivestockFacilityController extends BaseController
{
    @Autowired
    private ILivestockFacilityService livestockFacilityService;

    /**
     * 查询养殖设施列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:facility:list')")
    @GetMapping("/list")
    public TableDataInfo list(LivestockFacility livestockFacility)
    {
        startPage();
        List<LivestockFacility> list = livestockFacilityService.selectLivestockFacilityList(livestockFacility);
        return getDataTable(list);
    }

    /**
     * 导出养殖设施列表
     */
    @PreAuthorize("@ss.hasPermi('livestock:facility:export')")
    @Log(title = "养殖设施", businessType = BusinessType.EXPORT)
    @PostMapping("/export")
    public void export(HttpServletResponse response, LivestockFacility livestockFacility)
    {
        List<LivestockFacility> list = livestockFacilityService.selectLivestockFacilityList(livestockFacility);
        ExcelUtil<LivestockFacility> util = new ExcelUtil<LivestockFacility>(LivestockFacility.class);
        util.exportExcel(response, list, "养殖设施数据");
    }

    /**
     * 获取养殖设施详细信息
     */
    @PreAuthorize("@ss.hasPermi('livestock:facility:query')")
    @GetMapping(value = "/{facilityId}")
    public AjaxResult getInfo(@PathVariable("facilityId") Long facilityId)
    {
        return AjaxResult.success(livestockFacilityService.selectLivestockFacilityByFacilityId(facilityId));
    }

    /**
     * 新增养殖设施
     */
    @PreAuthorize("@ss.hasPermi('livestock:facility:add')")
    @Log(title = "养殖设施", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody LivestockFacility livestockFacility)
    {
        return toAjax(livestockFacilityService.insertLivestockFacility(livestockFacility));
    }

    /**
     * 修改养殖设施
     */
    @PreAuthorize("@ss.hasPermi('livestock:facility:edit')")
    @Log(title = "养殖设施", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody LivestockFacility livestockFacility)
    {
        return toAjax(livestockFacilityService.updateLivestockFacility(livestockFacility));
    }

    /**
     * 删除养殖设施
     */
    @PreAuthorize("@ss.hasPermi('livestock:facility:remove')")
    @Log(title = "养殖设施", businessType = BusinessType.DELETE)
	@DeleteMapping("/{facilityIds}")
    public AjaxResult remove(@PathVariable Long[] facilityIds)
    {
        return toAjax(livestockFacilityService.deleteLivestockFacilityByFacilityIds(facilityIds));
    }
}
