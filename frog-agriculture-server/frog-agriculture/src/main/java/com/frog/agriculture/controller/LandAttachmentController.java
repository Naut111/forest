package com.frog.agriculture.controller;

import java.util.List;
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
import com.frog.agriculture.domain.LandAttachment;
import com.frog.agriculture.service.ILandAttachmentService;
import com.frog.common.utils.poi.ExcelUtil;
import com.frog.common.core.page.TableDataInfo;
import com.frog.common.utils.DateUtils;

/**
 * 地块附件 Controller
 * 
 * @author nealtsiao
 * @date 2026-04-21
 */
@RestController
@RequestMapping("/agriculture/attachment")
public class LandAttachmentController extends BaseController
{
    @Autowired
    private ILandAttachmentService landAttachmentService;

    /**
     * 查询地块附件列表
     */
    @PreAuthorize("@ss.hasPermi('agriculture:attachment:list')")
    @GetMapping("/list")
    public AjaxResult list(LandAttachment landAttachment)
    {
        List<LandAttachment> list = landAttachmentService.selectLandAttachmentList(landAttachment);
        return AjaxResult.success(list);
    }

    /**
     * 根据地块 ID 查询附件列表
     */
    @PreAuthorize("@ss.hasPermi('agriculture:attachment:list')")
    @GetMapping("/listByLandId/{landId}")
    public AjaxResult listByLandId(@PathVariable Long landId)
    {
        List<LandAttachment> list = landAttachmentService.selectLandAttachmentsByLandId(landId);
        return AjaxResult.success(list);
    }

    /**
     * 获取地块附件详细信息
     */
    @PreAuthorize("@ss.hasPermi('agriculture:attachment:query')")
    @GetMapping(value = "/{attachmentId}")
    public AjaxResult getInfo(@PathVariable("attachmentId") Long attachmentId)
    {
        return AjaxResult.success(landAttachmentService.selectLandAttachmentById(attachmentId));
    }

    /**
     * 新增地块附件
     */
    @PreAuthorize("@ss.hasPermi('agriculture:attachment:add')")
    @Log(title = "地块附件", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody LandAttachment landAttachment)
    {
        return toAjax(landAttachmentService.insertLandAttachment(landAttachment));
    }

    /**
     * 修改地块附件
     */
    @PreAuthorize("@ss.hasPermi('agriculture:attachment:edit')")
    @Log(title = "地块附件", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody LandAttachment landAttachment)
    {
        return toAjax(landAttachmentService.updateLandAttachment(landAttachment));
    }

    /**
     * 删除地块附件
     */
    @PreAuthorize("@ss.hasPermi('agriculture:attachment:remove')")
    @Log(title = "地块附件", businessType = BusinessType.DELETE)
	@DeleteMapping("/{attachmentIds}")
    public AjaxResult remove(@PathVariable Long[] attachmentIds)
    {
        return toAjax(landAttachmentService.deleteLandAttachmentByIds(attachmentIds));
    }
}
