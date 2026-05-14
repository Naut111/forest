package com.frog.finance.controller;

import java.util.List;
import java.util.Map;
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
import com.frog.common.utils.SecurityUtils;
import com.frog.common.utils.DateUtils;
import com.frog.common.core.page.TableDataInfo;
import com.frog.finance.domain.FinDocument;
import com.frog.finance.service.IFinDocumentService;

/**
 * 财务单据管理Controller
 *
 * @author frog
 * @date 2024-01-01
 */
@RestController
@RequestMapping("/finance/document")
public class FinDocumentController extends BaseController
{
    @Autowired
    private IFinDocumentService finDocumentService;

    /**
     * 查询财务单据列表
     */
    @PreAuthorize("@ss.hasPermi('finance:document:list')")
    @GetMapping("/list")
    public TableDataInfo list(FinDocument finDocument)
    {
        startPage();
        List<FinDocument> list = finDocumentService.selectDocumentList(finDocument);
        return getDataTable(list);
    }

    /**
     * 获取财务单据详细信息（含明细）
     */
    @PreAuthorize("@ss.hasPermi('finance:document:query')")
    @GetMapping(value = "/{documentId}")
    public AjaxResult getInfo(@PathVariable("documentId") Long documentId)
    {
        return AjaxResult.success(finDocumentService.selectDocumentById(documentId));
    }

    /**
     * 新增财务单据
     */
    @PreAuthorize("@ss.hasPermi('finance:document:add')")
    @Log(title = "财务单据管理", businessType = BusinessType.INSERT)
    @PostMapping
    public AjaxResult add(@RequestBody FinDocument finDocument)
    {
        finDocument.setCompanyId(SecurityUtils.getCompanyId());
        finDocument.setCreateBy(SecurityUtils.getUsername());
        finDocument.setCreateTime(DateUtils.getNowDate());
        return toAjax(finDocumentService.insertDocument(finDocument));
    }

    /**
     * 修改财务单据
     */
    @PreAuthorize("@ss.hasPermi('finance:document:edit')")
    @Log(title = "财务单据管理", businessType = BusinessType.UPDATE)
    @PutMapping
    public AjaxResult edit(@RequestBody FinDocument finDocument)
    {
        return toAjax(finDocumentService.updateDocument(finDocument));
    }

    /**
     * 删除财务单据
     */
    @PreAuthorize("@ss.hasPermi('finance:document:remove')")
    @Log(title = "财务单据管理", businessType = BusinessType.DELETE)
    @DeleteMapping("/{documentIds}")
    public AjaxResult remove(@PathVariable Long[] documentIds)
    {
        return toAjax(finDocumentService.deleteDocumentByIds(documentIds));
    }

    /**
     * 查询财务统计数据
     */
    @PreAuthorize("@ss.hasPermi('finance:document:list')")
    @GetMapping("/statistics")
    public AjaxResult statistics()
    {
        Long companyId = SecurityUtils.getCompanyId();
        List<Map<String, Object>> stats = finDocumentService.selectDocumentStatistics(companyId);
        return AjaxResult.success(stats);
    }

    /**
     * 关联凭证
     */
    @PreAuthorize("@ss.hasPermi('finance:document:edit')")
    @Log(title = "财务单据关联凭证", businessType = BusinessType.UPDATE)
    @PostMapping("/link-credential/{documentId}/{credentialId}")
    public AjaxResult linkCredential(@PathVariable("documentId") Long documentId,
                                     @PathVariable("credentialId") Long credentialId)
    {
        FinDocument document = new FinDocument();
        document.setDocumentId(documentId);
        document.setCredentialId(credentialId);
        return toAjax(finDocumentService.updateDocument(document));
    }
}
