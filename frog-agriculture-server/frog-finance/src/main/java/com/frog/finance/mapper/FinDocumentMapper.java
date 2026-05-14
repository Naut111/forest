package com.frog.finance.mapper;

import java.util.List;
import java.util.Map;
import com.frog.finance.domain.FinDocument;
import org.apache.ibatis.annotations.Param;

/**
 * 财务单据Mapper接口
 *
 * @author frog
 * @date 2024-01-01
 */
public interface FinDocumentMapper
{
    /**
     * 查询财务单据列表
     *
     * @param finDocument 财务单据
     * @return 财务单据集合
     */
    public List<FinDocument> selectDocumentList(FinDocument finDocument);

    /**
     * 查询财务单据
     *
     * @param documentId 财务单据主键
     * @return 财务单据
     */
    public FinDocument selectDocumentById(Long documentId);

    /**
     * 新增财务单据
     *
     * @param finDocument 财务单据
     * @return 结果
     */
    public int insertDocument(FinDocument finDocument);

    /**
     * 修改财务单据
     *
     * @param finDocument 财务单据
     * @return 结果
     */
    public int updateDocument(FinDocument finDocument);

    /**
     * 批量删除财务单据
     *
     * @param documentIds 需要删除的数据主键集合
     * @return 结果
     */
    public int deleteDocumentByIds(Long[] documentIds);

    /**
     * 查询财务统计数据
     *
     * @param companyId 企业ID
     * @return 统计结果
     */
    public List<Map<String, Object>> selectDocumentStatistics(@Param("companyId") Long companyId);
}
