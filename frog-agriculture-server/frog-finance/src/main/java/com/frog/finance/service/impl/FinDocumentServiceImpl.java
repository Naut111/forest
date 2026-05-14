package com.frog.finance.service.impl;

import java.util.List;
import java.util.Map;
import com.frog.common.annotation.TenantScope;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import com.frog.finance.mapper.FinDocumentMapper;
import com.frog.finance.mapper.FinDocumentItemMapper;
import com.frog.finance.domain.FinDocument;
import com.frog.finance.domain.FinDocumentItem;
import com.frog.finance.service.IFinDocumentService;

/**
 * 财务单据Service业务层处理
 *
 * @author frog
 * @date 2024-01-01
 */
@Service
public class FinDocumentServiceImpl implements IFinDocumentService
{
    @Autowired
    private FinDocumentMapper finDocumentMapper;

    @Autowired
    private FinDocumentItemMapper finDocumentItemMapper;

    /**
     * 查询财务单据列表
     *
     * @param finDocument 财务单据
     * @return 财务单据
     */
    @TenantScope
    @Override
    public List<FinDocument> selectDocumentList(FinDocument finDocument)
    {
        return finDocumentMapper.selectDocumentList(finDocument);
    }

    /**
     * 查询财务单据（含明细）
     *
     * @param documentId 财务单据主键
     * @return 财务单据
     */
    @Override
    public FinDocument selectDocumentById(Long documentId)
    {
        FinDocument document = finDocumentMapper.selectDocumentById(documentId);
        if (document != null)
        {
            List<FinDocumentItem> items = finDocumentItemMapper.selectItemsByDocumentId(documentId);
            document.setItems(items);
        }
        return document;
    }

    /**
     * 新增财务单据（含明细）
     *
     * @param finDocument 财务单据
     * @return 结果
     */
    @Transactional
    @Override
    public int insertDocument(FinDocument finDocument)
    {
        finDocument.setCreateBy(SecurityUtils.getUserId().toString());
        finDocument.setCreateTime(DateUtils.getNowDate());
        int rows = finDocumentMapper.insertDocument(finDocument);
        if (finDocument.getItems() != null && !finDocument.getItems().isEmpty())
        {
            for (FinDocumentItem item : finDocument.getItems())
            {
                item.setDocumentId(finDocument.getDocumentId());
                item.setCompanyId(finDocument.getCompanyId());
                item.setCreateBy(finDocument.getCreateBy());
                item.setCreateTime(finDocument.getCreateTime());
            }
            finDocumentItemMapper.batchInsertItems(finDocument.getItems());
        }
        return rows;
    }

    /**
     * 修改财务单据（含明细）
     *
     * @param finDocument 财务单据
     * @return 结果
     */
    @Transactional
    @Override
    public int updateDocument(FinDocument finDocument)
    {
        finDocument.setUpdateBy(SecurityUtils.getUserId().toString());
        finDocument.setUpdateTime(DateUtils.getNowDate());
        // 先删除旧明细
        finDocumentItemMapper.deleteItemsByDocumentId(finDocument.getDocumentId());
        // 再插入新明细
        if (finDocument.getItems() != null && !finDocument.getItems().isEmpty())
        {
            for (FinDocumentItem item : finDocument.getItems())
            {
                item.setDocumentId(finDocument.getDocumentId());
                item.setCompanyId(finDocument.getCompanyId());
                item.setCreateBy(finDocument.getUpdateBy());
                item.setCreateTime(finDocument.getUpdateTime());
            }
            finDocumentItemMapper.batchInsertItems(finDocument.getItems());
        }
        return finDocumentMapper.updateDocument(finDocument);
    }

    /**
     * 批量删除财务单据（含明细）
     *
     * @param documentIds 需要删除的财务单据主键
     * @return 结果
     */
    @Transactional
    @Override
    public int deleteDocumentByIds(Long[] documentIds)
    {
        for (Long documentId : documentIds)
        {
            finDocumentItemMapper.deleteItemsByDocumentId(documentId);
        }
        return finDocumentMapper.deleteDocumentByIds(documentIds);
    }

    /**
     * 查询财务统计数据
     *
     * @param companyId 企业ID
     * @return 统计结果
     */
    @Override
    public List<Map<String, Object>> selectDocumentStatistics(Long companyId)
    {
        return finDocumentMapper.selectDocumentStatistics(companyId);
    }
}
