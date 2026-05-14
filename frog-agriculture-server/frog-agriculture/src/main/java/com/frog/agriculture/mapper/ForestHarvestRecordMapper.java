package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestHarvestRecord;

public interface ForestHarvestRecordMapper 
{
    public ForestHarvestRecord selectForestHarvestRecordById(Long harvestId);
    public ForestHarvestRecord selectForestHarvestRecordByLandId(Long landId);
    public List<ForestHarvestRecord> selectForestHarvestRecordList(ForestHarvestRecord forestHarvestRecord);
    public int insertForestHarvestRecord(ForestHarvestRecord forestHarvestRecord);
    public int updateForestHarvestRecord(ForestHarvestRecord forestHarvestRecord);
    public int deleteForestHarvestRecordById(Long harvestId);
    public int deleteForestHarvestRecordByIds(Long[] harvestIds);
}