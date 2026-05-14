package com.frog.agriculture.service.impl;

import java.util.List;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ImportRecordMapper;
import com.frog.agriculture.domain.ImportRecord;
import com.frog.agriculture.service.IImportRecordService;

/**
 * 数据导入记录Service业务层处理
 * 
 * @author frog
 */
@Service
public class ImportRecordServiceImpl implements IImportRecordService 
{
    @Autowired
    private ImportRecordMapper importRecordMapper;

    /**
     * 查询数据导入记录
     * 
     * @param id 数据导入记录主键
     * @return 数据导入记录
     */
    @Override
    public ImportRecord selectImportRecordById(Long id)
    {
        return importRecordMapper.selectImportRecordById(id);
    }

    /**
     * 查询数据导入记录列表
     * 
     * @param importRecord 数据导入记录
     * @return 数据导入记录
     */
    @Override
    public List<ImportRecord> selectImportRecordList(ImportRecord importRecord)
    {
        return importRecordMapper.selectImportRecordList(importRecord);
    }

    /**
     * 新增数据导入记录
     * 
     * @param importRecord 数据导入记录
     * @return 结果
     */
    @Override
    public int insertImportRecord(ImportRecord importRecord)
    {
        return importRecordMapper.insertImportRecord(importRecord);
    }

    /**
     * 修改数据导入记录
     * 
     * @param importRecord 数据导入记录
     * @return 结果
     */
    @Override
    public int updateImportRecord(ImportRecord importRecord)
    {
        return importRecordMapper.updateImportRecord(importRecord);
    }

    /**
     * 批量删除数据导入记录
     * 
     * @param ids 需要删除的数据导入记录主键
     * @return 结果
     */
    @Override
    public int deleteImportRecordByIds(Long[] ids)
    {
        return importRecordMapper.deleteImportRecordByIds(ids);
    }

    /**
     * 删除数据导入记录信息
     * 
     * @param id 数据导入记录主键
     * @return 结果
     */
    @Override
    public int deleteImportRecordById(Long id)
    {
        return importRecordMapper.deleteImportRecordById(id);
    }
}
