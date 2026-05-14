package com.frog.finance.service.impl;

import java.util.List;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.finance.mapper.FinDocumentItemMapper;
import com.frog.finance.domain.FinDocumentItem;
import com.frog.finance.service.IFinDocumentItemService;

/**
 * 财务单据明细Service业务层处理
 *
 * @author frog
 * @date 2024-01-01
 */
@Service
public class FinDocumentItemServiceImpl implements IFinDocumentItemService
{
    @Autowired
    private FinDocumentItemMapper finDocumentItemMapper;

    /**
     * 根据单据ID查询明细列表
     *
     * @param documentId 单据ID
     * @return 明细集合
     */
    @Override
    public List<FinDocumentItem> selectItemsByDocumentId(Long documentId)
    {
        return finDocumentItemMapper.selectItemsByDocumentId(documentId);
    }

    /**
     * 新增单据明细
     *
     * @param finDocumentItem 单据明细
     * @return 结果
     */
    @Override
    public int insertItem(FinDocumentItem finDocumentItem)
    {
        return finDocumentItemMapper.insertItem(finDocumentItem);
    }

    /**
     * 批量新增单据明细
     *
     * @param items 单据明细列表
     * @return 结果
     */
    @Override
    public int batchInsertItems(List<FinDocumentItem> items)
    {
        return finDocumentItemMapper.batchInsertItems(items);
    }

    /**
     * 根据单据ID删除明细
     *
     * @param documentId 单据ID
     * @return 结果
     */
    @Override
    public int deleteItemsByDocumentId(Long documentId)
    {
        return finDocumentItemMapper.deleteItemsByDocumentId(documentId);
    }
}
