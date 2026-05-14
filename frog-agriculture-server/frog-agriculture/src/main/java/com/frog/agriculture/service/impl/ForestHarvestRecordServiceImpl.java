package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestHarvestRecordMapper;
import com.frog.agriculture.domain.ForestHarvestRecord;
import com.frog.agriculture.service.IForestHarvestRecordService;

@Service
public class ForestHarvestRecordServiceImpl implements IForestHarvestRecordService 
{
    @Autowired
    private ForestHarvestRecordMapper forestHarvestRecordMapper;

    @Override
    public ForestHarvestRecord selectForestHarvestRecordById(Long harvestId)
    {
        return forestHarvestRecordMapper.selectForestHarvestRecordById(harvestId);
    }

    @Override
    public ForestHarvestRecord selectForestHarvestRecordByLandId(Long landId)
    {
        return forestHarvestRecordMapper.selectForestHarvestRecordByLandId(landId);
    }

    @Override
    public List<ForestHarvestRecord> selectForestHarvestRecordList(ForestHarvestRecord forestHarvestRecord)
    {
        return forestHarvestRecordMapper.selectForestHarvestRecordList(forestHarvestRecord);
    }

    @Override
    public int insertForestHarvestRecord(ForestHarvestRecord forestHarvestRecord)
    {
        forestHarvestRecord.setCreateTime(DateUtils.getNowDate());
        return forestHarvestRecordMapper.insertForestHarvestRecord(forestHarvestRecord);
    }

    @Override
    public int updateForestHarvestRecord(ForestHarvestRecord forestHarvestRecord)
    {
        forestHarvestRecord.setUpdateTime(DateUtils.getNowDate());
        return forestHarvestRecordMapper.updateForestHarvestRecord(forestHarvestRecord);
    }

    @Override
    public int deleteForestHarvestRecordByIds(Long[] harvestIds)
    {
        return forestHarvestRecordMapper.deleteForestHarvestRecordByIds(harvestIds);
    }

    @Override
    public int deleteForestHarvestRecordById(Long harvestId)
    {
        return forestHarvestRecordMapper.deleteForestHarvestRecordById(harvestId);
    }
}