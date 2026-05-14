package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestHarvestRecord;

public interface IForestHarvestRecordService 
{
    public ForestHarvestRecord selectForestHarvestRecordById(Long harvestId);
    public ForestHarvestRecord selectForestHarvestRecordByLandId(Long landId);
    public List<ForestHarvestRecord> selectForestHarvestRecordList(ForestHarvestRecord forestHarvestRecord);
    public int insertForestHarvestRecord(ForestHarvestRecord forestHarvestRecord);
    public int updateForestHarvestRecord(ForestHarvestRecord forestHarvestRecord);
    public int deleteForestHarvestRecordByIds(Long[] harvestIds);
    public int deleteForestHarvestRecordById(Long harvestId);
}