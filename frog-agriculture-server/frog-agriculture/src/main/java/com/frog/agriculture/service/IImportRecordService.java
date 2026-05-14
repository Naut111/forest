package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ImportRecord;

/**
 * 数据导入记录Service接口
 * 
 * @author frog
 */
public interface IImportRecordService 
{
    /**
     * 查询数据导入记录
     * 
     * @param id 数据导入记录主键
     * @return 数据导入记录
     */
    public ImportRecord selectImportRecordById(Long id);

    /**
     * 查询数据导入记录列表
     * 
     * @param importRecord 数据导入记录
     * @return 数据导入记录集合
     */
    public List<ImportRecord> selectImportRecordList(ImportRecord importRecord);

    /**
     * 新增数据导入记录
     * 
     * @param importRecord 数据导入记录
     * @return 结果
     */
    public int insertImportRecord(ImportRecord importRecord);

    /**
     * 修改数据导入记录
     * 
     * @param importRecord 数据导入记录
     * @return 结果
     */
    public int updateImportRecord(ImportRecord importRecord);

    /**
     * 批量删除数据导入记录
     * 
     * @param ids 需要删除的数据导入记录主键集合
     * @return 结果
     */
    public int deleteImportRecordByIds(Long[] ids);

    /**
     * 删除数据导入记录信息
     * 
     * @param id 数据导入记录主键
     * @return 结果
     */
    public int deleteImportRecordById(Long id);
}
