package com.frog.finance.service;

import java.util.List;
import com.frog.finance.domain.FinDocumentItem;

/**
 * 财务单据明细Service接口
 *
 * @author frog
 * @date 2024-01-01
 */
public interface IFinDocumentItemService
{
    /**
     * 根据单据ID查询明细列表
     *
     * @param documentId 单据ID
     * @return 明细集合
     */
    public List<FinDocumentItem> selectItemsByDocumentId(Long documentId);

    /**
     * 新增单据明细
     *
     * @param finDocumentItem 单据明细
     * @return 结果
     */
    public int insertItem(FinDocumentItem finDocumentItem);

    /**
     * 批量新增单据明细
     *
     * @param items 单据明细列表
     * @return 结果
     */
    public int batchInsertItems(List<FinDocumentItem> items);

    /**
     * 根据单据ID删除明细
     *
     * @param documentId 单据ID
     * @return 结果
     */
    public int deleteItemsByDocumentId(Long documentId);
}
